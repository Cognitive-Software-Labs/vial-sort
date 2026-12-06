#!/usr/bin/env python3
"""Rebuild the footer of a parquet file whose writer died before close().

    lab/.venv/bin/python lab/recording/repair_parquet_footer.py BROKEN.parquet --like HEALTHY.parquet --out REPAIRED.parquet

A pyarrow ParquetWriter writes each row group as soon as write_table() is called, but the footer (the index of
row groups and column chunks that every reader starts from) only on close(). When a rollout session is killed
before it finalizes its dataset (24 Nov 2026: a second quit signal during a Hub upload), the file keeps every row
group it wrote but has no footer, so nothing can open it.

This walks the file's pages from the start, groups them into column chunks and row groups, and writes a new footer.
The schema and key-value metadata (ARROW:schema, huggingface) come from a healthy file written by the same code
with the same features (--like). What it needs, all checked before anything is written:
  - every column chunk starts with a dictionary page (pyarrow with use_dictionary=True, LeRobot's setting),
  - the same leaf columns, physical types and codec as the reference,
  - for fixed-width types, dictionary pages whose size matches the reference column's type.
A row group cut off mid-write at the end of the file is dropped and reported. BROKEN is never written to.

The footer is Thrift compact protocol; the small codec below reads and writes it with no extra packages.
"""

import argparse
import os
import struct
import sys
from pathlib import Path

import pyarrow.parquet as pq

# ── Thrift compact protocol ─────────────────────────────────────────────────────────────────────────
# A struct is a list of [field id, compact type, value]; bool fields carry their value in the type (1/2).
STOP, TRUE, FALSE, BYTE, I16, I32, I64, DOUBLE, BINARY, LIST, SET, MAP, STRUCT = range(13)
BITS = {I16: 16, I32: 32, I64: 64}


class Reader:
    def __init__(self, buf, pos=0):
        self.b, self.p = buf, pos

    def byte(self):
        v = self.b[self.p]
        self.p += 1
        return v

    def varint(self):
        shift = out = 0
        while True:
            x = self.byte()
            out |= (x & 0x7F) << shift
            if not x & 0x80:
                return out
            shift += 7

    def zigzag(self):
        n = self.varint()
        return (n >> 1) ^ -(n & 1)

    def value(self, t):
        if t == BYTE:
            v = self.byte()
            return v - 256 if v > 127 else v
        if t in BITS:
            return self.zigzag()
        if t == DOUBLE:
            v = struct.unpack_from("<d", self.b, self.p)[0]
            self.p += 8
            return v
        if t == BINARY:
            n = self.varint()
            v = bytes(self.b[self.p:self.p + n])
            if len(v) != n:
                raise IndexError("binary runs past the end")
            self.p += n
            return v
        if t in (LIST, SET):
            h = self.byte()
            n, et = h >> 4, h & 0x0F
            if n == 15:
                n = self.varint()
            # bool elements are one raw byte each; kept as-is so they write back unchanged
            return (et, [self.byte() if et in (TRUE, FALSE) else self.value(et) for _ in range(n)])
        if t == MAP:
            n = self.varint()
            if not n:
                return (0, 0, [])
            h = self.byte()
            kt, vt = h >> 4, h & 0x0F
            return (kt, vt, [(self.value(kt), self.value(vt)) for _ in range(n)])
        if t == STRUCT:
            return self.struct()
        raise ValueError(f"unknown compact type {t}")

    def struct(self):
        fields, last = [], 0
        while True:
            h = self.byte()
            if h == STOP:
                return fields
            t, delta = h & 0x0F, h >> 4
            fid = last + delta if delta else self.zigzag()
            last = fid
            fields.append([fid, t, t == TRUE] if t in (TRUE, FALSE) else [fid, t, self.value(t)])


