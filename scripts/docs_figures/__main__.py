"""Draw the documentation pages' figures from the site's data and check the numbers they state.

    python3 scripts/docs_figures                 # write docs/site/fragments/<page>/<name>.html and the manifest
    python3 scripts/docs_figures --check         # write nothing; exit 1 naming each fragment that differs or is missing
    python3 scripts/docs_figures --data DIR      # read the JSON from DIR instead of src/data/ (for tests)

Run from anywhere; paths are the repository's. Reads src/data/*.json, which
scripts/build_data.py writes. Both modes also check the sentences the pages
state from the data (the claims) and the premises of the takeaway cards.
Exit 0: all current. Exit 1: --check found a fragment that differs, is
missing or no figure draws any more. Exit 2: the figures are current (or
written), but a page no longer states what the data gives, or a takeaway was
left out because the data no longer says it; scripts/update_site.py lists
these as warnings.

To add a figure: write a function in the page's module (training.py,
results.py, or a new <page>.py, which is found and imported by itself), decorate it with
@figure(number, page, name, inputs), return core.Drawn(body, caption, title),
assert every number it prints against the data, run this script and include
fragments/<page>/<name>.html in the page. core.py holds the colour table.
"""
from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path

import core

# Every other module of this folder is a page's figures; importing it registers them. A
# module that reuses another's drawing imports it itself (home imports overview).
for _module in sorted(p.stem for p in Path(__file__).resolve().parent.glob("*.py")
                      if p.stem not in {"core", "__main__"}):
    importlib.import_module(_module)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 when a fragment differs or is missing")
    ap.add_argument("--data", type=Path, default=core.REPO / core.DATA, help="folder of the JSON files (default src/data)")
    a = ap.parse_args()
    return core.run(a.check, a.data.resolve())


if __name__ == "__main__":
    sys.exit(main())
