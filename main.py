#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

A wordless, flat-cartoon scene drawn entirely with Pillow shapes:
a proud guard dog stands on its hind legs and boosts a tiny raccoon
up to a cookie jar on the kitchen counter instead of stopping it.

Deterministic: no randomness. Writes /output/entry.png (1024x1024).
Drawn at 2x and downscaled for smooth edges.
"""

import math
import os

from PIL import Image, ImageDraw

S = 2  # supersampling factor
W = H = 1024

INK = (59, 35, 20)          # warm dark-brown outline
WALL = (255, 231, 194)
TILE = (255, 241, 214)
TEAL = (43, 138, 140)
TEAL_DARK = (31, 105, 110)
TEAL_LIGHT = (94, 178, 176)
WOOD = (176, 106, 55)
WOOD_DARK = (140, 78, 38)
DOG = (242, 165, 65)
DOG_DARK = (196, 116, 42)
CREAM = (255, 240, 210)
EAR = (122, 72, 38)
PINK = (244, 114, 140)
PINK_DARK = (214, 74, 105)
NAVY = (38, 58, 110)
GOLD = (250, 197, 66)
RED = (214, 58, 58)
GRAY = (128, 134, 145)
GRAY_DARK = (82, 87, 99)
GRAY_LIGHT = (214, 218, 226)
COOKIE = (199, 132, 66)
COOKIE_DARK = (150, 92, 42)
GLASS = (196, 231, 238)
WHITE = (255, 255, 255)


def p(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [p(x0), p(y0), p(x1), p(y1)]


def ellipse(d, xy, fill, outline=INK, width=7):
    d.ellipse(box(*xy), fill=fill, outline=outline, width=p(width) if outline else 1)


def circle(d, cx, cy, r, fill, outline=INK, width=6):
    ellipse(d, (cx - r, cy - r, cx + r, cy + r), fill, outline, width)


def rrect(d, xy, radius, fill, outline=INK, width=7):
    d.rounded_rectangle(box(*xy), radius=p(radius), fill=fill,
                        outline=outline, width=p(width) if outline else 1)


def poly(d, pts, fill, outline=INK, width=7):
    scaled = [(p(x), p(y)) for x, y in pts]
    d.polygon(scaled, fill=fill)
    if outline:
        d.line(scaled + [scaled[0]], fill=outline, width=p(width), joint="curve")
        for x, y in scaled:
            r = width / 2
            d.ellipse(box(x / S - r, y / S - r, x / S + r, y / S + r), fill=outline)


def thick_line(d, pts, fill, width, outline=None, outline_width=None):
    """A thick polyline with round caps; optional wider ink underlay."""
    scaled = [(p(x), p(y)) for x, y in pts]
    if outline is not None:
        ow = outline_width if outline_width is not None else width + 13
        d.line(scaled, fill=outline, width=p(ow), joint="curve")
        for x, y in (scaled[0], scaled[-1]):
            r = ow / 2
            d.ellipse(box(x / S - r, y / S - r, x / S + r, y / S + r), fill=outline)
    d.line(scaled, fill=fill, width=p(width), joint="curve")
    for x, y in (scaled[0], scaled[-1]):
        r = width / 2
        d.ellipse(box(x / S - r, y / S - r, x / S + r, y / S + r), fill=fill)


def arc(d, xy, start, end, fill, width=8):
    d.arc(box(*xy), start=start, end=end, fill=fill, width=p(width))


def rotated_ellipse(img, cx, cy, rx, ry, angle, fill, outline=INK, width=7):
    """Ellipse rotated by `angle` degrees, composited onto img."""
    pad = int(max(rx, ry) + width + 4)
    layer = Image.new("RGBA", (p(pad * 2), p(pad * 2)), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse(box(pad - rx, pad - ry, pad + rx, pad + ry),
               fill=fill + (255,), outline=outline + (255,), width=p(width))
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=False)
    img.paste(layer, (p(cx - pad), p(cy - pad)), layer)


def heart(d, cx, cy, size, fill):
    pts = []
    for i in range(41):
        t = 2 * math.pi * i / 40
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * size / 16, cy - y * size / 16))
    poly(d, pts, fill, outline=INK, width=5)


def star(d, cx, cy, r, fill=GOLD):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    poly(d, pts, fill, outline=INK, width=4)


def cookie(d, cx, cy, r, chips=((-.35, -.2), (.3, -.35), (.05, .3), (.45, .25), (-.45, .35))):
    circle(d, cx, cy, r, COOKIE, outline=COOKIE_DARK, width=5)
    for dx, dy in chips:
        circle(d, cx + dx * r, cy + dy * r, max(3, r * 0.14), INK, outline=None)


def draw_background(d):
    d.rectangle(box(0, 0, W, H), fill=WALL)
    # wall tiles
    for x in range(0, W + 1, 128):
        d.line([(p(x), 0), (p(x), p(700))], fill=TILE, width=p(5))
    for y in range(64, 701, 106):
        d.line([(0, p(y)), (p(W), p(y))], fill=TILE, width=p(5))

    # upper cabinets (left + right, gap in the middle for the dog's head)
    for x0, x1 in ((28, 300), (724, 996)):
        rrect(d, (x0, 34, x1, 238), 18, TEAL, width=8)
        rrect(d, (x0 + 26, 60, x1 - 26, 212), 12, TEAL_LIGHT, width=5)
        d.line([(p((x0 + x1) / 2), p(60)), (p((x0 + x1) / 2), p(212))],
               fill=INK, width=p(5))
        circle(d, (x0 + x1) / 2 - 22, 196, 9, GOLD, width=4)
        circle(d, (x0 + x1) / 2 + 22, 196, 9, GOLD, width=4)
    # little shelf jars on the right cabinet top edge area / wall
    # hanging utensils left
    thick_line(d, [(86, 286), (86, 356)], GRAY_DARK, 10)
    ellipse(d, (58, 350, 114, 420), GRAY, width=6)
    thick_line(d, [(170, 286), (170, 348)], GRAY_DARK, 10)
    rrect(d, (138, 344, 202, 404), 14, GRAY, width=6)
    for dx in (-18, 0, 18):
        thick_line(d, [(170 + dx, 356), (170 + dx, 392)], GRAY_DARK, 6)

    # counter: wooden top, teal cabinet front
    d.rectangle(box(0, 688, W, 742), fill=WOOD)
    d.line([(0, p(688)), (p(W), p(688))], fill=INK, width=p(8))
    d.line([(0, p(742)), (p(W), p(742))], fill=INK, width=p(8))
    for x in range(60, W, 170):
        d.line([(p(x), p(706)), (p(x + 90), p(706))], fill=WOOD_DARK, width=p(5))
    d.rectangle(box(0, 742, W, H), fill=TEAL_DARK)
    # cabinet doors on the right (dog covers the left)
    for x0 in (600, 800):
        rrect(d, (x0, 776, x0 + 176, 982), 14, TEAL, width=6)
        circle(d, x0 + 88, 800, 9, GOLD, width=4)
    # drawer line right
    d.line([(p(584), p(762)), (p(W), p(762))], fill=INK, width=p(5))


def draw_jar(d):
    """Open cookie jar on the counter, right side; lid tipped beside it."""
    # cookies inside, drawn first so glass overlays the lower ones
    cookie(d, 872, 596, 42)
    cookie(d, 932, 610, 40)
    cookie(d, 902, 648, 44)
    cookie(d, 856, 656, 36)
    cookie(d, 946, 660, 34)
    # glass body (semi-transparent look via pale fill redrawn with alpha below)
    # rim
    rrect(d, (830, 512, 978, 550), 14, GLASS, width=8)
    # body outline only, so cookies stay visible
    d.rounded_rectangle(box(836, 540, 972, 692), radius=p(26),
                        outline=INK, width=p(8))
    # glass shine
    thick_line(d, [(862, 576), (862, 648)], WHITE, 13)
    # lid, tipped on the counter to the left of the jar
    ellipse(d, (736, 640, 836, 700), RED, width=7)
    ellipse(d, (758, 622, 814, 662), RED, width=6)
    circle(d, 786, 634, 12, GOLD, width=5)
    # spilled cookies + crumbs on the counter
    cookie(d, 700, 676, 26)
    cookie(d, 640, 684, 20)
    for cx, cy, r in ((668, 660, 6), (724, 700, 5), (606, 700, 6),
                      (812, 712, 5), (758, 722, 6), (906, 716, 5)):
        circle(d, cx, cy, r, COOKIE_DARK, outline=None)


def draw_raccoon(img, d):
    """Tiny raccoon, boosted in the air, one paw deep in the jar."""
    # striped tail curling up behind (right of body, above counter)
    thick_line(d, [(660, 580), (702, 608), (746, 624), (786, 620),
                   (814, 600), (830, 566), (832, 528), (824, 494)],
               GRAY, 44, outline=INK)
    for cx, cy, dx in ((746, 622, 4), (800, 608, 12), (830, 548, 22)):
        thick_line(d, [(cx - dx, cy - 20), (cx + dx, cy + 20)], GRAY_DARK, 18)
    circle(d, 822, 488, 23, GRAY_DARK, width=6)
    # dangling legs (dog's paws hold these)
    thick_line(d, [(576, 580), (554, 628)], GRAY, 40, outline=INK)
    thick_line(d, [(640, 590), (644, 634)], GRAY, 40, outline=INK)
    ellipse(d, (518, 614, 590, 656), GRAY_DARK, width=6)   # foot
    ellipse(d, (608, 620, 680, 662), GRAY_DARK, width=6)   # foot
    # body, leaning toward the jar
    rotated_ellipse(img, 628, 520, 108, 92, -18, GRAY, width=8)
    rotated_ellipse(img, 648, 548, 66, 56, -18, GRAY_LIGHT, width=5)
    # far arm reaching into the jar mouth
    thick_line(d, [(706, 500), (800, 492), (888, 528)], GRAY, 38, outline=INK)
    circle(d, 896, 534, 27, GRAY_DARK, width=6)            # paw in jar
    cookie(d, 896, 506, 30)                                # cookie being grabbed
    # near arm clutching a cookie to its chest
    thick_line(d, [(668, 556), (726, 596)], GRAY, 36, outline=INK)
    cookie(d, 742, 606, 34)
    circle(d, 722, 596, 24, GRAY_DARK, width=6)

    # head
    # ears
    poly(d, [(596, 392), (578, 322), (650, 356)], GRAY, width=7)
    poly(d, [(606, 378), (598, 342), (632, 362)], PINK, width=4)
    poly(d, [(724, 366), (766, 304), (782, 382)], GRAY, width=7)
    poly(d, [(736, 362), (758, 330), (766, 368)], PINK, width=4)
    circle(d, 688, 432, 96, GRAY, width=8)
    # bulging stuffed cheeks
    circle(d, 628, 496, 28, GRAY_LIGHT, width=5)
    circle(d, 748, 496, 28, GRAY_LIGHT, width=5)
    # muzzle
    ellipse(d, (636, 462, 742, 540), GRAY_LIGHT, width=6)
    # bandit mask
    rotated_ellipse(img, 688, 424, 88, 40, 0, GRAY_DARK, width=5)
    # gleeful eyes looking at the jar (to the right)
    for cx in (648, 724):
        circle(d, cx, 424, 21, WHITE, width=5)
        circle(d, cx + 8, 428, 10, INK, outline=None)
        circle(d, cx + 12, 422, 4, WHITE, outline=None)
    # raised brows above mask
    arc(d, (622, 356, 676, 396), 200, 330, INK, width=8)
    arc(d, (700, 356, 754, 396), 210, 340, INK, width=8)
    # nose + stuffed grin with a cookie corner poking out
    ellipse(d, (670, 468, 708, 496), INK, outline=None)
    arc(d, (640, 478, 738, 548), 15, 165, INK, width=8)
    cookie(d, 726, 522, 22)
    # crumbs on chin
    for cx, cy in ((664, 540), (696, 550), (640, 522)):
        circle(d, cx, cy, 5, COOKIE_DARK, outline=None)


def draw_dog(img, d):
    """Big goofy guard dog on hind legs, boosting the raccoon."""
    # wagging tail + motion arcs (left side)
    for r, a0, a1 in ((120, 130, 205), (168, 138, 198)):
        arc(d, (150 - r, 760 - r, 150 + r, 760 + r), a0, a1, DOG_DARK, width=10)
    thick_line(d, [(268, 820), (176, 768), (128, 682)], DOG, 56, outline=INK)
    circle(d, 124, 672, 34, CREAM, width=7)

    # hind legs + big feet
    thick_line(d, [(330, 856), (312, 948)], DOG, 78, outline=INK)
    thick_line(d, [(478, 856), (500, 948)], DOG, 78, outline=INK)
    ellipse(d, (222, 934, 398, 1002), DOG, width=8)
    ellipse(d, (424, 934, 600, 1002), DOG, width=8)
    for fx in (300, 512):
        for dx in (-34, 0, 34):
            arc(d, (fx + dx - 17, 952, fx + dx + 17, 990), 180, 360, INK, width=6)

    # body
    ellipse(d, (226, 470, 584, 952), DOG, width=9)
    ellipse(d, (308, 596, 510, 918), CREAM, width=6)

    # arms reaching up, paws cupped under the raccoon's feet
    thick_line(d, [(478, 626), (642, 642)], DOG, 62, outline=INK)
    thick_line(d, [(462, 548), (548, 632)], DOG, 62, outline=INK)
    # paws form a platform right under the raccoon's feet
    ellipse(d, (496, 606, 606, 666), DOG, width=8)
    ellipse(d, (590, 612, 700, 672), DOG, width=8)
    for px in (551, 645):
        for dx in (-26, 0, 26):
            arc(d, (px + dx - 13, 618, px + dx + 13, 650), 180, 360, INK, width=5)

    # collar + tag
    arc(d, (300, 452, 540, 580), 20, 160, RED, width=30)
    circle(d, 420, 578, 24, GOLD, width=6)
    star(d, 420, 578, 13, fill=(255, 224, 130))

    # floppy ears (behind head sides)
    rotated_ellipse(img, 216, 372, 52, 138, 14, EAR, width=8)
    rotated_ellipse(img, 560, 360, 52, 132, -16, EAR, width=8)

    # head
    ellipse(d, (218, 168, 566, 540), DOG, width=9)
    # muzzle
    ellipse(d, (292, 372, 512, 540), CREAM, width=7)
    # huge open grin
    d.pieslice(box(318, 398, 494, 552), start=0, end=180,
               fill=(122, 44, 44), outline=INK, width=p(8))
    rrect(d, (352, 452, 460, 486), 10, WHITE, width=5)  # teeth
    d.line([(p(406), p(454)), (p(406), p(484))], fill=INK, width=p(4))
    # tongue lolling out of the grin
    rotated_ellipse(img, 442, 522, 38, 58, -14, PINK, width=7)
    thick_line(d, [(442, 488), (446, 552)], PINK_DARK, 7)
    arc(d, (318, 398, 494, 552), 0, 180, INK, width=8)
    # nose
    ellipse(d, (356, 372, 448, 432), INK, outline=None)
    ellipse(d, (376, 382, 410, 402), (110, 90, 80), outline=None)
    # happy eyes looking up-right at the raccoon
    for cx in (322, 470):
        circle(d, cx, 308, 34, WHITE, width=7)
        circle(d, cx + 13, 296, 16, INK, outline=None)
        circle(d, cx + 19, 289, 6, WHITE, outline=None)
    # raised proud brows
    arc(d, (278, 232, 366, 292), 195, 340, INK, width=11)
    arc(d, (428, 232, 516, 292), 200, 345, INK, width=11)
    # rosy cheeks
    circle(d, 272, 420, 26, (250, 160, 130), outline=None)
    circle(d, 528, 412, 24, (250, 160, 130), outline=None)

    # too-small guard cap, tilted, with a star badge (no lettering)
    rotated_ellipse(img, 368, 176, 118, 58, 10, NAVY, width=8)
    rotated_ellipse(img, 452, 196, 96, 26, 10, NAVY, width=7)  # brim
    circle(d, 350, 158, 27, GOLD, width=6)
    star(d, 350, 158, 16, fill=(255, 224, 130))


def main():
    img = Image.new("RGB", (p(W), p(H)), WALL)
    d = ImageDraw.Draw(img, "RGBA")

    draw_background(d)
    draw_jar(d)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw_raccoon(layer, ImageDraw.Draw(layer, "RGBA"))
    img.paste(layer, (0, p(-44)), layer)
    d = ImageDraw.Draw(img, "RGBA")  # refresh after pastes
    draw_dog(img, d)
    d = ImageDraw.Draw(img, "RGBA")

    # pride sparkles + hearts floating over the dog
    heart(d, 150, 300, 34, PINK)
    heart(d, 648, 206, 26, PINK)
    star(d, 828, 300, 20)
    star(d, 116, 470, 18)
    star(d, 560, 140, 16)
    # falling cookie crumbs between jar and raccoon
    for cx, cy, r in ((842, 580, 7), (812, 626, 6), (866, 640, 5)):
        circle(d, cx, cy, r, COOKIE_DARK, outline=None)

    out = img.resize((W, H), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    out.save("/output/entry.png", format="PNG", optimize=True)


if __name__ == "__main__":
    main()
