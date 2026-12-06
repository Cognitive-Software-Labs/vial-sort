#!/usr/bin/env python3
"""Annotate a frame from a NEW 3-feed video with bounding boxes, for the report.
Produces two figures in docs/imgs/:
  scene_annotated.png  - labeled boxes: bin, left/right rack, arm, colored vials
  fixed_objects.png    - the fixed objects + slot numbering + left/right convention
Run: python ee/annotate_scene_v5.py
"""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(__file__)
VIDEO = os.path.join(HERE, "robometer_3feed", "20260822-181722_3feed.mp4")
IMGS = os.path.abspath(os.path.join(HERE, "..", "docs", "imgs"))
TMP = "/tmp/_frame.png"

# 1) extract a frame, crop the SIDE feed (left third), upscale 4x
subprocess.run(["ffmpeg", "-y", "-ss", "2", "-i", VIDEO, "-frames:v", "1", TMP],
               check=True, stderr=subprocess.DEVNULL)
im = Image.open(TMP).convert("RGB")
w, h = im.size
side = im.crop((0, 0, w // 3, h)).resize((w // 3 * 4, h * 4), Image.LANCZOS)  # ~1384x1040
W, H = side.size

def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              os.path.join(os.path.dirname(__import__("matplotlib").__file__),
                           "mpl-data", "fonts", "ttf", "DejaVuSans-Bold.ttf")]:
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

# box coords in the 1384x1040 upscaled side feed
BIN   = (8, 640, 220, 838)
LRACK = (236, 560, 688, 812)
RRACK = (700, 560, 1160, 812)
ARM   = (576, 172, 782, 792)
VIALS = {  # color -> boxes
    "#e23b2e": [(286, 500, 348, 762), (560, 500, 622, 762), (872, 500, 934, 762)],  # red
    "#7ac043": [(446, 500, 508, 762)],                                              # green
    "#22b6d6": [(752, 500, 814, 762), (1012, 500, 1078, 762)],                      # cyan
}

def draw_box(d, box, color, label, lw=5, label_above=True, tcol="white"):
    d.rectangle(box, outline=color, width=lw)
    if not label: return
    f = font(30)
    tw = d.textlength(label, font=f); th = 34
    x0, y0, x1, y1 = box
    ly = y0 - th - 4 if label_above else y1 + 4
    lx = x0
    d.rectangle([lx, ly, lx + tw + 12, ly + th], fill=color)
    d.text((lx + 6, ly + 2), label, fill=tcol, font=f)

# small text label with a filled background, positioned by top-left
def text_tag(d, xy, label, bg, sz=28, tcol="white"):
    f = font(sz); tw = d.textlength(label, font=f); th = sz + 6
    x, y = xy
    d.rectangle([x, y, x + tw + 12, y + th], fill=bg)
    d.text((x + 6, y + 2), label, fill=tcol, font=f)

# ---------- scene_annotated.png (with slot numbering; serves the fixed-objects role too) ----
a = side.copy(); d = ImageDraw.Draw(a)
for c, boxes in VIALS.items():
    for b in boxes: d.rectangle(b, outline=c, width=4)
draw_box(d, BIN, "#1f6fb2", "Discard bin")
d.rectangle(LRACK, outline="#e08a29", width=5)
d.rectangle(RRACK, outline="#e08a29", width=5)
draw_box(d, ARM, "#7b5aa6", "SO-101 arm")
# slot numbers 1..6 just below each rack base, rack name tag below them
def slot_numbers(x0, x1, y, dcol="#8a4a12"):
    f = font(27)
    for k in range(6):
        cx = x0 + (x1 - x0) * (k + 0.5) / 6
        d.text((cx - 8, y), str(k + 1), fill=dcol, font=f)
slot_numbers(LRACK[0], LRACK[2], LRACK[3] + 10)
slot_numbers(RRACK[0], RRACK[2], RRACK[3] + 10)
text_tag(d, (LRACK[0], LRACK[3] + 48), "Left rack", "#e08a29", sz=26)
text_tag(d, (RRACK[0], RRACK[3] + 48), "Right rack", "#e08a29", sz=26)
# backdrop notes
text_tag(d, (28, 28), "vials: red / green / cyan  (target + distractors)", "#333333", sz=25)
text_tag(d, (28, 70), "slots numbered 1-6, left to right in this fixed side view", "#0a8a55", sz=25)
a.save(os.path.join(IMGS, "scene_annotated.png"))

print("saved scene_annotated.png to", IMGS)