class Writer:
    def __init__(self):
        self.out = bytearray()

    def varint(self, n):
        while True:
            if n < 0x80:
                self.out.append(n)
                return
            self.out.append((n & 0x7F) | 0x80)
            n >>= 7

    def zigzag(self, n, bits):
        self.varint(((n << 1) ^ (n >> (bits - 1))) & ((1 << bits) - 1))

    def value(self, t, v):
        if t == BYTE:
            self.out.append(v & 0xFF)
        elif t in BITS:
            self.zigzag(v, BITS[t])
        elif t == DOUBLE:
            self.out += struct.pack("<d", v)
        elif t == BINARY:
            self.varint(len(v))
            self.out += v
        elif t in (LIST, SET):
            et, items = v
            if len(items) < 15:
                self.out.append(len(items) << 4 | et)
            else:
                self.out.append(0xF0 | et)
                self.varint(len(items))
            for x in items:
                self.out.append(x) if et in (TRUE, FALSE) else self.value(et, x)
        elif t == MAP:
            kt, vt, items = v
            self.varint(len(items))
            if items:
                self.out.append(kt << 4 | vt)
                for k, x in items:
                    self.value(kt, k)
                    self.value(vt, x)
        elif t == STRUCT:
            self.struct(v)
        else:
            raise ValueError(f"unknown compact type {t}")

    def struct(self, fields):
        last = 0
        for fid, t, v in sorted(fields, key=lambda f: f[0]):
            ct = (TRUE if v else FALSE) if t in (TRUE, FALSE) else t
            if 0 < fid - last <= 15:
                self.out.append((fid - last) << 4 | ct)
            else:
                self.out.append(ct)
                self.zigzag(fid, 16)
            last = fid
            if t not in (TRUE, FALSE):
                self.value(t, v)
        self.out.append(STOP)


def get(fields, fid, default=None):
    return next((v for f, _, v in fields if f == fid), default)


# ── parquet ─────────────────────────────────────────────────────────────────────────────────────────
DATA_PAGE, DICTIONARY_PAGE, DATA_PAGE_V2 = 0, 2, 3
FIXED_WIDTH = {1: 4, 2: 8, 3: 12, 4: 4, 5: 8}  # INT32, INT64, INT96, FLOAT, DOUBLE: bytes per PLAIN value
TYPE_NAME = {0: "BOOLEAN", 1: "INT32", 2: "INT64", 3: "INT96", 4: "FLOAT", 5: "DOUBLE", 6: "BYTE_ARRAY",
             7: "FIXED_LEN_BYTE_ARRAY"}


def read_footer(path):
    buf = Path(path).read_bytes()
    if buf[:4] != b"PAR1" or buf[-4:] != b"PAR1":
        sys.exit(f"{path}: not a complete parquet file")
    n = struct.unpack("<I", buf[-8:-4])[0]
    return Reader(buf, len(buf) - 8 - n).struct()


def walk_pages(buf):
    """Every whole page from byte 4 on: offset, header length, header. Stops at the first page cut off by the crash."""
    pages, pos = [], 4
    while pos < len(buf):
        r = Reader(buf, pos)
        try:
            hdr = r.struct()
        except (IndexError, ValueError):
            break
        kind, usize, csize = get(hdr, 1), get(hdr, 2), get(hdr, 3)
        if kind not in (DATA_PAGE, DICTIONARY_PAGE, DATA_PAGE_V2) or usize is None or csize is None or csize < 0:
            break
        end = r.p + csize
        if end > len(buf):
            break
        pages.append({"offset": pos, "hlen": r.p - pos, "kind": kind, "usize": usize, "csize": csize, "hdr": hdr})
        pos = end
    return pages, pos


def chunk_meta(pages, ref_cmd):
    """ColumnMetaData for one column chunk (its dictionary page and data pages), typed like the reference column."""
    encodings, num_values = set(), 0
    for pg in pages:
        if pg["kind"] == DICTIONARY_PAGE:
            encodings.add(get(get(pg["hdr"], 7), 2))
        elif pg["kind"] == DATA_PAGE:
            dh = get(pg["hdr"], 5)
            num_values += get(dh, 1)
            encodings.update({get(dh, 2), get(dh, 3), get(dh, 4)} - {None})
        else:
            dh = get(pg["hdr"], 8)
            num_values += get(dh, 1)
            encodings.add(get(dh, 4))
    data = [pg for pg in pages if pg["kind"] != DICTIONARY_PAGE]
    if not data:
        raise ValueError("a column chunk with a dictionary page and no data page")
    usize = sum(pg["hlen"] + pg["usize"] for pg in pages)
    csize = sum(pg["hlen"] + pg["csize"] for pg in pages)
    return [
        [1, I32, get(ref_cmd, 1)],                                # physical type
        [2, LIST, (I32, sorted(encodings - {None}))],
        [3, LIST, get(ref_cmd, 3)],                               # path_in_schema
        [4, I32, get(ref_cmd, 4)],                                # codec
        [5, I64, num_values],
        [6, I64, usize],
        [7, I64, csize],
        [9, I64, data[0]["offset"]],
        [11, I64, pages[0]["offset"]],                            # dictionary_page_offset
    ], num_values, usize, csize


