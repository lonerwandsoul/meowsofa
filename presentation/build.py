# -*- coding: utf-8 -*-
"""Builds 12 slide images (1920x1080) for the deck about the principle of
aestheticization in social-cultural activity.

Everything is drawn with PIL and saved as finished PNGs, so the deck looks
identical everywhere and nothing can shift or break.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import (W, H, SS, A, PAPER, PAPER_D, INK, INK_S, INK_M, ACCENT, DARK,
                 F, F_ROMAN, F_ITAL, F_SANS, canvas, draw_text, para,
                 para_lines, cover, duotone, scrim, hairline, finish, shade)
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "slides")
os.makedirs(OUT, exist_ok=True)

ML, MR = 132, 132          # margins
CW = W - ML - MR           # content width
CREAM = (222, 212, 195)
GREY = (196, 186, 171)
FOOT_LABEL = "Эстетизация · принцип социально-культурной деятельности"
SAFE_BOTTOM = 940          # body copy must end above this line


# ---------------------------------------------------------------- furniture
def kicker(img, x, y, s, color=INK_M, size=19, tracking=2.6):
    draw_text(img, (x, y), s.upper(), F(F_SANS, size, 600), fill=color, tracking=tracking)


def footer(img, n, dark=False):
    col = (146, 136, 122) if dark else INK_M
    draw_text(img, (ML, 1014), FOOT_LABEL, F(F_SANS, 17, 500), fill=col, tracking=1.0)
    draw_text(img, (W - MR, 1012), f"{n:02d}", F(F_ROMAN, 19, 500), fill=col, anchor="ra")


def emblem(img, x, y, h=104, dark_bg=False):
    """Institute emblem on a clean plate (real colours, no fake recolouring)."""
    src = Image.open(A("image1.png")).convert("RGB")
    pad = 10
    ih = h * SS
    iw = int(src.width * ih / src.height)
    pw, ph = iw + pad * 2 * SS, ih + pad * 2 * SS
    plate = Image.new("RGB", (pw, ph), (255, 255, 255) if dark_bg else (250, 246, 239))
    plate.paste(src.resize((iw, ih), Image.LANCZOS), (pad * SS, pad * SS))
    mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=10 * SS, fill=255)
    img.paste(plate, (int(x * SS), int(y * SS)), mask)
    return pw / SS, ph / SS


def item(img, x, y, num, label, body, w, dark=False, label_size=21, body_size=21,
         num_color=None, line=1.5, gap=16):
    """Numbered block. Returns bottom y (layout px)."""
    d = ImageDraw.Draw(img)
    col_l = (246, 241, 232) if dark else INK
    col_b = (198, 189, 175) if dark else INK_S
    draw_text(img, (x, y), num, F(F_ROMAN, 22, 500), fill=num_color or ACCENT)
    ly = y + 34
    lf = F(F_SANS, label_size, 700)
    for i, ln in enumerate(para_lines(d, label, lf, w * SS)):
        draw_text(img, (x, ly + i * label_size * 1.32), ln, lf, fill=col_l, tracking=0.2)
    ly += len(para_lines(d, label, lf, w * SS)) * label_size * 1.32 + 6
    by = para(img, (x, ly), body, F(F_SANS, body_size, 400), w, lh=line, fill=col_b)
    return by


def accent_rule(img, x, y, w=96, color=ACCENT):
    hairline(img, x, y, x + w, y, color=color, width=2.0)


def headline(img, x, y, s, size=78, color=INK, weight=600):
    draw_text(img, (x, y), s, F(F_ROMAN, size, weight), fill=color)


def subline(img, x, y, s, size=62, color=ACCENT):
    draw_text(img, (x - 2, y), s, F(F_ITAL, size, 400), fill=color)


# ---------------------------------------------------------------- 01 cover
def s01():
    img = canvas(DARK)
    ph = duotone(cover(Image.open(A("image9.jpg")), W * SS, H * SS, focus=(0.60, 0.42)),
                 dark=(18, 15, 12), light=(238, 226, 206), contrast=1.06, gamma=0.95)
    img.paste(ph, (0, 0))
    img = scrim(img, "left", frac=0.92, color=(15, 12, 10), max_alpha=250, power=0.9)
    img = scrim(img, "bottom", frac=0.42, color=(15, 12, 10), max_alpha=225, power=1.6)

    x = ML
    pw, phh = emblem(img, x, 92, h=104, dark_bg=True)
    ty = 96 + phh + 40
    draw_text(img, (x, ty), "Санкт-Петербургский государственный\nинститут культуры",
              F(F_SANS, 19, 500), fill=(206, 194, 176))
    draw_text(img, (x, ty + 58), "Факультет социально-культурных технологий",
              F(F_SANS, 18, 400), fill=(158, 147, 132))

    accent_rule(img, x, 440, w=110, color=(198, 170, 138))
    headline(img, x - 4, 470, "Эстетизация", size=142, color=(246, 240, 231))
    subline(img, x, 630, "как философская категория", size=56, color=(228, 208, 180))
    draw_text(img, (x + 2, 706), "и принцип социально-культурной деятельности",
              F(F_SANS, 27, 400), fill=(196, 185, 170))

    hairline(img, x, 782, W - MR, 782, color=(118, 108, 96), width=1.0)

    f_lab = F(F_SANS, 15, 600)
    f_val = F(F_SANS, 21, 500)
    f_sub = F(F_SANS, 17, 400)
    draw_text(img, (x, 812), "ВЫПОЛНИЛИ", f_lab, fill=(150, 138, 122), tracking=2.4)
    draw_text(img, (x, 842), "София Немировец, Дарья Полагушина", f_val, fill=(236, 229, 216))
    draw_text(img, (x, 872), "студентки группы ФСКТ/БО441-1/1", f_sub, fill=(170, 158, 142))

    draw_text(img, (x + 566, 812), "РУКОВОДИТЕЛЬ", f_lab, fill=(150, 138, 122), tracking=2.4)
    draw_text(img, (x + 566, 842), "Надежда Дмитриевна Каминская", f_val, fill=(236, 229, 216))
    draw_text(img, (x + 566, 872), "доцент, кандидат педагогических наук", f_sub, fill=(170, 158, 142))

    draw_text(img, (W - MR, 946), "Санкт-Петербург · 2026", F(F_SANS, 18, 500),
              fill=(168, 156, 140), anchor="ra")
    return finish(img, os.path.join(OUT, "01-cover.png"))


# ---------------------------------------------------------------- 02
def s02():
    img = canvas(PAPER)
    pw = 690
    ph = duotone(cover(Image.open(A("image2.jpg")), pw * SS, H * SS, focus=(0.42, 0.32)),
                 dark=(30, 24, 20), light=(240, 232, 219), contrast=1.0, gamma=1.0)
    img.paste(ph, ((W - pw) * SS, 0))
    img = scrim(img, "right", frac=0.08, color=PAPER, max_alpha=110, power=2.6)

    x, y = ML, 118
    kicker(img, x, y, "01  ·  Система принципов")
    headline(img, x, y + 44, "Особое место принципа", size=64)
    headline(img, x, y + 122, "эстетизации", size=64)
    accent_rule(img, x, y + 232)
    para(img, (x, y + 266), "Социально-культурная деятельность опирается на систему принципов — "
         "исходных положений, которые задают её содержание, формы, методы и направленность.",
         F(F_SANS, 26, 400), 900, lh=1.5, fill=INK_S)

    gut = 44
    cw = (870 - 2 * gut) // 3
    top = 636
    hairline(img, x, top - 42, x + 870, top - 42, color=GREY, width=1.0)
    item(img, x, top, "1", "Система принципов",
         "Принципы не равны по весу: они задают разные уровни работы.", cw,
         label_size=19, body_size=19)
    item(img, x + cw + gut, top, "2", "Один из немногих",
         "Принцип эстетизации объясняет и смысл деятельности, и её форму.", cw + 30,
         label_size=19, body_size=19)
    item(img, x + 2 * (cw + gut), top, "3", "Философия и практика",
         "Он соединяет эстетическое отношение к миру с практикой досуга.", cw + 40,
         label_size=19, body_size=19)
    footer(img, 2)
    return finish(img, os.path.join(OUT, "02-place.png"))


# ---------------------------------------------------------------- 03
def s03():
    img = canvas(DARK)
    pw = 780
    ph = duotone(cover(Image.open(A("image3.jpg")), pw * SS, H * SS, focus=(0.5, 0.40)),
                 dark=(22, 17, 14), light=(236, 226, 210), contrast=1.10, gamma=0.92)
    img.paste(ph, ((W - pw) * SS, 0))
    img = scrim(img, "left", frac=0.16, color=(20, 17, 14), max_alpha=250, power=2.4)

    x = ML
    kicker(img, x, 116, "02  ·  Истоки", color=(172, 156, 136))
    headline(img, x, 160, "Эстетическое как", size=60, color=(245, 239, 230))
    headline(img, x, 226, "особый способ", size=60, color=(245, 239, 230))
    subline(img, x, 292, "отношения к миру", size=60)
    para(img, (x, 400), "Отдельной дисциплиной эстетика становится в XVIII веке — "
         "и почти сразу перестаёт быть только теорией искусства.",
         F(F_SANS, 23, 400), 620, lh=1.5, fill=(184, 174, 160))

    top = 548
    hairline(img, x, top - 44, 1010, top - 44, color=(92, 82, 72), width=1.0)
    item(img, x, top, "01", "Aisthesis",
         "Термин восходит к греческому — «чувственное восприятие».", 290,
         dark=True, label_size=20, body_size=19, num_color=(200, 158, 126))
    item(img, x + 330, top, "02", "А. Баумгартен",
         "Определил эстетику как науку о чувственном познании.", 290,
         dark=True, label_size=20, body_size=19, num_color=(200, 158, 126))
    item(img, x + 660, top, "03", "И. Кант",
         "Эстетическое суждение — незаинтересованное удовольствие от созерцания формы.",
         290, dark=True, label_size=20, body_size=19, num_color=(200, 158, 126))

    hairline(img, x, 812, 1010, 812, color=(80, 71, 62), width=1.0)
    para(img, (x, 838), "Эстетическое встаёт рядом с практическим и теоретическим "
         "отношением к миру — и не сводится ни к одному из них.",
         F(F_ITAL, 28, 400), 840, lh=1.35, fill=(206, 188, 164))
    footer(img, 3, dark=True)
    return finish(img, os.path.join(OUT, "03-origins.png"))


# ---------------------------------------------------------------- 04
def s04():
    img = canvas(PAPER)
    x = ML
    kicker(img, x, 118, "03  ·  Границы понятия")
    headline(img, x, 164, "За пределами искусства", size=72)

    qf = F(F_ITAL, 40, 400)
    q = ("Эстетическое перестаёт быть делом одного искусства: оно становится "
         "способом видеть природу, труд, быт и общественную жизнь.")
    y = 320
    for i, ln in enumerate(para_lines(ImageDraw.Draw(img), q, qf, 1330)):
        draw_text(img, (x, y + i * 54), ln, qf, fill=(60, 53, 46))
    accent_rule(img, x + 2, y + 4 * 54 + 26, w=96)

    items = [
        ("Эстетизация",
         "Распространение эстетического отношения за пределы искусства: придание явлениям "
         "природы, труда, быта и общественной жизни эстетических характеристик."),
        ("Сквозь призму прекрасного",
         "Взгляд на повседневность как на то, что может быть гармоничным, соразмерным "
         "и выразительным — а не только полезным."),
        ("Гегель и Маркс",
         "Искусство как чувственное явление идеи; у Маркса — способность человека "
         "«производить по законам красоты»."),
    ]
    top = 640
    cw, gut = 500, 66
    hairline(img, x, top - 44, W - MR, top - 44, color=GREY, width=1.0)
    for i, (lab, body) in enumerate(items):
        bx = x + i * cw + i * gut
        draw_text(img, (bx, top), lab, F(F_SANS, 20, 700), fill=INK, tracking=0.8)
        para(img, (bx, top + 34), body, F(F_SANS, 20, 400), cw - 20, lh=1.55, fill=INK_S)

    hairline(img, x, 900, W - MR, 900, color=GREY, width=1.0)
    draw_text(img, (x, 924), "Эстетизация — сущностная характеристика человеческого "
              "преобразования мира.", F(F_ITAL, 29, 400), fill=ACCENT)
    footer(img, 4)
    return finish(img, os.path.join(OUT, "04-beyond-art.png"))


# ---------------------------------------------------------------- 05
def s05():
    img = canvas(PAPER)
    pw = 840
    ph = duotone(cover(Image.open(A("image5.jpg")), pw * SS, H * SS, focus=(0.5, 0.5)),
                 dark=(26, 21, 18), light=(238, 229, 215), contrast=1.12, gamma=0.95)
    img.paste(ph, (0, 0))
    img = scrim(img, "right", frac=0.10, color=PAPER, max_alpha=140, power=2.6)

    x = pw + 130
    w = W - MR - x
    kicker(img, x, 116, "04  ·  XX век")
    headline(img, x, 160, "Эстетизация", size=62)
    subline(img, x, 226, "становится спором", size=62)
    para(img, (x, 336), "В XX веке вопрос смещается: важно не только то, как человек видит мир, "
         "но и кто, зачем и по каким правилам оформляет это видение.",
         F(F_SANS, 22, 400), w, lh=1.5, fill=INK_S)

    hairline(img, x, 488, W - MR, 488, color=GREY, width=1.0)
    item(img, x, 520, "01", "Поверхностная эстетизация · В. Вельш",
         "Оформление и украшение жизненного пространства, гедонистическая культура красоты: "
         "эстетика работает как упаковка.", w, label_size=19, body_size=20)
    item(img, x, 690, "02", "Глубинная эстетизация · В. Вельш",
         "Эстетизация самого сознания и форм мышления: эстетическая оценка распространяется "
         "на мораль, науку, политику и экономику.", w, label_size=19, body_size=20)

    hairline(img, x, 856, W - MR, 856, color=GREY, width=1.0)
    para(img, (x, 880), "Двойственность процесса: эстетизация одухотворяет реальность — "
         "и оборачивается глянцем, симуляцией красоты, вытесняющей содержание.",
         F(F_ITAL, 24, 400), w, lh=1.4, fill=(72, 63, 54))
    footer(img, 5)
    return finish(img, os.path.join(OUT, "05-20th-century.png"))


# ---------------------------------------------------------------- 06
def s06():
    img = canvas(PAPER)
    x = ML
    kicker(img, x, 118, "05  ·  Культурологический поворот")
    headline(img, x, 164, "Эстетическое — основание", size=62)
    subline(img, x, 238, "культуры, а не её украшение", size=62)

    para(img, (x, 352), "Эстетическое — не отдельная сфера рядом с этикой и познанием, "
         "а фон, на котором культура вообще становится возможной.",
         F(F_SANS, 24, 400), 620, lh=1.5, fill=INK_S)
    para(img, (x, 458), "Любой культурный объект существует постольку, поскольку он осмыслен "
         "и оформлен. Эстетически организованная форма — важнейший механизм трансляции "
         "культурного опыта.",
         F(F_SANS, 24, 400), 620, lh=1.5, fill=INK_S)

    mx = 880
    hairline(img, mx, 352, mx, 414, color=ACCENT, width=2.0)
    draw_text(img, (mx + 30, 348), "Э. В. Соколов", F(F_SANS, 20, 700), fill=INK)
    para(img, (mx + 30, 382), "Эстетическое — одна из фундаментальных ценностных подсистем "
         "культуры наряду с этической и познавательной.",
         F(F_SANS, 19, 400), 520, lh=1.5, fill=INK_S)

    hairline(img, mx + 30, 510, mx + 30, 572, color=ACCENT, width=2.0)
    draw_text(img, (mx + 60, 506), "А. Я. Флиер", F(F_SANS, 20, 700), fill=INK)
    para(img, (mx + 60, 540), "В «Культурологии для культурологов» эстетическое — "
         "универсальное основание культуры.",
         F(F_SANS, 19, 400), 520, lh=1.5, fill=INK_S)

    hairline(img, x, 688, W - MR, 688, color=GREY, width=1.0)
    ph = duotone(cover(Image.open(A("image4.jpg")), 300 * SS, 196 * SS, focus=(0.55, 0.35)),
                 dark=(34, 28, 23), light=(240, 232, 219), contrast=1.04, gamma=1.0)
    img.paste(ph, (x * SS, 740 * SS))
    draw_text(img, (x + 344, 744), "«Не украшение, а сущность»", F(F_ROMAN, 40, 500), fill=INK)
    para(img, (x + 344, 806), "Именно это позволяет перенести категорию из философии "
         "в теорию социально-культурной деятельности и сделать её рабочим принципом.",
         F(F_SANS, 21, 400), 660, lh=1.5, fill=INK_S)
    footer(img, 6)
    return finish(img, os.path.join(OUT, "06-foundation.png"))


# ---------------------------------------------------------------- 07
def s07():
    img = canvas(DARK)
    band = 470
    ph = duotone(cover(Image.open(A("image11.jpg")), W * SS, (H - band + 60) * SS, focus=(0.5, 0.30)),
                 dark=(16, 13, 11), light=(232, 220, 202), contrast=1.08, gamma=0.9)
    img.paste(ph, (0, band * SS))
    img = scrim(img, "top", frac=0.26, color=(18, 15, 12), max_alpha=252, power=1.3)
    img = scrim(img, "bottom", frac=0.30, color=(18, 15, 12), max_alpha=248, power=1.6)

    x = ML
    kicker(img, x, 106, "06  ·  Система принципов СКД", color=(172, 156, 136))
    headline(img, x, 152, "Педагогика и культурология", size=58, color=(245, 239, 230))
    subline(img, x, 222, "в одном требовании", size=58, color=(224, 202, 174))
    para(img, (x, 322), "Принципы определяют направленность, характер, содержание и формы деятельности.",
         F(F_SANS, 22, 400), 820, lh=1.5, fill=(188, 178, 164))

    top = 806
    hairline(img, x, top - 46, W - MR, top - 46, color=(96, 86, 76), width=1.0)
    item(img, x, top, "01", "Что такое принципы",
         "Наиболее общие положения, отражающие объективно существующие устойчивые связи СКД.",
         430, dark=True, label_size=18, body_size=18, num_color=(204, 160, 128), line=1.45)
    item(img, x + 486, top, "02", "Киселёва и Красильников",
         "СКД — педагогически направленный процесс освоения культурных ценностей "
         "в интересах каждого члена общества.", 500,
         dark=True, label_size=18, body_size=18, num_color=(204, 160, 128), line=1.45)
    item(img, x + 1050, top, "03", "Общие и специфические",
         "Общие несут педагогическое требование, специфические — особенность СКД в сфере "
         "свободного времени.", 480, dark=True, label_size=18, body_size=18,
         num_color=(204, 160, 128), line=1.45)
    footer(img, 7, dark=True)
    return finish(img, os.path.join(OUT, "07-principles.png"))


# ---------------------------------------------------------------- 08
def s08():
    img = canvas(PAPER)
    x = ML
    kicker(img, x, 118, "07  ·  Специфические принципы")
    headline(img, x, 162, "Два принципа", size=72)
    subline(img, x + 512, 174, "М. А. Ариарского", size=56)
    para(img, (x, 300), "Оба принципа работают на одном поле — на организации свободного времени, "
         "но отвечают на разные вопросы: как говорить и как обустраивать среду.",
         F(F_SANS, 23, 400), 1000, lh=1.5, fill=INK_S)

    top, colw, gut = 432, 760, 130
    hairline(img, x, top, x + colw, top, color=INK, width=2.0)
    hairline(img, x + colw + gut, top, x + 2 * colw + gut, top, color=INK, width=2.0)

    draw_text(img, (x, top + 28), "01", F(F_ROMAN, 26, 500), fill=ACCENT)
    draw_text(img, (x, top + 74), "Единство воздействия", F(F_ROMAN, 42, 600), fill=INK)
    draw_text(img, (x, top + 148), "ИНФОРМАЦИОННО-ЛОГИЧЕСКОГО И ЭМОЦИОНАЛЬНО-ОБРАЗНОГО",
              F(F_SANS, 14, 600), fill=INK_M, tracking=1.5)
    para(img, (x, top + 182), "Апеллировать не только к рациональному освоению информации, "
         "но и к эмоционально-образному переживанию: знание должно быть ещё и пережито.",
         F(F_SANS, 22, 400), colw - 60, lh=1.55, fill=INK_S)

    x2 = x + colw + gut
    draw_text(img, (x2, top + 28), "02", F(F_ROMAN, 26, 500), fill=ACCENT)
    draw_text(img, (x2, top + 74), "Эстетизация", F(F_ROMAN, 42, 600), fill=INK)
    draw_text(img, (x2, top + 148), "ОБЩЕСТВЕННОЙ ЖИЗНИ", F(F_SANS, 14, 600), fill=INK_M, tracking=1.5)
    para(img, (x2, top + 182), "Эстетическому оформлению подлежит не только искусство и досуг, "
         "но вся среда и весь уклад жизнедеятельности человека.",
         F(F_SANS, 22, 400), colw - 60, lh=1.55, fill=INK_S)

    hairline(img, x, 812, W - MR, 812, color=GREY, width=1.0)
    draw_text(img, (x, 840), "ГЕНЕЗИС", F(F_SANS, 14, 600), fill=INK_M, tracking=2.4)
    para(img, (x + 140, 836), "Формирование принципа исторически связано с эволюцией "
         "культурно-просветительной работы — Н. Н. Ярошенко.",
         F(F_SANS, 21, 400), 1000, lh=1.45, fill=INK_S)
    footer(img, 8)
    return finish(img, os.path.join(OUT, "08-ariarsky.png"))


# ---------------------------------------------------------------- 09
def s09():
    img = canvas(DARK)
    band = 520
    ph = duotone(cover(Image.open(A("image9.jpg")), W * SS, band * SS, focus=(0.5, 0.30)),
                 dark=(22, 17, 14), light=(240, 228, 208), contrast=1.08, gamma=0.92)
    img.paste(ph, (0, 0))
    # fade the photo edge into the ink panel
    fade = Image.new("L", (1, band * SS), 0)
    px = fade.load()
    for yy in range(band * SS):
        t = max(0.0, (yy - band * SS * 0.45) / (band * SS * 0.55))
        px[0, yy] = int(255 * (t ** 1.5))
    fade = fade.resize((W * SS, band * SS))
    ink = Image.new("RGB", (W * SS, band * SS), DARK)
    img.paste(Image.composite(ink, ph, fade), (0, 0))

    x = ML
    kicker(img, x, 556, "08  ·  Содержание принципа", color=(172, 156, 136))
    headline(img, x, 596, "По законам красоты", size=68, color=(247, 242, 233))
    draw_text(img, (x, 700), "Вся деятельность и её предметно-пространственная среда организованы "
              "по законам красоты.", F(F_SANS, 23, 400), fill=(196, 186, 172))

    top = 790
    hairline(img, x, top - 38, W - MR, top - 38, color=(92, 83, 72), width=1.0)
    cw = 640
    item(img, x, top, "01", "Средовой уровень",
         "Архитектура, интерьер, оформление праздничных площадок, сценография. "
         "Среда — «немой педагог»: она формирует вкус и настрой раньше слов.",
         cw, dark=True, body_size=20, num_color=(206, 164, 132), label_size=20)
    item(img, x + 760, top, "02", "Содержательный уровень",
         "Эстетическое наполнение всех форм работы: праздники и обряды, народные гуляния, "
         "клубные встречи; красиво организованное общение, игра, праздник.",
         W - MR - (x + 760), dark=True, body_size=20, num_color=(206, 164, 132), label_size=20)
    footer(img, 9, dark=True)
    return finish(img, os.path.join(OUT, "09-by-laws-of-beauty.png"))


# ---------------------------------------------------------------- 10
def s10():
    img = canvas(PAPER)
    x = ML
    kicker(img, x, 118, "09  ·  Уровни принципа")
    headline(img, x, 164, "Личностный уровень:", size=60)
    subline(img, x, 236, "вкус, отношение, мышление", size=58)

    ph = duotone(cover(Image.open(A("image10.jpg")), 470 * SS, 300 * SS, focus=(0.45, 0.25)),
                 dark=(30, 25, 20), light=(240, 232, 219), contrast=1.0, gamma=1.0)
    img.paste(ph, ((W - MR - 470) * SS, 164 * SS))

    para(img, (x, 352), "Формирование эстетического вкуса и эстетического отношения личности "
         "к действительности, развитие её эмоционально-образного мышления.",
         F(F_SANS, 25, 400), 760, lh=1.5, fill=INK_S)

    accent_rule(img, x, 470, w=70)
    draw_text(img, (x, 496), "«Принцип позволяет развить у всех участников процесса",
              F(F_ITAL, 27, 400), fill=(58, 51, 44))
    draw_text(img, (x, 532), "высокий художественно-эстетический вкус, узнать",
              F(F_ITAL, 27, 400), fill=(58, 51, 44))
    draw_text(img, (x, 568), "на практике подлинную красоту идеалов».",
              F(F_ITAL, 27, 400), fill=(58, 51, 44))
    draw_text(img, (x, 612), "— по М. А. Ариарскому", F(F_SANS, 17, 500), fill=INK_M)

    draw_text(img, (x, 680), "Эстетическая картина человеческих отношений",
              F(F_SANS, 20, 700), fill=INK, tracking=0.8)
    para(img, (x, 714), "Отношения между людьми тоже оформляются: тон, ритм и стиль общения "
         "показывают, принимает ли человек другого всерьёз.",
         F(F_SANS, 20, 400), 800, lh=1.5, fill=INK_S)

    hairline(img, x, 812, W - MR, 812, color=GREY, width=1.0)
    draw_text(img, (x, 836), "Гуманистический характер", F(F_SANS, 20, 700), fill=INK, tracking=0.8)
    para(img, (x, 868), "Красота здесь не самоцель, а средство воспитания гармоничной, "
         "творческой личности: эстетическое работает как педагогика.",
         F(F_SANS, 21, 400), 900, lh=1.45, fill=INK_S)
    footer(img, 10)
    return finish(img, os.path.join(OUT, "10-personal.png"))


# ---------------------------------------------------------------- 11
def s11():
    img = canvas(DARK)
    ph = duotone(cover(Image.open(A("image8.jpg")), W * SS, H * SS, focus=(0.5, 0.42)),
                 dark=(18, 14, 11), light=(236, 224, 205), contrast=1.08, gamma=0.9)
    img.paste(ph, (0, 0))
    img = scrim(img, "left", frac=0.90, color=(17, 14, 11), max_alpha=252, power=1.0)
    img = scrim(img, "bottom", frac=0.46, color=(17, 14, 11), max_alpha=236, power=1.5)

    x = ML
    kicker(img, x, 122, "10  ·  Вывод", color=(198, 180, 156))
    draw_text(img, (x - 6, 162), "Видеть", F(F_ROMAN, 104, 600), fill=(247, 242, 233))
    draw_text(img, (x + 396, 176), "и творить", F(F_ITAL, 104, 400), fill=(224, 200, 170))
    draw_text(img, (x - 6, 286), "красоту", F(F_ROMAN, 104, 600), fill=(247, 242, 233))
    para(img, (x, 428), "Эстетизация начинается как философская категория — и заканчивается "
         "рабочим принципом социально-культурной деятельности.",
         F(F_SANS, 24, 400), 760, lh=1.5, fill=(190, 179, 164))

    hairline(img, x, 700, W - MR, 700, color=(120, 108, 94), width=1.0)
    draw_text(img, (x, 736), "Принцип эстетизации возвращает красоте", F(F_ITAL, 54, 400),
              fill=(238, 228, 212))
    draw_text(img, (x, 806), "её рабочее значение.", F(F_ITAL, 54, 400), fill=(238, 228, 212))
    para(img, (x, 890), "Категория, пришедшая из философии XVIII века, становится практическим "
         "требованием к среде, содержанию и личности.",
         F(F_SANS, 21, 400), 820, lh=1.5, fill=(188, 178, 164))
    footer(img, 11, dark=True)
    return finish(img, os.path.join(OUT, "11-conclusion.png"))


# ---------------------------------------------------------------- 12
def s12():
    img = canvas(PAPER)
    x = ML
    kicker(img, x, 106, "Источники")
    headline(img, x, 148, "Список литературы", size=58)
    hairline(img, x, 250, W - MR, 250, color=INK, width=2.0)

    refs = [
        ("01", "Ариарский М. А.", "Педагогическая культурология: в 2 т. СПб.: Концерт, 2012. — 448 с."),
        ("02", "Киселёва Т. Г., Красильников Ю. Д.", "Социально-культурная деятельность. М.: МГУКИ, 2004. — 535 с."),
        ("03", "Ярошенко Н. Н.", "История и методология теории социально-культурной деятельности. 2-е изд. М.: МГУКИ, 2013. — 454 с."),
        ("04", "Козлов Ф. М.", "Гуманистический потенциал культуры и условия его реализации. СПб.: СПбГУКИ, 2006. — 348 с."),
        ("05", "Парыгин Б. Д.", "Социальная психология. СПб.: СПбГУП, 2005. — 616 с."),
        ("06", "Соколов А. В.", "Феномен социально-культурной деятельности. СПб.: СПбГУП, 2003. — 204 с."),
        ("07", "Соколов Э. В.", "Понятие, сущность и основные функции культуры. Л.: ЛГИК, 1989. — 83 с."),
        ("08", "Стрельцов Ю. А.", "Культурология досуга. М.: МГУКИ, 2003. — 296 с."),
        ("09", "Флиер А. Я.", "Культурология для культурологов. М.: Академический проект, 2002. — 492 с."),
    ]
    d = ImageDraw.Draw(img)
    bw = 760
    y = 292
    for idx, (num, head, tail) in enumerate(refs):
        bx = x if idx < 5 else x + 860
        if idx == 5:
            y = 292
        draw_text(img, (bx, y), num, F(F_ROMAN, 19, 500), fill=ACCENT)
        draw_text(img, (bx + 46, y - 4), head, F(F_SANS, 18, 700), fill=INK)
        lines = para_lines(d, tail, F(F_SANS, 17, 400), bw - 46)
        for i, ln in enumerate(lines):
            draw_text(img, (bx + 46, y + 24 + i * 24), ln, F(F_SANS, 17, 400), fill=INK_S)
        y = y + 24 + len(lines) * 24 + 30

    hairline(img, x, 862, W - MR, 862, color=GREY, width=1.0)
    draw_text(img, (x, 886), "Иллюстрации: Wikimedia Commons, Unsplash",
              F(F_SANS, 16, 400), fill=INK_M)
    draw_text(img, (x, 912), "Оформление: Golos Text, Playfair Display",
              F(F_SANS, 16, 400), fill=INK_M)
    emblem(img, W - MR - 130, 884, h=96)
    footer(img, 12)
    return finish(img, os.path.join(OUT, "12-references.png"))


def main():
    for fn in (s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12):
        p = fn()
        print("ok")


if __name__ == "__main__":
    main()
