# -*- coding: utf-8 -*-
"""Renders the ORIGINAL deck (the .pptx in the repo root) into slide images.

Nothing is redesigned: text, colours, photos and layout are taken straight from
the PowerPoint file. The output is PNG slides + PDF + a PPTX where every slide
is a single picture, so the design can't shift anywhere.
"""
import glob
import os
import shutil
import sys
import zipfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pptxrender as pr  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SOURCE = os.path.join(ROOT, "Эстетизация_принцип_эстетизации_в_СКД (1).pptx")
WORK = "/tmp/sezd_render"

OUT = os.path.join(HERE, "original")
SLIDES = os.path.join(OUT, "slides")
DL = os.path.join(OUT, "download")


def unpack():
    if os.path.isdir(WORK):
        shutil.rmtree(WORK)
    os.makedirs(WORK, exist_ok=True)
    with zipfile.ZipFile(SOURCE) as z:
        z.extractall(WORK)


def slide_order():
    """Slides in presentation order (not by file name)."""
    pres = os.path.join(WORK, "ppt", "presentation.xml")
    rels = os.path.join(WORK, "ppt", "_rels", "presentation.xml.rels")
    import re
    ids = re.findall(r'<p:sldId [^>]*r:id="(rId\d+)"', open(pres, encoding="utf-8").read())
    rmap = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="([^"]+)"', open(rels, encoding="utf-8").read()))
    out = []
    for rid in ids:
        t = rmap.get(rid)
        if t and t.startswith("slides/"):
            out.append(os.path.join(WORK, "ppt", t))
    return out


def main(ss=288):
    unpack()
    os.makedirs(SLIDES, exist_ok=True)
    os.makedirs(DL, exist_ok=True)

    ctx = pr.Ctx(None, os.path.join(WORK, "ppt", "slides"), os.path.join(WORK, "ppt", "media"))
    pngs, small = [], []
    for i, path in enumerate(slide_order(), 1):
        img = pr.render_slide(path, ctx, ss)
        out = os.path.join(SLIDES, "%02d.png" % i)
        img.save(out, optimize=True)
        pngs.append(out)
        s = img.resize((3000, 1688), Image.LANCZOS)
        jp = os.path.join(DL, "_page%02d.jpg" % i)
        s.save(jp, quality=94, subsampling=0, optimize=True)
        small.append(jp)
        print("rendered", os.path.basename(out), img.size)

    # PDF: 13.333 x 7.5 in pages, exactly the slide proportions
    import img2pdf
    layout = img2pdf.get_layout_fun((img2pdf.in_to_pt(13.3333), img2pdf.in_to_pt(7.5)))
    pdf = os.path.join(DL, "estetizaciya-prezentaciya.pdf")
    with open(pdf, "wb") as f:
        f.write(img2pdf.convert(small, layout_fun=layout))

    # PPTX: one full-bleed picture per slide
    from pptx import Presentation
    from pptx.util import Emu
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
    blank = prs.slide_layouts[6]
    for jp in small:
        sl = prs.slides.add_slide(blank)
        sl.shapes.add_picture(jp, 0, 0, width=prs.slide_width, height=prs.slide_height)
    pptx = os.path.join(DL, "estetizaciya-prezentaciya.pptx")
    prs.save(pptx)

    # ZIP with the full-resolution PNGs
    zip_path = os.path.join(DL, "slajdy-png.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in pngs:
            z.write(p, os.path.basename(p))

    # contact sheet
    cols, rows, tw, th, gap = 3, 4, 600, 338, 18
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * gap, rows * th + (rows + 1) * gap), (236, 236, 236))
    for i, p in enumerate(pngs):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS)
        sheet.paste(im, (gap + (i % cols) * (tw + gap), gap + (i // cols) * (th + gap)))
    sheet.save(os.path.join(OUT, "overview.png"), optimize=True)

    for f in (pdf, pptx, zip_path):
        print(os.path.basename(f), "%.1f MB" % (os.path.getsize(f) / 1e6))


if __name__ == "__main__":
    main()
