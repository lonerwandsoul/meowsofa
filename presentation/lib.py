# -*- coding: utf-8 -*-
"""Rendering helpers for the slide deck (plain PIL, no external renderer)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps

W, H = 1920, 1080
SS = 2  # supersampling
BASE = os.path.dirname(os.path.abspath(__file__))
A = lambda *p: os.path.join(BASE, "assets", *p)

# --- palette: warm paper + ink + one accent (deep red lacquer) ---
PAPER = (243, 238, 229)
PAPER_D = (231, 223, 209)
INK = (28, 25, 22)
INK_S = (86, 79, 71)
INK_M = (120, 111, 100)
ACCENT = (150, 38, 33)
DARK = (20, 18, 16)

F_ROMAN = "PlayfairDisplay.ttf"
F_ITAL = "PlayfairDisplay-Italic.ttf"
F_SANS = "GolosText.ttf"

_fcache = {}


def F(kind, size, weight=None):
    key = (kind, size, weight)
    if key in _fcache:
        return _fcache[key]
    f = ImageFont.truetype(A(kind), int(size * SS))
    if weight is not None:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    _fcache[key] = f
    return f


def canvas(bg=PAPER):
    img = Image.new("RGB", (W * SS, H * SS), bg)
    return img


def grain(img, amount=0.055, seed=3):
    """Subtle paper/film grain so flat fills don't look synthetic."""
    import random
    w, h = 480, 270
    n = Image.new("L", (w, h))
    rnd = random.Random(seed)
    px = []
    for i in range(w * h):
        px.append(rnd.randint(118, 138))
    n.putdata(px)
    n = n.resize((W * SS, H * SS), Image.BICUBIC)
    noise = Image.merge("RGB", (n, n, n))
    return Image.blend(img, noise, amount)


def text_w(d, s, font, tracking=0.0):
    if not s:
        return 0
    if tracking == 0:
        return d.textlength(s, font=font)
    return sum(d.textlength(ch, font=font) for ch in s) + tracking * SS * (len(s) - 1)


def draw_text(img, xy, s, font, fill=INK, tracking=0.0, anchor="la"):
    """Draw text with optional letter-spacing (px). Anchor: l/m/r + a/s/m/d."""
    d = ImageDraw.Draw(img)
    x, y = xy[0] * SS, xy[1] * SS
    if tracking == 0:
        d.text((x, y), s, font=font, fill=fill, anchor=anchor)
        return
    total = text_w(d, s, font, tracking)
    ha = anchor[0]
    if ha == "m":
        x -= total / 2
    elif ha == "r":
        x -= total
    adv = 0
    for ch in s:
        d.text((x + adv, y), ch, font=font, fill=fill, anchor="l" + anchor[1])
        adv += d.textlength(ch, font=font) + tracking * SS


def wrap(d, s, font, max_w):
    words = s.split()
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def para(img, xy, s, font, max_w, lh=1.32, fill=INK_S, first=None):
    """Draw a wrapped paragraph; returns the y (layout px) after the last line."""
    d = ImageDraw.Draw(img)
    x, y = xy[0] * SS, xy[1] * SS
    lines = wrap(d, s, font, max_w * SS)
    step = font.size * lh
    for i, ln in enumerate(lines):
        d.text((x, y + i * step), ln, font=font, fill=fill)
    return y / SS + len(lines) * step / SS


def para_lines(d, s, font, max_w):
    return wrap(d, s, font, max_w)


def cover(im, w, h, focus=(0.5, 0.5), zoom=1.0):
    im = im.convert("RGB")
    iw, ih = im.size
    s = max(w / iw, h / ih) * zoom
    nw, nh = int(iw * s + 0.5), int(ih * s + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    x = int((nw - w) * focus[0])
    y = int((nh - h) * focus[1])
    return im.crop((x, y, x + w, y + h))


def duotone(im, dark=(26, 22, 19), light=(246, 240, 229), contrast=1.0, gamma=1.0):
    g = ImageOps.grayscale(im)
    if contrast != 1.0:
        g = ImageEnhance.Contrast(g).enhance(contrast)
    g = g.point(lambda v: int(255 * ((v / 255.0) ** gamma)))
    return Image.merge("RGB", [g, g, g]).point(_flat_lut(dark, light, 1.0))


def _flat_lut(dark, light, gamma):
    r = [int(dark[0] + (light[0] - dark[0]) * ((i / 255.0) ** gamma)) for i in range(256)]
    g = [int(dark[1] + (light[1] - dark[1]) * ((i / 255.0) ** gamma)) for i in range(256)]
    b = [int(dark[2] + (light[2] - dark[2]) * ((i / 255.0) ** gamma)) for i in range(256)]
    return r + g + b


def vignette(img, strength=0.55):
    w, h = img.size
    mask = Image.new("L", (w // 8, h // 8), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse((-w // 24, -h // 24, w // 8 + w // 24, h // 8 + h // 24), fill=255)
    mask = mask.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(w // 40))
    dark = Image.new("RGB", (w, h), (10, 8, 6))
    return Image.composite(img, Image.blend(img, dark, strength), mask)


def scrim(img, side="left", frac=0.62, color=DARK, max_alpha=242, power=1.5):
    """Gradient overlay fading from one edge — professional text over photo."""
    w, h = img.size
    grad = Image.new("L", (w, 1), 0)
    px = grad.load()
    span = max(1, int(w * frac))
    for x in range(w):
        if side == "left":
            t = max(0.0, 1.0 - x / span)
        elif side == "right":
            t = max(0.0, 1.0 - (w - 1 - x) / span)
        else:  # bottom
            t = 0
        px[x, 0] = int(255 * (t ** power))
    if side in ("bottom", "top"):
        grad = Image.new("L", (1, h), 0)
        px = grad.load()
        for y in range(h):
            if side == "bottom":
                t = max(0.0, 1.0 - (h - 1 - y) / (h * frac))
            else:
                t = max(0.0, 1.0 - y / (h * frac))
            px[0, y] = int(255 * (t ** power))
    grad = grad.resize((w, h)).filter(ImageFilter.GaussianBlur(w // 60))
    ov = Image.new("RGB", (w, h), color)
    return Image.composite(ov, img, grad.point(lambda v: int(v * max_alpha / 255)))


def hairline(img, x1, y1, x2, y2, color=INK_M, width=1.0, alpha=255):
    w = max(1, int(width * SS))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.line([x1 * SS, y1 * SS, x2 * SS, y2 * SS], fill=color + (alpha,), width=w)
    img.paste(Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB"), (0, 0))


def finish(img, path, quality=95):
    out = img.resize((W, H), Image.LANCZOS)
    if path.endswith(".jpg"):
        out.save(path, quality=quality, subsampling=0, optimize=True)
    else:
        out.save(path, optimize=True)
    return out


def shade(img, box, color, alpha):
    """Rounded translucent panel."""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rectangle([box[0] * SS, box[1] * SS, box[2] * SS, box[3] * SS], fill=color + (alpha,))
    img.paste(Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB"), (0, 0))
