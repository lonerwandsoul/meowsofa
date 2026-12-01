# -*- coding: utf-8 -*-
"""Tiny renderer for the *original* .pptx: reads shapes/text/photos straight
from the OOXML package and paints every slide with PIL.

Fonts are metric-compatible substitutes for the ones named in the file:
Times New Roman -> Tinos, Arial -> Arimo, Arial Black -> Archivo Black.
"""
import os
import re
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")

EMU = 914400.0
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

DEFAULT_CLR = (0, 0, 0)


# ---------------------------------------------------------------- fonts
def px(size_pt, ss):
    """points -> pixels for a canvas of `ss` pixels per inch."""
    return size_pt * ss / 72.0


def font(name, size_pt, bold=False, italic=False, ss=144):
    name = (name or "Arial").lower()
    if "times" in name or "georgia" in name or "serif" in name or "mincho" in name:
        key = ("B" if bold else "") + ("I" if italic else "")
        f = os.path.join(FONTS, "Tinos-%s.ttf" % {"": "Regular", "B": "Bold", "I": "Italic",
                                                  "BI": "BoldItalic"}[key])
        return ImageFont.truetype(f, max(1, int(px(size_pt, ss))))
    if "arial black" in name or "black" in name:
        # Archivo Black has no Cyrillic -> heavy Golos Text keeps the same look
        ft = ImageFont.truetype(os.path.join(HERE, "assets", "GolosText.ttf"),
                                max(1, int(px(size_pt, ss))))
        try:
            ft.set_variation_by_axes([900])
        except Exception:
            pass
        return ft
    f = os.path.join(FONTS, "Arimo-Italic.ttf" if italic else "Arimo.ttf")
    ft = ImageFont.truetype(f, max(1, int(px(size_pt, ss))))
    if bold:
        try:
            ft.set_variation_by_axes([700])
        except Exception:
            pass
    return ft


# ---------------------------------------------------------------- xml bits
def color_of(el):
    """<a:solidFill> child -> (r,g,b) or None."""
    if el is None:
        return None
    sf = el.find(A + "solidFill")
    if sf is None:
        return None
    c = sf.find(A + "srgbClr")
    if c is not None:
        v = c.get("val")
        return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))
    sc = sf.find(A + "schemeClr")
    if sc is not None:
        return {"tx1": (0, 0, 0), "bg1": (255, 255, 255)}.get(sc.get("val"), DEFAULT_CLR)
    return None


def align_of(pPr):
    algn = pPr.find(A + "algn") if pPr is not None else None
    return algn.get("val") if algn is not None else "l"


def line_spacing(pPr):
    if pPr is None:
        return None
    ls = pPr.find(A + "lnSpc")
    if ls is None:
        return None
    pct = ls.find(A + "spcPct")
    if pct is not None:
        return int(pct.get("val")) / 100000.0
    return None


def def_rpr(sp):
    """Default run properties of the shape (lstStyle lvl1 or first run)."""
    for tag in (".//" + A + "lstStyle/" + A + "lvl1pPr/" + A + "defRPr",):
        el = sp.find(tag)
        if el is not None:
            return el
    for r in sp.iter(A + "rPr"):
        return r
    return None


class Ctx:
    def __init__(self, pres, slides_dir, media_dir, scale=1.0):
        self.pres = pres
        self.slides_dir = slides_dir
        self.media_dir = media_dir
        self.scale = scale


def rels_for(slides_dir, slide_file):
    rel_path = os.path.join(slides_dir, "_rels", os.path.basename(slide_file) + ".rels")
    out = {}
    if os.path.exists(rel_path):
        root = ET.parse(rel_path).getroot()
        for rel in root:
            out[rel.get("Id")] = rel.get("Target")
    return out


