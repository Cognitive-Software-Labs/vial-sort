#!/usr/bin/env python3
"""Annotate ~/Downloads/setup.png (wide over-the-shoulder rig photo) with labeled
bounding boxes -> docs/imgs/setup_annotated.png.
Run: python ee/annotate_setup_v5.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

SRC = os.path.expanduser("~/Downloads/setup.png")
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs", "imgs", "setup_annotated.png"))

im = Image.open(SRC).convert("RGB")
W, H = im.size
d = ImageDraw.Draw(im)

def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              os.path.join(os.path.dirname(__import__("matplotlib").__file__),
                           "mpl-data", "fonts", "ttf", "DejaVuSans-Bold.ttf")]:
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def box(xyxy, color, label, above=True, sz=34, lw=6):
    d.rectangle(xyxy, outline=color, width=lw)
    f = font(sz); tw = d.textlength(label, font=f); th = sz + 8
    x0, y0, x1, y1 = xyxy
    lx = x0
    ly = y0 - th - 2 if above else y1 + 2
    ly = max(2, min(ly, H - th - 2))
    d.rectangle([lx, ly, lx + tw + 14, ly + th], fill=color)
    d.text((lx + 7, ly + 3), label, fill="white", font=f)

# boxes (x0,y0,x1,y1) on the 1848x851 photo
box((15, 470, 335, 628),  "#1f6fb2", "discard bin", above=True)
box((295, 388, 540, 565), "#e08a29", "racks", above=True)
box((543, 378, 700, 543), "#e08a29", "", above=True)               # 2nd rack, same color
box((412, 222, 566, 548), "#7b5aa6", "follower arm", above=True)
box((585, 605, 1045, 848),"#c1553b", "leader arm (teleop)", above=True)
box((405, 58, 590, 132),  "#0a8a55", "top camera", above=False)
box((840, 470, 975, 572), "#0a8a55", "side camera", above=True)

im.save(OUT)
print("saved", OUT, im.size)