def repair(broken, like, out):
    buf = Path(broken).read_bytes()
    if buf[:4] != b"PAR1":
        sys.exit(f"{broken}: does not start with PAR1, not a parquet file")
    if buf[-4:] == b"PAR1":
        sys.exit(f"{broken}: already ends with a footer; nothing to repair")
    ref = read_footer(like)
    ref_cols = [get(c, 3) for c in get(get(ref, 4)[1][0], 1)[1]]   # ColumnMetaData of the reference's first row group
    n_cols = len(ref_cols)
    flat = [pq.ParquetFile(like).schema.column(i).max_repetition_level == 0 for i in range(n_cols)]
    if not any(flat):
        sys.exit("the reference has no flat column to count rows by")

    pages, end = walk_pages(buf)
    chunks = []
    for pg in pages:
        if pg["kind"] == DICTIONARY_PAGE:
            chunks.append([pg])
        elif not chunks:
            sys.exit("the first page is not a dictionary page: this file was not written with use_dictionary=True")
        else:
            chunks[-1].append(pg)
    n_groups = len(chunks) // n_cols
    dropped_chunks = len(chunks) - n_groups * n_cols
    row_groups, total_rows, keep_until = [], 0, 4
    for g in range(n_groups):
        cols, rows = [], None
        for c in range(n_cols):
            pgs, cmd = chunks[g * n_cols + c], ref_cols[c]
            width = FIXED_WIDTH.get(get(cmd, 1))
            dict_hdr = get(pgs[0]["hdr"], 7)
            if width and get(dict_hdr, 2) in (0, 2) and pgs[0]["usize"] != get(dict_hdr, 1) * width:
                sys.exit(f"row group {g}, column {b'.'.join(get(cmd, 3)[1]).decode()}: dictionary page size does not fit "
                         f"{TYPE_NAME[get(cmd, 1)]} values; the columns do not line up with the reference")
            meta, nv, us, cs = chunk_meta(pgs, cmd)
            if flat[c]:
                if rows is not None and nv != rows:
                    sys.exit(f"row group {g}: flat columns disagree on the row count ({rows} vs {nv})")
                rows = nv
            cols.append((meta, us, cs, pgs[0]["offset"]))
        row_groups.append([
            [1, LIST, (STRUCT, [[[2, I64, 0], [3, STRUCT, m]] for m, _, _, _ in cols])],
            [2, I64, sum(us for _, us, _, _ in cols)],
            [3, I64, rows],
            [5, I64, cols[0][3]],
            [6, I64, sum(cs for _, _, cs, _ in cols)],
            [7, I16, g],
        ])
        total_rows += rows
        last = chunks[g * n_cols + n_cols - 1][-1]
        keep_until = last["offset"] + last["hlen"] + last["csize"]

    footer = [[f, t, v] for f, t, v in ref if f not in (3, 4)]
    footer += [[3, I64, total_rows], [4, LIST, (STRUCT, row_groups)]]
    w = Writer()
    w.struct(footer)
    Path(out).write_bytes(bytes(buf[:keep_until]) + bytes(w.out) + struct.pack("<I", len(w.out)) + b"PAR1")
    return {"row_groups": n_groups, "rows": total_rows, "pages": len(pages),
            "dropped_chunks": dropped_chunks, "dropped_bytes": len(buf) - keep_until, "unparsed_tail": len(buf) - end}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("broken", type=Path)
    ap.add_argument("--like", type=Path, required=True, help="a healthy parquet file written by the same code, same features")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    os.chdir(Path(os.environ.get("LAB_DATA", Path.home() / "lerobot")).expanduser())  # the paths given are inside the data folder, as before
    if a.out.resolve() == a.broken.resolve():
        sys.exit("--out must not be the broken file itself")
    got = repair(a.broken, a.like, a.out)
    t = pq.read_table(a.out)  # the proof: pyarrow opens it and decodes every page
    print(f"{a.out}: {got['row_groups']} row groups, {got['rows']} rows ({t.num_rows} read back), "
          f"{got['pages']} pages; dropped {got['dropped_chunks']} unfinished column chunks, {got['dropped_bytes']} bytes")


if __name__ == "__main__":
    main()