# ---------------------------------------------------------------- drawing
def draw_text_frame(img, sp, ctx, ss):
    spPr = sp.find(P + "spPr")
    xfrm = spPr.find(A + "xfrm") if spPr is not None else None
    if xfrm is None:
        body = sp.find(P + "txBody")
        xfrm = body.find(A + "bodyPr") if body is not None else None
        return
    off, ext = xfrm.find(A + "off"), xfrm.find(A + "ext")
    if off is None or ext is None:
        return
    x, y = float(off.get("x")) / EMU, float(off.get("y")) / EMU
    w, h = float(ext.get("cx")) / EMU, float(ext.get("cy")) / EMU
    body = sp.find(P + "txBody")
    if body is None:
        return
    bp = body.find(A + "bodyPr")
    anchor = bp.get("anchor") if bp is not None else "t"

    wrap_el = bp.find(A + "wrap") if bp is not None else None  # usually attribute
    ins = 0.05
    if bp is not None:
        ins = float(bp.get("lIns", 91440)) / EMU

    paras = body.findall(A + "p")
    dr = def_rpr(sp)
    box_w_pt = (w - 2 * ins) * 72.0

    def runs_of(p):
        pPr = p.find(A + "pPr")
        runs = []
        for r in p.findall(A + "r"):
            rPr = r.find(A + "rPr")
            t = r.find(A + "t")
            if t is None or t.text is None or t.text == "":
                continue
            sz = float(rPr.get("sz", 1800)) / 100.0 if rPr is not None else 18.0
            b = rPr is not None and rPr.get("b") in ("1", "true")
            i = rPr is not None and rPr.get("i") in ("1", "true")
            face = None
            clr = None
            if rPr is not None:
                lat = rPr.find(A + "latin")
                if lat is not None:
                    face = lat.get("typeface")
                clr = color_of(rPr)
            if face is None and dr is not None:
                lat = dr.find(A + "latin")
                face = lat.get("typeface") if lat is not None else None
            if clr is None and dr is not None:
                clr = color_of(dr)
            runs.append(dict(text=t.text, size=sz, bold=b, italic=i, face=face,
                             color=clr or DEFAULT_CLR))
        if not runs:
            runs = [dict(text="", size=18.0, bold=False, italic=False, face=None, color=DEFAULT_CLR)]
        return runs, pPr

    # a measuring canvas (144 px per inch == 2x the final slide)
    meas = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    laid = []
    total = 0.0
    for p in paras:
        runs, pPr = runs_of(p)
        lsp = line_spacing(pPr)
        algn = align_of(pPr)
        maxsize = max(r["size"] for r in runs)
        step = maxsize * 1.2 * (lsp if lsp else 1.0)
        # split into visual lines
        lines, cur, cur_w = [], [], 0.0
        for rn in runs:
            f = font(rn["face"], rn["size"], rn["bold"], rn["italic"], 144)
            words = re.split(r"(\s+)", rn["text"])
            for wd in words:
                if wd == "":
                    continue
                wd = wd.replace("\v", " ").replace("\n", " ").replace("\r", " ")
                wpx = meas.textlength(wd, font=f)
                wpt = wpx * 72.0 / 144.0
                if cur_w + wpt > box_w_pt and cur and wd.strip():
                    lines.append(cur)
                    cur, cur_w = [], 0.0
                    if wd.isspace():
                        continue
                cur.append((wd, f, wpx, rn, wpt))
                cur_w += wpt
        if cur:
            lines.append(cur)
        if not lines:
            lines = [[]]
        for ln in lines:
            laid.append(dict(items=ln, step=step, algn=algn, maxsize=maxsize))
            total += step

    d = ImageDraw.Draw(img)
    top_px = y * ss
    if anchor == "ctr":
        top_px = (y + h / 2.0) * ss - px(total, ss) / 2.0
    elif anchor == "b":
        top_px = (y + h) * ss - px(total, ss)

    cy = top_px
    for ln in laid:
        widths = [it[2] for it in ln["items"]]
        tw = sum(widths)
        box_w_px = (w - 2 * ins) * ss
        if ln["algn"] == "ctr":
            cx = (x + ins) * ss + (box_w_px - tw) / 2.0
        elif ln["algn"] == "r":
            cx = (x + w - ins) * ss - tw
        else:
            cx = (x + ins) * ss
        fbase = font(None, ln["maxsize"], False, False, ss)
        asc, desc = fbase.getmetrics()
        base = cy + asc
        for (txt, f, wpx, rn, wpt) in ln["items"]:
            d.text((cx, base), txt, font=f, fill=rn["color"], anchor="ls")
            cx += wpx
        cy += asc + desc


def draw_shape_fill(img, sp, ss):
    spPr = sp.find(P + "spPr")
    if spPr is None:
        return
    xfrm = spPr.find(A + "xfrm")
    if xfrm is None:
        return
    off, ext = xfrm.find(A + "off"), xfrm.find(A + "ext")
    if off is None or ext is None:
        return
    x, y = float(off.get("x")) / EMU, float(off.get("y")) / EMU
    w, h = float(ext.get("cx")) / EMU, float(ext.get("cy")) / EMU
    geom = spPr.find(A + "prstGeom")
    prst = geom.get("prst") if geom is not None else "rect"
    fill = color_of(spPr)
    line = None
    ln = spPr.find(A + "ln")
    if ln is not None:
        line = color_of(ln)
    if fill is None and line is None:
        return
    box = [x * ss, y * ss, (x + w) * ss, (y + h) * ss]
    d = ImageDraw.Draw(img)
    if prst == "ellipse":
        d.ellipse(box, fill=fill, outline=line, width=max(1, int(1.5 * ss)) if line else 0)
    else:
        d.rectangle(box, fill=fill, outline=line, width=max(1, int(1.5 * ss)) if line else 0)


def draw_picture(img, pic, ctx, ss):
    xfrm = pic.find(".//" + A + "xfrm")
    if xfrm is None:
        return
    off, ext = xfrm.find(A + "off"), xfrm.find(A + "ext")
    x, y = float(off.get("x")) / EMU, float(off.get("y")) / EMU
    w, h = float(ext.get("cx")) / EMU, float(ext.get("cy")) / EMU
    blip = pic.find(".//" + A + "blip")
    rid = blip.get(R + "embed") if blip is not None else None
    target = ctx.rels.get(rid)
    if not target:
        return
    path = os.path.normpath(os.path.join(ctx.slides_dir, target))
    if not os.path.exists(path):
        return
    im = Image.open(path).convert("RGB")
    tw, th = max(1, int(w * ss)), max(1, int(h * ss))
    im = im.resize((tw, th), Image.LANCZOS)
    img.paste(im, (int(x * ss), int(y * ss)))


# ---------------------------------------------------------------- slide
def render_slide(slide_path, ctx, ss):
    root = ET.parse(slide_path).getroot()
    img = Image.new("RGB", (int(round(13.3333 * ss)), int(round(7.5 * ss))), (255, 255, 255))
    ctx.slides_dir = os.path.dirname(os.path.abspath(slide_path))
    ctx.rels = rels_for(ctx.slides_dir, slide_path)
    tree = root.find(".//" + P + "spTree")
    for el in list(tree):
        tag = el.tag
        if tag == P + "sp":
            draw_shape_fill(img, el, ss)
        elif tag == P + "pic":
            draw_picture(img, el, ctx, ss)
        elif tag == P + "grpSp":
            for sub in el:
                if sub.tag == P + "sp":
                    draw_shape_fill(img, sub, ss)
                elif sub.tag == P + "pic":
                    draw_picture(img, sub, ctx, ss)
    # text last so it stays on top
    for el in list(tree):
        if el.tag == P + "sp":
            draw_text_frame(img, el, ctx, ss)
    return img
