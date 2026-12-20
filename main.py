#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

A wordless, flat-cartoon scene: a proud guard dog stands on its hind
legs and boosts a tiny raccoon up to a cookie jar on the kitchen
counter instead of stopping it.

STDLIB ONLY (math, os, struct, zlib) -- the grading sandbox has no
imaging library, so this file carries its own tiny rasterizer (scanline-span
fills for ellipses / rounded rects / polygons, thick polylines built
from quads + joint discs) and its own PNG encoder. Drawn at 2x and
box-downscaled for smooth edges. Deterministic: no randomness.
Writes /output/entry.png (1024x1024).
"""

import math
import os
import struct
import zlib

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
MOUTH = (122, 44, 44)


# ---------------------------------------------------------------- rasterizer
class Canvas:
    """RGB pixel buffer at S x W,H with scanline-span shape fills.

    All public coordinates are in final-image (1024) space; they are
    scaled by S internally. `ox`/`oy` shift every shape (used to lift
    the raccoon layer, matching the original composition).
    """

    def __init__(self, w, h, bg):
        self.w = w * S
        self.h = h * S
        self.px = bytearray(bytes(bg) * (self.w * self.h))
        self.ox = 0.0
        self.oy = 0.0

    # -- low level ------------------------------------------------------
    def span(self, y, x0, x1, color):
        """Fill device row y, device columns x0..x1 inclusive."""
        if y < 0 or y >= self.h:
            return
        if x0 < 0:
            x0 = 0
        if x1 >= self.w:
            x1 = self.w - 1
        if x1 < x0:
            return
        i = (y * self.w + x0) * 3
        n = x1 - x0 + 1
        self.px[i:i + n * 3] = bytes(color) * n

    def _rows(self, y0, y1):
        return range(max(0, int(math.floor(y0))),
                     min(self.h, int(math.ceil(y1)) + 1))

    # -- shapes (1024-space coords) -------------------------------------
    def rect(self, x0, y0, x1, y1, fill):
        X0 = int(round((x0 + self.ox) * S))
        X1 = int(round((x1 + self.ox) * S)) - 1
        for y in self._rows((y0 + self.oy) * S, (y1 + self.oy) * S - 1):
            self.span(y, X0, X1, fill)

    def _ellipse_span(self, cx, cy, rx, ry, y):
        """Device x-span of ellipse on device row y, or None."""
        dy = (y + 0.5 - cy) / ry
        if dy <= -1.0 or dy >= 1.0:
            return None
        dx = rx * math.sqrt(1.0 - dy * dy)
        return int(math.ceil(cx - dx - 0.5)), int(math.floor(cx + dx - 0.5))

    def ellipse(self, x0, y0, x1, y1, fill, outline=INK, width=7):
        cx = (x0 + x1) / 2.0 + self.ox
        cy = (y0 + y1) / 2.0 + self.oy
        rx = (x1 - x0) / 2.0
        ry = (y1 - y0) / 2.0
        if outline is not None and fill is not None:
            self._ellipse_fill(cx, cy, rx, ry, outline)
            self._ellipse_fill(cx, cy, max(rx - width, 0.1),
                               max(ry - width, 0.1), fill)
        elif fill is not None:
            self._ellipse_fill(cx, cy, rx, ry, fill)
        elif outline is not None:  # ring only, interior untouched
            self._ellipse_ring(cx, cy, rx, ry, width, outline)

    def _ellipse_fill(self, cx, cy, rx, ry, color):
        CX, CY, RX, RY = cx * S, cy * S, rx * S, ry * S
        for y in self._rows(CY - RY, CY + RY):
            sp = self._ellipse_span(CX, CY, RX, RY, y)
            if sp:
                self.span(y, sp[0], sp[1], color)

    def _ellipse_ring(self, cx, cy, rx, ry, width, color):
        CX, CY, RX, RY = cx * S, cy * S, rx * S, ry * S
        irx, iry = max(rx - width, 0.1) * S, max(ry - width, 0.1) * S
        for y in self._rows(CY - RY, CY + RY):
            outer = self._ellipse_span(CX, CY, RX, RY, y)
            if not outer:
                continue
            inner = self._ellipse_span(CX, CY, irx, iry, y)
            if inner is None:
                self.span(y, outer[0], outer[1], color)
            else:
                self.span(y, outer[0], inner[0] - 1, color)
                self.span(y, inner[1] + 1, outer[1], color)

    def circle(self, cx, cy, r, fill, outline=INK, width=6):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, fill, outline, width)

    def _rrect_span(self, X0, Y0, X1, Y1, R, y):
        """Device x-span of rounded rect on device row y, or None."""
        yc = y + 0.5
        if yc < Y0 or yc > Y1:
            return None
        inset = 0.0
        if yc < Y0 + R:
            dy = yc - (Y0 + R)
            inset = R - math.sqrt(max(R * R - dy * dy, 0.0))
        elif yc > Y1 - R:
            dy = yc - (Y1 - R)
            inset = R - math.sqrt(max(R * R - dy * dy, 0.0))
        return (int(math.ceil(X0 + inset - 0.5)),
                int(math.floor(X1 - inset - 0.5)))

    def rrect(self, x0, y0, x1, y1, radius, fill, outline=INK, width=7):
        if outline is not None and fill is not None:
            self._rrect_fill(x0, y0, x1, y1, radius, outline)
            self._rrect_fill(x0 + width, y0 + width, x1 - width, y1 - width,
                             max(radius - width, 0), fill)
        elif fill is not None:
            self._rrect_fill(x0, y0, x1, y1, radius, fill)
        elif outline is not None:  # ring only
            X0, Y0 = (x0 + self.ox) * S, (y0 + self.oy) * S
            X1, Y1 = (x1 + self.ox) * S, (y1 + self.oy) * S
            R = radius * S
            ix0, iy0 = X0 + width * S, Y0 + width * S
            ix1, iy1 = X1 - width * S, Y1 - width * S
            iR = max(radius - width, 0) * S
            for y in self._rows(Y0, Y1):
                outer = self._rrect_span(X0, Y0, X1, Y1, R, y)
                if not outer:
                    continue
                inner = self._rrect_span(ix0, iy0, ix1, iy1, iR, y)
                if inner is None:
                    self.span(y, outer[0], outer[1], outline)
                else:
                    self.span(y, outer[0], inner[0] - 1, outline)
                    self.span(y, inner[1] + 1, outer[1], outline)

    def _rrect_fill(self, x0, y0, x1, y1, radius, color):
        X0, Y0 = (x0 + self.ox) * S, (y0 + self.oy) * S
        X1, Y1 = (x1 + self.ox) * S, (y1 + self.oy) * S
        R = min(radius * S, (X1 - X0) / 2, (Y1 - Y0) / 2)
        for y in self._rows(Y0, Y1):
            sp = self._rrect_span(X0, Y0, X1, Y1, R, y)
            if sp:
                self.span(y, sp[0], sp[1], color)

    def polygon(self, pts, fill, outline=INK, width=7):
        dev = [((x + self.ox) * S, (y + self.oy) * S) for x, y in pts]
        if fill is not None:
            self._polygon_fill(dev, fill)
        if outline is not None:
            self._polyline(dev + [dev[0]], outline, width * S)

    def _polygon_fill(self, dev, color):
        ys = [p[1] for p in dev]
        n = len(dev)
        for y in self._rows(min(ys), max(ys)):
            yc = y + 0.5
            nodes = []
            for i in range(n):
                x0, y0 = dev[i]
                x1, y1 = dev[(i + 1) % n]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    nodes.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(y, int(math.ceil(nodes[i] - 0.5)),
                          int(math.floor(nodes[i + 1] - 0.5)), color)

    def _polyline(self, dev, color, width_dev):
        """Thick polyline in device coords: quad per segment + joint discs."""
        r = width_dev / 2.0
        for i in range(len(dev) - 1):
            (x0, y0), (x1, y1) = dev[i], dev[i + 1]
            dx, dy = x1 - x0, y1 - y0
            length = math.hypot(dx, dy)
            if length == 0:
                continue
            nx, ny = -dy / length * r, dx / length * r
            self._polygon_fill([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                                (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], color)
        for x, y in dev:  # round joints / caps
            for row in self._rows(y - r, y + r):
                sp = self._ellipse_span(x, y, r, r, row)
                if sp:
                    self.span(row, sp[0], sp[1], color)

    def thick_line(self, pts, fill, width, outline=None, outline_width=None):
        dev = [((x + self.ox) * S, (y + self.oy) * S) for x, y in pts]
        if outline is not None:
            ow = outline_width if outline_width is not None else width + 13
            self._polyline(dev, outline, ow * S)
        self._polyline(dev, fill, width * S)

    def line(self, x0, y0, x1, y1, fill, width=5):
        self.thick_line([(x0, y0), (x1, y1)], fill, width)

    def arc(self, x0, y0, x1, y1, start, end, fill, width=8):
        """Angles in degrees, 0 = east, increasing clockwise (y down)."""
        cx = (x0 + x1) / 2.0 + self.ox
        cy = (y0 + y1) / 2.0 + self.oy
        rx = (x1 - x0) / 2.0
        ry = (y1 - y0) / 2.0
        steps = max(8, int(abs(end - start) / 3))
        pts = []
        for i in range(steps + 1):
            a = math.radians(start + (end - start) * i / steps)
            pts.append(((cx + rx * math.cos(a)) * S,
                        (cy + ry * math.sin(a)) * S))
        self._polyline(pts, fill, width * S)

    def pieslice(self, x0, y0, x1, y1, start, end, fill, outline=INK, width=8):
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = (x1 - x0) / 2.0
        ry = (y1 - y0) / 2.0
        steps = max(8, int(abs(end - start) / 3))
        pts = [(cx, cy)]
        for i in range(steps + 1):
            a = math.radians(start + (end - start) * i / steps)
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        self.polygon(pts, fill, outline=None)
        if outline is not None:
            self.arc(x0, y0, x1, y1, start, end, outline, width)
            self.line(pts[1][0], pts[1][1], pts[-1][0], pts[-1][1],
                      outline, width)

    def rotated_ellipse(self, cx, cy, rx, ry, angle, fill,
                        outline=INK, width=7):
        """Ellipse rotated `angle` degrees counter-clockwise as viewed."""
        a = math.radians(angle)
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for i in range(72):
            t = 2 * math.pi * i / 72
            x, y = rx * math.cos(t), ry * math.sin(t)
            pts.append((cx + x * ca + y * sa, cy - x * sa + y * ca))
        self.polygon(pts, fill, outline=outline, width=width)


# ------------------------------------------------------------------- helpers
def heart(c, cx, cy, size, fill):
    pts = []
    for i in range(41):
        t = 2 * math.pi * i / 40
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * size / 16, cy - y * size / 16))
    c.polygon(pts, fill, outline=INK, width=5)


def star(c, cx, cy, r, fill=GOLD):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    c.polygon(pts, fill, outline=INK, width=4)


def cookie(c, cx, cy, r,
           chips=((-.35, -.2), (.3, -.35), (.05, .3), (.45, .25), (-.45, .35))):
    c.circle(cx, cy, r, COOKIE, outline=COOKIE_DARK, width=5)
    for dx, dy in chips:
        c.circle(cx + dx * r, cy + dy * r, max(3, r * 0.14), INK,
                 outline=None)


# --------------------------------------------------------------------- scene
def draw_background(c):
    c.rect(0, 0, W, H, WALL)
    # wall tiles
    for x in range(0, W + 1, 128):
        c.line(x, 0, x, 700, TILE, width=5)
    for y in range(64, 701, 106):
        c.line(0, y, W, y, TILE, width=5)

    # upper cabinets (left + right, gap in the middle for the dog's head)
    for x0, x1 in ((28, 300), (724, 996)):
        c.rrect(x0, 34, x1, 238, 18, TEAL, width=8)
        c.rrect(x0 + 26, 60, x1 - 26, 212, 12, TEAL_LIGHT, width=5)
        c.line((x0 + x1) / 2, 60, (x0 + x1) / 2, 212, INK, width=5)
        c.circle((x0 + x1) / 2 - 22, 196, 9, GOLD, width=4)
        c.circle((x0 + x1) / 2 + 22, 196, 9, GOLD, width=4)
    # hanging utensils left
    c.thick_line([(86, 286), (86, 356)], GRAY_DARK, 10)
    c.ellipse(58, 350, 114, 420, GRAY, width=6)
    c.thick_line([(170, 286), (170, 348)], GRAY_DARK, 10)
    c.rrect(138, 344, 202, 404, 14, GRAY, width=6)
    for dx in (-18, 0, 18):
        c.thick_line([(170 + dx, 356), (170 + dx, 392)], GRAY_DARK, 6)

    # counter: wooden top, teal cabinet front
    c.rect(0, 688, W, 742, WOOD)
    c.line(0, 688, W, 688, INK, width=8)
    c.line(0, 742, W, 742, INK, width=8)
    for x in range(60, W, 170):
        c.line(x, 706, x + 90, 706, WOOD_DARK, width=5)
    c.rect(0, 742, W, H, TEAL_DARK)
    # cabinet doors on the right (dog covers the left)
    for x0 in (600, 800):
        c.rrect(x0, 776, x0 + 176, 982, 14, TEAL, width=6)
        c.circle(x0 + 88, 800, 9, GOLD, width=4)
    c.line(584, 762, W, 762, INK, width=5)


def draw_jar(c):
    """Open cookie jar on the counter, right side; lid tipped beside it."""
    # cookies inside, drawn first so the glass outline frames them
    cookie(c, 872, 596, 42)
    cookie(c, 932, 610, 40)
    cookie(c, 902, 648, 44)
    cookie(c, 856, 656, 36)
    cookie(c, 946, 660, 34)
    # rim
    c.rrect(830, 512, 978, 550, 14, GLASS, width=8)
    # body outline only, so cookies stay visible
    c.rrect(836, 540, 972, 692, 26, None, outline=INK, width=8)
    # glass shine
    c.thick_line([(862, 576), (862, 648)], WHITE, 13)
    # lid, tipped on the counter to the left of the jar
    c.ellipse(736, 640, 836, 700, RED, width=7)
    c.ellipse(758, 622, 814, 662, RED, width=6)
    c.circle(786, 634, 12, GOLD, width=5)
    # spilled cookies + crumbs on the counter
    cookie(c, 700, 676, 26)
    cookie(c, 640, 684, 20)
    for cx, cy, r in ((668, 660, 6), (724, 700, 5), (606, 700, 6),
                      (812, 712, 5), (758, 722, 6), (906, 716, 5)):
        c.circle(cx, cy, r, COOKIE_DARK, outline=None)


def draw_raccoon(c):
    """Tiny raccoon, boosted in the air, one paw deep in the jar."""
    # striped tail curling up behind (right of body, above counter)
    c.thick_line([(660, 580), (702, 608), (746, 624), (786, 620),
                  (814, 600), (830, 566), (832, 528), (824, 494)],
                 GRAY, 44, outline=INK)
    for cx, cy, dx in ((746, 622, 4), (800, 608, 12), (830, 548, 22)):
        c.thick_line([(cx - dx, cy - 20), (cx + dx, cy + 20)], GRAY_DARK, 18)
    c.circle(822, 488, 23, GRAY_DARK, width=6)
    # dangling legs (dog's paws hold these)
    c.thick_line([(576, 580), (554, 628)], GRAY, 40, outline=INK)
    c.thick_line([(640, 590), (644, 634)], GRAY, 40, outline=INK)
    c.ellipse(518, 614, 590, 656, GRAY_DARK, width=6)   # foot
    c.ellipse(608, 620, 680, 662, GRAY_DARK, width=6)   # foot
    # body, leaning toward the jar
    c.rotated_ellipse(628, 520, 108, 92, -18, GRAY, width=8)
    c.rotated_ellipse(648, 548, 66, 56, -18, GRAY_LIGHT, width=5)
    # far arm reaching into the jar mouth
    c.thick_line([(706, 500), (800, 492), (888, 528)], GRAY, 38, outline=INK)
    c.circle(896, 534, 27, GRAY_DARK, width=6)            # paw in jar
    cookie(c, 896, 506, 30)                                # cookie grabbed
    # near arm clutching a cookie to its chest
    c.thick_line([(668, 556), (726, 596)], GRAY, 36, outline=INK)
    cookie(c, 742, 606, 34)
    c.circle(722, 596, 24, GRAY_DARK, width=6)

    # head
    # ears
    c.polygon([(596, 392), (578, 322), (650, 356)], GRAY, width=7)
    c.polygon([(606, 378), (598, 342), (632, 362)], PINK, width=4)
    c.polygon([(724, 366), (766, 304), (782, 382)], GRAY, width=7)
    c.polygon([(736, 362), (758, 330), (766, 368)], PINK, width=4)
    c.circle(688, 432, 96, GRAY, width=8)
    # bulging stuffed cheeks
    c.circle(628, 496, 28, GRAY_LIGHT, width=5)
    c.circle(748, 496, 28, GRAY_LIGHT, width=5)
    # muzzle
    c.ellipse(636, 462, 742, 540, GRAY_LIGHT, width=6)
    # bandit mask
    c.rotated_ellipse(688, 424, 88, 40, 0, GRAY_DARK, width=5)
    # gleeful eyes looking at the jar (to the right)
    for cx in (648, 724):
        c.circle(cx, 424, 21, WHITE, width=5)
        c.circle(cx + 8, 428, 10, INK, outline=None)
        c.circle(cx + 12, 422, 4, WHITE, outline=None)
    # raised brows above mask
    c.arc(622, 356, 676, 396, 200, 330, INK, width=8)
    c.arc(700, 356, 754, 396, 210, 340, INK, width=8)
    # nose + stuffed grin with a cookie corner poking out
    c.ellipse(670, 468, 708, 496, INK, outline=None)
    c.arc(640, 478, 738, 548, 15, 165, INK, width=8)
    cookie(c, 726, 522, 22)
    # crumbs on chin
    for cx, cy in ((664, 540), (696, 550), (640, 522)):
        c.circle(cx, cy, 5, COOKIE_DARK, outline=None)


def draw_dog(c):
    """Big goofy guard dog on hind legs, boosting the raccoon."""
    # wagging tail + motion arcs (left side)
    for r, a0, a1 in ((120, 130, 205), (168, 138, 198)):
        c.arc(150 - r, 760 - r, 150 + r, 760 + r, a0, a1, DOG_DARK, width=10)
    c.thick_line([(268, 820), (176, 768), (128, 682)], DOG, 56, outline=INK)
    c.circle(124, 672, 34, CREAM, width=7)

    # hind legs + big feet
    c.thick_line([(330, 856), (312, 948)], DOG, 78, outline=INK)
    c.thick_line([(478, 856), (500, 948)], DOG, 78, outline=INK)
    c.ellipse(222, 934, 398, 1002, DOG, width=8)
    c.ellipse(424, 934, 600, 1002, DOG, width=8)
    for fx in (300, 512):
        for dx in (-34, 0, 34):
            c.arc(fx + dx - 17, 952, fx + dx + 17, 990, 180, 360, INK, width=6)

    # body
    c.ellipse(226, 470, 584, 952, DOG, width=9)
    c.ellipse(308, 596, 510, 918, CREAM, width=6)

    # arms reaching up, paws cupped under the raccoon's feet
    c.thick_line([(478, 626), (642, 642)], DOG, 62, outline=INK)
    c.thick_line([(462, 548), (548, 632)], DOG, 62, outline=INK)
    # paws form a platform right under the raccoon's feet
    c.ellipse(496, 606, 606, 666, DOG, width=8)
    c.ellipse(590, 612, 700, 672, DOG, width=8)
    for px in (551, 645):
        for dx in (-26, 0, 26):
            c.arc(px + dx - 13, 618, px + dx + 13, 650, 180, 360, INK, width=5)

    # collar + tag
    c.arc(300, 452, 540, 580, 20, 160, RED, width=30)
    c.circle(420, 578, 24, GOLD, width=6)
    star(c, 420, 578, 13, fill=(255, 224, 130))

    # floppy ears (behind head sides)
    c.rotated_ellipse(216, 372, 52, 138, 14, EAR, width=8)
    c.rotated_ellipse(560, 360, 52, 132, -16, EAR, width=8)

    # head
    c.ellipse(218, 168, 566, 540, DOG, width=9)
    # muzzle
    c.ellipse(292, 372, 512, 540, CREAM, width=7)
    # huge open grin
    c.pieslice(318, 398, 494, 552, 0, 180, MOUTH, outline=INK, width=8)
    c.rrect(352, 452, 460, 486, 10, WHITE, width=5)  # teeth
    c.line(406, 454, 406, 484, INK, width=4)
    # tongue lolling out of the grin (over the grin outline)
    c.rotated_ellipse(442, 522, 38, 58, -14, PINK, width=7)
    c.thick_line([(442, 488), (446, 552)], PINK_DARK, 7)
    # nose
    c.ellipse(356, 372, 448, 432, INK, outline=None)
    c.ellipse(376, 382, 410, 402, (110, 90, 80), outline=None)
    # happy eyes looking up-right at the raccoon
    for cx in (322, 470):
        c.circle(cx, 308, 34, WHITE, width=7)
        c.circle(cx + 13, 296, 16, INK, outline=None)
        c.circle(cx + 19, 289, 6, WHITE, outline=None)
    # raised proud brows
    c.arc(278, 232, 366, 292, 195, 340, INK, width=11)
    c.arc(428, 232, 516, 292, 200, 345, INK, width=11)
    # rosy cheeks
    c.circle(272, 420, 26, (250, 160, 130), outline=None)
    c.circle(528, 412, 24, (250, 160, 130), outline=None)

    # too-small guard cap, tilted, with a star badge (no lettering)
    c.rotated_ellipse(368, 176, 118, 58, 10, NAVY, width=8)
    c.rotated_ellipse(452, 196, 96, 26, 10, NAVY, width=7)  # brim
    c.circle(350, 158, 27, GOLD, width=6)
    star(c, 350, 158, 16, fill=(255, 224, 130))


# ------------------------------------------------------------------ PNG out
def downscale(c):
    """Box-downscale the S=2 buffer to W x H rows of RGB bytes."""
    src, sw = c.px, c.w
    rows = []
    for y in range(H):
        top = (2 * y) * sw * 3
        bot = top + sw * 3
        row = bytearray(W * 3)
        for x in range(W):
            i = top + x * 6
            j = bot + x * 6
            o = x * 3
            row[o] = (src[i] + src[i + 3] + src[j] + src[j + 3] + 2) >> 2
            row[o + 1] = (src[i + 1] + src[i + 4] + src[j + 1]
                          + src[j + 4] + 2) >> 2
            row[o + 2] = (src[i + 2] + src[i + 5] + src[j + 2]
                          + src[j + 5] + 2) >> 2
        rows.append(bytes(row))
    return rows


def write_png(path, rows):
    raw = b"".join(b"\x00" + row for row in rows)  # filter 0 per row

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    c = Canvas(W, H, WALL)
    draw_background(c)
    draw_jar(c)
    c.oy = -44  # raccoon layer lifted, as in the original composition
    draw_raccoon(c)
    c.oy = 0
    draw_dog(c)

    # pride sparkles + hearts floating over the dog
    heart(c, 150, 300, 34, PINK)
    heart(c, 648, 206, 26, PINK)
    star(c, 828, 300, 20)
    star(c, 116, 470, 18)
    star(c, 560, 140, 16)
    # falling cookie crumbs between jar and raccoon
    for cx, cy, r in ((842, 580, 7), (812, 626, 6), (866, 640, 5)):
        c.circle(cx, cy, r, COOKIE_DARK, outline=None)

    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png", downscale(c))


if __name__ == "__main__":
    main()
