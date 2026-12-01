# -*- coding: utf-8 -*-
"""Exports the slide images to PDF and to a PPTX where every slide is one image."""
import glob
import os
import sys

import img2pdf
from PIL import Image
from pptx import Presentation
from pptx.util import Emu

BASE = os.path.dirname(os.path.abspath(__file__))
SLIDES = sorted(glob.glob(os.path.join(BASE, "slides", "*.png")))
OUT = os.path.join(BASE, "out")
os.makedirs(OUT, exist_ok=True)

DPI = 200
JPEG_Q = 92


def jpegs():
    tmp = os.path.join(OUT, "_pages")
    os.makedirs(tmp, exist_ok=True)
    paths = []
    for p in SLIDES:
        q = os.path.join(tmp, os.path.basename(p).replace(".png", ".jpg"))
        Image.open(p).convert("RGB").save(q, quality=JPEG_Q, subsampling=0, optimize=True)
        paths.append(q)
    return paths


def build_pdf(paths):
    layout = img2pdf.get_layout_fun((img2pdf.in_to_pt(1920 / DPI), img2pdf.in_to_pt(1080 / DPI)))
    out = os.path.join(OUT, "estetizaciya-prezentaciya.pdf")
    with open(out, "wb") as f:
        f.write(img2pdf.convert(paths, layout_fun=layout, rotation=img2pdf.Rotation.ifvalid))
    return out


def build_pptx(paths):
    prs = Presentation()
    prs.slide_width = Emu(12192000)
    prs.slide_height = Emu(6858000)
    blank = prs.slide_layouts[6]
    for p in paths:
        s = prs.slides.add_slide(blank)
        s.shapes.add_picture(p, 0, 0, width=prs.slide_width, height=prs.slide_height)
    out = os.path.join(OUT, "estetizaciya-prezentaciya.pptx")
    prs.save(out)
    return out


if __name__ == "__main__":
    pages = jpegs()
    pdf = build_pdf(pages)
    pptx = build_pptx(pages)
    for f in (pdf, pptx):
        print(f"{os.path.basename(f)}  {os.path.getsize(f)/1e6:.1f} MB")
