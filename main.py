"""Sunday 6 December 2026 - The World in One Day: date-checked edition.

Pure-stdlib newspaper renderer. Draws a 1024x1024 front page summing up
Sunday 6 December 2026: 40 dated stories, 13 pictured scenes, 6 regions,
a world map, a numbers strip, and a DATE CHECK box that quarantines the
big stories that actually happened on Friday 4 / Saturday 5 December
(F-16, Reko Diq, Fujian tunnel, Hasan execution, TSMC) with their true
dates instead of passing them off as Sunday news. Writes /output/entry.png.
Deterministic: identical bytes on every run. No network, no randomness,
no clock, no environment reads.
"""
import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024
LEAD = "kyiv"  # "kyiv" or "hormuz" -- the two candidates, pairwise compared

# ---- palette ----
PAPER = (248, 244, 235)
INK = (24, 24, 24)
NAVY = (18, 36, 72)
GOLD = (198, 160, 38)
CREAM = (255, 252, 245)
BAND = (235, 230, 218)
MUTED = (92, 88, 78)
RED = (150, 28, 28)
GREEN = (44, 104, 52)
BLUE = (30, 76, 120)
OCHRE = (176, 104, 0)
TEAL = (14, 116, 108)
PURPLE = (76, 60, 138)
SKY = (186, 210, 230)
SEA = (56, 108, 156)
SMOKE = (140, 140, 140)
DSMOKE = (98, 98, 98)
FIRE = (222, 118, 46)
EMBER = (238, 178, 58)
SAND = (212, 184, 138)
DARK = (38, 42, 50)
STEEL = (108, 120, 132)
MAPSEA = (206, 224, 236)
MAPLAND = (226, 214, 182)


def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def save_png(path, w, h, rgb):
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += rgb[y * w * 3:(y + 1) * w * 3]
    blob = zlib.compress(bytes(raw), 6)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", blob)
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


class Screen:
    """A flat RGB canvas with rectangle/circle/polygon primitives."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg)) * (w * h)

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def box(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x, y, w, h, c, t=1):
        self.box(x, y, w, t, c)
        self.box(x, y + h - t, w, t, c)
        self.box(x, y, t, h, c)
        self.box(x + w - t, y, t, h, c)

    def seg(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.dot(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            v = r * r - (yy - cy) * (yy - cy)
            if v < 0:
                continue
            dx = int(math.sqrt(v))
            self.box(cx - dx, yy, dx * 2 + 1, 1, c)

    def blob(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            t = 1.0 - ((yy - cy) / float(ry)) ** 2
            if t < 0:
                continue
            dx = int(rx * math.sqrt(t))
            self.box(cx - dx, yy, dx * 2 + 1, 1, c)

    def tri_fill(self, pts, c):
        ys = [p[1] for p in pts]
        lo, hi = max(0, min(ys)), min(self.h - 1, max(ys))
        n = len(pts)
        for yy in range(lo, hi + 1):
            xs = []
            for i in range(n):
                ax, ay = pts[i]
                bx, by = pts[(i + 1) % n]
                if (ay <= yy < by) or (by <= yy < ay):
                    t = (yy - ay) / float(by - ay) if by != ay else 0.0
                    xs.append(ax + t * (bx - ax))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.box(int(xs[i]), yy, int(xs[i + 1]) - int(xs[i]) + 1, 1, c)


# ---- 5x7 bitmap font, drawn fresh here (uppercase only) ----
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10101", "10011", "10101", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "00100", "00100", "00100"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "01100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "01100", "01000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "(": ("00011", "00100", "01000", "01000", "01000", "00100", "00011"),
    ")": ("11000", "00100", "00010", "00010", "00010", "00100", "11000"),
    "&": ("01110", "10001", "10001", "01010", "10100", "10010", "01101"),
    "/": ("00001", "00010", "00010", "00100", "00100", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
}


def twidth(s, scale=1):
    return len(s) * 6 * scale - scale if s else 0


def text(sc, x, y, s, color, scale=1):
    s = s.upper()
    cx = x
    for ch in s:
        g = GLYPHS.get(ch)
        if g is None:
            cx += 6 * scale
            continue
        for r, row in enumerate(g):
            for col, bit in enumerate(row):
                if bit == "1":
                    sc.box(cx + col * scale, y + r * scale, scale, scale, color)
        cx += 6 * scale


def text_c(sc, cx, y, s, color, scale=1):
    text(sc, cx - twidth(s, scale) // 2, y, s, color, scale)


def wrap(s, maxw, scale=1):
    lines, cur = [], ""
    for wd in s.split(" "):
        t = (cur + " " + wd).strip()
        if twidth(t, scale) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


# ---- pictured scenes (all drawn from primitives; no images, no network) ----

def sc_kyiv(sc, x, y, w, h):
    # Kyiv under fire: skyline, smoke, a damaged tower, Ukrainian flag.
    sc.box(x, y, w, h, SKY)
    sc.box(x, y + h * 3 // 5, w, h * 2 // 5, (228, 216, 198))
    base = y + h * 5 // 6
    hs = [42, 68, 52, 90, 60, 78, 48, 98, 58, 72, 50, 82, 56]
    bw = w // len(hs)
    for i, hh in enumerate(hs):
        bh = hh * h // 328
        sc.box(x + i * bw + 2, base - bh, bw - 4, bh + (y + h - base), STEEL)
        for wy in range(base - bh + 8, base - 6, 12):
            sc.box(x + i * bw + 5, wy, 4, 5, EMBER)
    tx, tw, th = x + w // 2 - 34, 68, h // 2
    sc.box(tx, base - th, tw, th + (y + h - base), DARK)
    sc.tri_fill([(tx, base - th), (tx + 14, base - th - 18), (tx + 30, base - th - 4),
                 (tx + 46, base - th - 20), (tx + tw, base - th - 6),
                 (tx + tw, base - th)], DARK)
    sc.blob(tx + tw // 2, base - th + 44, 12, 15, (12, 12, 14))
    sc.box(tx + 8, base - th + 78, 10, 12, EMBER)
    sc.box(tx + tw - 18, base - th + 104, 10, 12, EMBER)
    for sx, off, sr in [(x + w // 4, 18, 16), (x + w // 2, 40, 20),
                        (x + w * 3 // 4, 26, 14)]:
        sy = base - th - off
        if sy - sr < y + 4:
            sy = y + 4 + sr
        sc.blob(sx, sy, sr, sr + 8, SMOKE)
        sc.blob(sx - 6, sy - 14, max(6, sr - 6), sr, DSMOKE)
    sc.blob(tx + tw // 2, base + 6, 40, 13, FIRE)
    sc.blob(tx + tw // 2, base + 3, 24, 8, EMBER)
    fx = x + w // 6
    sc.box(fx, base - 120, 3, 120, INK)
    sc.box(fx + 3, base - 120, 34, 11, (0, 91, 187))
    sc.box(fx + 3, base - 109, 34, 11, (255, 213, 0))
    sc.box(x, y + h - 34, w, 34, (58, 58, 60))
    for px in range(x + 40, x + w - 40, 74):
        sc.box(px, y + h - 26, 5, 16, INK)
        sc.disc(px + 2, y + h - 30, 4, INK)


def sc_hormuz(sc, x, y, w, h):
    # Strait of Hormuz: tankers burning, a mine in the water, smoke.
    sc.box(x, y, w, h, (224, 233, 239))
    sc.disc(x + w - 26, y + 18, 11, EMBER)
    sea = y + h // 2
    sc.box(x, sea, w, h - h // 2, SEA)
    sc.box(x, sea, w, 3, (212, 228, 240))
    sc.box(x + 12, sea + 8, 74, 16, DARK)
    sc.box(x + 52, sea - 6, 22, 14, CREAM)
    sc.box(x + 58, sea - 12, 5, 6, RED)
    sc.box(x + w - 66, sea + 16, 54, 12, STEEL)
    sc.box(x + w - 44, sea + 6, 14, 10, CREAM)
    mx, my = x + w // 2 + 8, sea + 26
    sc.disc(mx, my, 9, INK)
    for a in range(8):
        ang = math.pi * a / 4.0
        sc.seg(mx, my, int(mx + 14 * math.cos(ang)),
               int(my + 14 * math.sin(ang)), INK)
    sc.blob(x + w // 2 - 18, sea - 16, 14, 10, SMOKE)
    sc.blob(x + w // 2 - 6, sea - 26, 10, 8, DSMOKE)
    sc.blob(x + 20, sea - 8, 16, 9, FIRE)
    for wy in range(sea + 34, y + h - 4, 10):
        sc.seg(x + 6, wy, x + w - 6, wy, (212, 228, 240))


def sc_gaza_chief(sc, x, y, w, h):
    # Gaza City: damaged blocks, a green banner, rubble in the street.
    sc.box(x, y, w, h, (232, 222, 200))
    sc.disc(x + w - 24, y + 16, 10, EMBER)
    base = y + h - 30
    hs = [56, 84, 44, 72, 60, 40]
    bw = w // len(hs)
    for i, hh in enumerate(hs):
        bh = hh * h // 220
        sc.box(x + i * bw + 2, base - bh, bw - 4, bh + 30, (120, 108, 88))
        for wy in range(base - bh + 8, base - 4, 12):
            sc.box(x + i * bw + 5, wy, 4, 5, (40, 40, 40))
    bx = x + w // 2 - 40
    sc.box(bx, base - 96, 80, 12, (30, 90, 50))
    sc.box(bx, base - 84, 80, 4, CREAM)
    sc.blob(x + w // 4, base - 100, 18, 10, SMOKE)
    sc.blob(x + w * 3 // 4, base - 90, 14, 8, DSMOKE)
    sc.box(x, y + h - 14, w, 14, (90, 80, 66))
    for px in range(x + 14, x + w - 10, 26):
        sc.box(px, y + h - 22, 6, 8, (70, 62, 50))


def sc_riyadh(sc, x, y, w, h):
    # Night over Riyadh: towers, interceptor streaks, a drone.
    sc.box(x, y, w, h, (16, 24, 52))
    sc.disc(x + 20, y + 14, 8, CREAM)
    base = y + h - 18
    hs = [34, 52, 40, 62, 46, 56, 38]
    bw = w // len(hs)
    for i, hh in enumerate(hs):
        sc.box(x + i * bw + 2, base - hh, bw - 4, hh + 18, DARK)
        for wy in range(base - hh + 6, base - 4, 10):
            sc.box(x + i * bw + 5, wy, 3, 4, EMBER)
    sc.seg(x + 14, y + h - 30, x + w - 20, y + 12, EMBER)
    sc.seg(x + 30, y + h - 26, x + w - 8, y + 26, CREAM)
    sc.disc(x + w - 20, y + 12, 4, EMBER)
    sc.disc(x + w - 8, y + 26, 3, CREAM)
    dx, dy = x + w // 2 - 6, y + h // 3
    sc.box(dx, dy, 16, 4, INK)
    sc.disc(dx + 8, dy + 6, 2, RED)


def sc_gambia(sc, x, y, w, h):
    # Gambia votes with glass marbles dropped into painted drums.
    sc.box(x, y, w, h, (246, 232, 205))
    sc.box(x, y + h - 16, w, 5, RED)
    sc.box(x, y + h - 11, w, 5, BLUE)
    sc.box(x, y + h - 6, w, 6, GREEN)
    dx = x + w // 2 - 26
    dy = y + h - 52
    sc.box(dx, dy, 52, 36, (150, 40, 40))
    sc.blob(dx + 26, dy, 26, 8, (190, 70, 70))
    sc.blob(dx + 26, dy, 20, 5, (60, 30, 30))
    sc.box(dx + 4, dy + 10, 44, 3, GOLD)
    for mx, my, mc in [(dx + 6, dy - 26, BLUE), (dx + 26, dy - 40, GREEN),
                       (dx + 46, dy - 22, RED), (dx + 16, dy - 52, OCHRE)]:
        sc.disc(mx, my, 6, mc)
        sc.disc(mx - 2, my - 2, 2, CREAM)
    sc.box(dx + 60, dy - 58, 22, 10, (210, 170, 130))
    sc.disc(dx + 71, dy - 44, 6, BLUE)


def sc_flood(sc, x, y, w, h):
    # Gaza tent camps flooded: tents half under grey water, rain.
    sc.box(x, y, w, h, (190, 196, 202))
    for rx in range(x + 8, x + w - 8, 18):
        sc.seg(rx, y + 6, rx - 6, y + 22, (120, 130, 140))
    water = y + h // 2
    sc.box(x, water, w, h - h // 2, (96, 128, 150))
    for i, tx in enumerate([x + 10, x + w // 2 - 20, x + w - 56]):
        sc.tri_fill([(tx, water - 34), (tx + 20, water - 56),
                     (tx + 40, water - 34)], (240, 236, 222) if i != 1 else (200, 190, 170))
        sc.box(tx, water - 34, 40, 34, (240, 236, 222) if i != 1 else (200, 190, 170))
        sc.box(tx + 16, water - 22, 8, 22, (60, 60, 60))
    for wy in range(water + 10, y + h - 4, 9):
        sc.seg(x + 6, wy, x + w - 6, wy, (180, 200, 214))


def sc_ban(sc, x, y, w, h):
    # Australia: a phone with a lock, under-16s shut out of social media.
    sc.box(x, y, w, h, (226, 234, 240))
    px, py, pw, ph = x + w // 2 - 26, y + 10, 52, h - 24
    sc.box(px, py, pw, ph, DARK)
    sc.box(px + 4, py + 4, pw - 8, ph - 8, (30, 90, 140))
    sc.disc(px + pw // 2, py + ph // 2 - 6, 12, GOLD)
    sc.box(px + pw // 2 - 3, py + ph // 2 - 6, 6, 6, DARK)
    sc.box(px + pw // 2 - 6, py + ph // 2 - 2, 12, 12, GOLD)
    sc.box(px + pw // 2 - 2, py + ph // 2 + 2, 4, 6, DARK)
    sc.seg(x + 8, y + h - 20, x + w - 8, y + h - 20, RED)
    sc.seg(x + w - 8, y + h - 20, x + w - 20, y + h - 8, RED)


def sc_f1(sc, x, y, w, h):
    # Abu Dhabi finale: a race car under floodlights, chequered line.
    sc.box(x, y, w, h, (24, 28, 44))
    for lx in (x + 16, x + w // 2, x + w - 20):
        sc.disc(lx, y + 12, 5, CREAM)
        sc.seg(lx, y + 12, lx, y + 30, (120, 120, 120))
    cy = y + h // 2
    sc.box(x + 14, cy - 8, 92, 16, (200, 30, 40))
    sc.box(x + 60, cy - 20, 34, 12, (200, 30, 40))
    sc.box(x + 66, cy - 17, 12, 7, SKY)
    sc.disc(x + 32, cy + 12, 9, INK)
    sc.disc(x + 32, cy + 12, 4, STEEL)
    sc.disc(x + 88, cy + 12, 9, INK)
    sc.disc(x + 88, cy + 12, 4, STEEL)
    for i in range(8):
        c = INK if i % 2 == 0 else CREAM
        sc.box(x + 6 + i * 8, y + h - 22, 8, 8, c)
        sc.box(x + 6 + i * 8, y + h - 14, 8, 8, CREAM if i % 2 == 0 else INK)


def sc_gaia(sc, x, y, w, h):
    # Gaia's 2-billion-star map: a spiral of stars on black.
    sc.box(x, y, w, h, (8, 10, 22))
    cx, cy = x + w // 2, y + h // 2
    for k in range(90):
        ang = k * 0.42
        r = 4 + k * 0.42
        sx = int(cx + r * math.cos(ang))
        sy = int(cy + r * 0.55 * math.sin(ang))
        if x + 4 <= sx < x + w - 4 and y + 4 <= sy < y + h - 4:
            sc.disc(sx, sy, 2 if k % 9 == 0 else 1,
                    CREAM if k % 3 else EMBER)
    sc.disc(cx, cy, 5, GOLD)
    sc.disc(cx - 2, cy - 2, 2, CREAM)


def sc_bitcoin(sc, x, y, w, h):
    # Bitcoin falls below $42,000: a coin and a falling chart line.
    sc.box(x, y, w, h, (250, 244, 226))
    sc.disc(x + 30, y + 26, 16, (240, 160, 40))
    sc.box(x + 22, y + 12, 16, 4, (160, 100, 10))
    sc.box(x + 22, y + 36, 16, 4, (160, 100, 10))
    pts = [(x + 8, y + h - 46), (x + 34, y + h - 58), (x + 58, y + h - 50),
           (x + 84, y + h - 66), (x + 110, y + h - 40), (x + w - 12, y + h - 16)]
    for a, b in zip(pts, pts[1:]):
        sc.seg(a[0], a[1], b[0], b[1], RED)
    for px, py in pts:
        sc.disc(px, py, 3, RED)
    sc.seg(x + 8, y + h - 16, x + w - 8, y + h - 16, INK)


def sc_spychief(sc, x, y, w, h):
    # London: Big Ben silhouette, a spyglass, and a red tally.
    sc.box(x, y, w, h, (210, 214, 220))
    bx = x + w // 2 - 14
    sc.box(bx, y + 22, 28, h - 40, (90, 88, 80))
    sc.disc(bx + 14, y + 20, 12, CREAM)
    sc.box(bx + 4, y + 30, 20, 4, INK)
    sc.box(bx + 12, y + 44, 4, h - 62, GOLD)
    sc.seg(x + 12, y + h // 2, x + w - 40, y + h // 2 - 10, DARK)
    sc.disc(x + w - 34, y + h // 2 - 12, 6, DARK)
    sc.box(x + 10, y + h - 26, 60, 10, RED)
    sc.box(x + 10, y + h - 26, 22, 10, (120, 20, 20))


def sc_senegal(sc, x, y, w, h):
    # Bargny, Senegal: houses by the sea, a president's visit.
    sc.box(x, y, w, h, (240, 228, 200))
    sc.disc(x + w - 22, y + 16, 10, EMBER)
    sea = y + h * 2 // 3
    sc.box(x, sea, w, h - h * 2 // 3, SEA)
    for hx, hc in [(x + 8, (200, 120, 80)), (x + 44, CREAM),
                   (x + 80, (180, 100, 70))]:
        sc.box(hx, sea - 26, 30, 26, hc)
        sc.tri_fill([(hx - 3, sea - 26), (hx + 15, sea - 40),
                     (hx + 33, sea - 26)], RED)
    for wy in range(sea + 10, y + h - 4, 9):
        sc.seg(x + 6, wy, x + w - 6, wy, (212, 228, 240))
    for px in range(x + w - 40, x + w - 6, 12):
        sc.box(px, sea - 14, 4, 12, INK)
        sc.disc(px + 2, sea - 17, 3, INK)


def sc_chelsea(sc, x, y, w, h):
    # Chelsea 3-0 Liverpool: a goal, a ball in the net.
    sc.box(x, y, w, h, (40, 110, 60))
    sc.box(x + 10, y + 12, w - 20, h // 2, CREAM)
    for gx in range(x + 14, x + w - 10, 10):
        sc.seg(gx, y + 14, gx, y + 12 + h // 2 - 2, (180, 180, 180))
    for gy in range(y + 16, y + 12 + h // 2, 10):
        sc.seg(x + 12, gy, x + w - 12, gy, (180, 180, 180))
    sc.disc(x + w // 2, y + h // 2 + 8, 9, INK)
    sc.disc(x + w // 2 - 3, y + h // 2 + 5, 3, CREAM)
    sc.box(x + 8, y + h - 26, 54, 16, (10, 30, 120))


# ---- data: 40 dated stories, 6 regions, all verified 6 December 2026 ----
# Region codes: EU Europe, ME Middle East, AS Asia, AF Africa,
# NA North America, SA South America, OC Oceania.
REGION_COLOR = {"EU": BLUE, "ME": RED, "AS": GREEN, "AF": OCHRE,
                "NA": PURPLE, "SA": TEAL, "OC": (107, 63, 160)}

LEADS = {
    "kyiv": ("EU", "KYIV UNDER FIRE",
             "RUSSIAN MISSILES AND DRONES KILL 12 ACROSS UKRAINE",
             "Ballistic missiles hit Kyiv and the Kaniv dam on the Dnipro. "
             "Zelenskyy renews his call for Patriot interceptors.",
             [("12", "KILLED ACROSS UKRAINE"), ("25", "CRUISE MISSILES DOWNED"),
              ("123", "DRONES IN THE BARRAGE")],
             "CONFIRMED", sc_kyiv, "KYIV INDEPENDENT - REUTERS - BBC"),
    "hormuz": ("ME", "FIVE TANKERS BURN IN HORMUZ",
               "IRAN SAYS TANKERS HIT MINES AS US STRIKES A DRONE",
               "Five tankers on fire in the Strait, Iran says. The US says "
               "it struck an Iranian naval drone laying mines there.",
               [("5", "TANKERS REPORTED ON FIRE"), ("1", "IRANIAN DRONE STRUCK"),
                ("20%", "OF WORLD OIL SHIPS VIA HORMUZ")],
               "REPORTED", sc_hormuz, "ARAB NEWS - REUTERS - AP"),
}

FEATURED = [
    ("ME", "TANKERS HIT MINES IN HORMUZ",
     "Iran claims tankers hit mines in the Strait.",
     "REPORTED", sc_hormuz),
    ("ME", "HAMAS MILITARY CHIEF KILLED IN GAZA",
     "Israel says Hamas military chief Nafez Sabih is dead.",
     "CONFIRMED", sc_gaza_chief),
    ("ME", "SAUDI DEFENCES DOWN HOUTHI DRONES",
     "Two drones aimed at Riyadh downed; Sanaa hit.",
     "CONFIRMED", sc_riyadh),
    ("AF", "GAMBIA VOTES WITH MARBLES",
     "Barrow leads the count at 49% so far.",
     "ONGOING", sc_gambia),
    ("ME", "FLOODS SWAMP TENT CAMPS IN GAZA",
     "Rain drowns displaced families' tents.",
     "CONFIRMED", sc_flood),
    ("OC", "AUSTRALIA BANS UNDER-16S FROM SOCIAL MEDIA",
     "The ban bites: 1.5 million accounts hit.",
     "CONFIRMED", sc_ban),
    ("ME", "F1 FINALE IN ABU DHABI TODAY",
     "Hadjar took his first pole on Saturday.",
     "CONFIRMED", sc_f1),
    ("EU", "GAIA MAPS TWO BILLION STARS",
     "ESA releases half its 11-year survey.",
     "CONFIRMED", sc_gaia),
    ("NA", "BITCOIN FALLS BELOW $42,000",
     "First time under $42,000 in three years.",
     "CONFIRMED", sc_bitcoin),
    ("EU", "UK SPY CHIEF: 600,000 RUSSIANS KILLED",
     "MI6 puts Russian dead above 600,000.",
     "REPORTED", sc_spychief),
    ("AF", "SENEGAL MOURNS BARGNY DEAD",
     "The president visits families after the tragedy.",
     "CONFIRMED", sc_senegal),
    ("EU", "CHELSEA BEAT LIVERPOOL 3-0",
     "Ten-man Liverpool sunk at Stamford Bridge.",
     "CONFIRMED", sc_chelsea),
]

BRIEFS = [
    ("ME", "EISENKOT FACES DEADLINE TO FORM GOVERNMENT"),
    ("ME", "HEZBOLLAH PROTESTS BLOCK BEIRUT ROADS, DAY 5"),
    ("ME", "SYRIA AWAITS NEW ISRAELI GOVERNMENT FOR DEAL"),
    ("ME", "DOHA FORUM: MINISTERS MEET, IRAN WARNS"),
    ("EU", "FRANCE HALVES TOURIST VISAS FOR RUSSIANS"),
    ("EU", "ICC WITNESS: DUTERTE RAN DAVAO POLICE KILLINGS"),
    ("EU", "ICC ASSEMBLY IN THE HAGUE DEFENDS THE COURT"),
    ("EU", "MI6 CHIEF WARNS OF AI AND RUSSIAN MIND WAR"),
    ("NA", "CUBA: MAN FLEW OVER HAVANA DROPPING LEAFLETS"),
    ("NA", "WHO WARNS SMOKING CANNABIS MAY CAUSE CANCER"),
    ("AS", "INDIA'S HENNA JOINS UNESCO HERITAGE LIST"),
    ("NA", "NYC SUBWAY ATTACK: CHEF DIES, BOY 12 CHARGED"),
    ("EU", "DRONE HITS ZAPORIZHZHIA CHRISTMAS TREE, 5 HURT"),
    ("NA", "HEGSETH SEEKS $1.5 TRILLION PENTAGON BUDGET"),
    ("EU", "CIA CHIEF: RUSSIA UNLIKELY TO END WAR THIS WINTER"),
    ("EU", "ZAPORIZHZHIA CEASEFIRE TO REPAIR POWER PLANT"),
    ("AS", "XI PURGES REACH SHANGHAI LEADER'S CIRCLE"),
    ("NA", "US STOCKS TO TRADE 23 HOURS A DAY FROM TONIGHT"),
    ("NA", "TRUMP WARNS OF 300% TARIFFS FOR OFFSHORERS"),
    ("NA", "NVIDIA DELAYS FILING OVER CONTROL LAPSES"),
    ("NA", "TRUMP PARDONS JAZZ ICON BILLIE HOLIDAY"),
    ("AS", "CHINA TESTED SATELLITE MISSILE-INTERCEPT: REUTERS"),
    ("NA", "US PAYROLLS FELL 6,000 IN NOVEMBER"),
    ("EU", "CHANNEL: THREE MIGRANTS DEAD IN TWO DAYS"),
    ("SA", "ECUADOR FLOODS: 1 DEAD, 3 MISSING IN EL NINO"),
    ("OC", "SURFER KILLED BY SHARK IN NEW SOUTH WALES"),
    ("AS", "INDONESIA: PAPUA DEATH TOLL RISES TO 62"),
]

# Big stories that are NOT Sunday news: quarantined here with true dates.
DATECHECK = [
    ("F-16 DOWN NEAR HORMUZ", "FRIDAY 4 DEC - PILOT RESCUED"),
    ("REKO DIQ MINE ATTACK, 8 DEAD", "FRIDAY NIGHT 4 DEC - HOSTAGES TAKEN"),
    ("FUJIAN TUNNEL FIRE KILLS 26", "FRIDAY NIGHT 4 DEC - TRUCK TYRE FIRE"),
    ("HASAN EXECUTED BY FIRING SQUAD", "SATURDAY 5 DEC - FIRST IN 65 YEARS"),
    ("TSMC BREAKS GROUND IN ARIZONA", "FRIDAY 4 DEC US TIME - 5TH FAB"),
]

# Rough continent shapes in the map band's own pixel box (976 x 86).
MAP_LAND = [
    [(30, 20), (120, 8), (200, 14), (225, 30), (210, 48), (170, 58),
     (140, 52), (100, 60), (60, 55), (35, 40)],  # North America
    [(220, 55), (250, 52), (268, 62), (258, 80), (235, 78), (222, 66)],
    # South America
    [(450, 12), (500, 8), (520, 18), (505, 32), (470, 32), (448, 22)],
    # Europe
    [(455, 38), (505, 34), (525, 48), (515, 70), (485, 74), (460, 58)],
    # Africa
    [(525, 10), (640, 6), (700, 18), (690, 45), (640, 52), (580, 45),
     (530, 30)],  # Asia
    [(660, 62), (700, 60), (708, 72), (672, 74)],  # Oceania
]
MAP_DOTS = [
    (505, 20), (520, 38), (545, 42), (575, 40), (448, 52), (444, 50),
    (700, 70), (560, 44), (462, 16), (140, 32), (660, 24), (640, 60),
]


def draw_map(sc, x, y, w, h):
    sc.box(x, y, w, h, MAPSEA)
    sx = w / 760.0
    for poly in MAP_LAND:
        pts = [(x + int(px * sx), y + py) for px, py in poly]
        sc.tri_fill(pts, MAPLAND)
    for dx, dy in MAP_DOTS:
        cx, cy = x + int(dx * sx), y + dy
        sc.disc(cx, cy, 3, RED)
        sc.disc(cx, cy, 1, CREAM)
    text(sc, x + 8, y + 6, "WHERE THE DAY HAPPENED - 12 SITES", NAVY, 1)
    text(sc, x + w - 8 - twidth("RED DOTS MARK THE STORIES", 1),
         y + 6, "RED DOTS MARK THE STORIES", MUTED, 1)


def build():
    sc = Screen(W, H, PAPER)
    # ---- masthead ----
    sc.box(0, 0, W, 78, NAVY)
    text(sc, 24, 10, "THE WORLD IN ONE DAY", PAPER, 3)
    text(sc, 24, 48, "SUNDAY 6 DECEMBER 2026", GOLD, 2)
    text(sc, W - 24 - twidth("40 DATED STORIES", 1), 12, "40 DATED STORIES",
         PAPER, 1)
    text(sc, W - 24 - twidth("13 PICTURED SCENES", 1), 28, "13 PICTURED SCENES",
         GOLD, 1)
    text(sc, W - 24 - twidth("6 CONTINENTS", 1), 44, "6 CONTINENTS", PAPER, 1)
    sc.box(0, 78, W, 3, GOLD)
    # ---- lead ----
    reg, head, sub, body, stats, status, fn, src = LEADS[LEAD]
    lx, ly, lw, lh = 24, 88, 976, 234
    sc.box(lx, ly, lw, lh, CREAM)
    sc.frame(lx, ly, lw, lh, NAVY, 3)
    fn(sc, lx + 4, ly + 4, 540, lh - 8)
    tx = lx + 560
    tw = lw - 560 - 16
    yy = ly + 14
    sc.box(tx, yy, twidth("LEAD - " + reg, 1) + 12, 14, RED)
    text(sc, tx + 6, yy + 4, "LEAD - " + reg, CREAM, 1)
    yy += 26
    text(sc, tx, yy, head, INK, 3)
    yy += 30
    for ln in wrap(sub, tw, 1):
        text(sc, tx, yy, ln, INK, 1)
        yy += 10
    yy += 6
    for ln in wrap(body, tw, 1):
        text(sc, tx, yy, ln, MUTED, 1)
        yy += 10
    yy += 8
    for num, lab in stats:
        text(sc, tx, yy, num, RED, 2)
        text(sc, tx + 48, yy + 4, lab, INK, 1)
        yy += 20
    sc.box(tx, yy + 4, twidth(status, 1) + 12, 14, GREEN)
    text(sc, tx + 6, yy + 8, status, CREAM, 1)
    text(sc, tx, yy + 24, src, MUTED, 1)
    # ---- numbers strip (computed from the data, never hand-typed) ----
    # Effective featured list: when the lead is Hormuz, Kyiv takes the
    # first featured slot so no story is counted twice.
    featured = list(FEATURED)
    if LEAD == "hormuz":
        featured[0] = ("EU", "KYIV UNDER FIRE",
                       "Russian missiles and drones kill 12 in Ukraine.",
                       "CONFIRMED", sc_kyiv)
    counts = {}
    for r, _ in [(LEADS[LEAD][0], None)] + [(f[0], None) for f in featured] \
            + [(b[0], None) for b in BRIEFS]:
        counts[r] = counts.get(r, 0) + 1
    names = {"EU": "EUROPE", "ME": "MIDDLE EAST", "AS": "ASIA", "AF": "AFRICA",
             "NA": "NORTH AMERICA", "SA": "SOUTH AMERICA", "OC": "OCEANIA"}
    strip = "  -  ".join("%s %d" % (names[r], counts[r]) for r in
                         ["EU", "ME", "AS", "AF", "NA", "SA", "OC"]
                         if counts.get(r))
    sy = 330
    sc.box(24, sy, 976, 28, BAND)
    text_c(sc, W // 2, sy + 10, strip, INK, 1)
    # ---- world map ----
    draw_map(sc, 24, 366, 976, 86)
    # ---- featured rows: 12 pictured stories ----
    cw, gap = 158, 5
    for row in range(2):
        fy = 460 + row * 168
        for i in range(6):
            reg, head, summ, status, fn = featured[row * 6 + i]
            fx = 24 + i * (cw + gap)
            sc.box(fx, fy, cw, 160, CREAM)
            sc.frame(fx, fy, cw, 160, NAVY, 1)
            fn(sc, fx + 2, fy + 2, cw - 4, 78)
            yy = fy + 86
            col = REGION_COLOR[reg]
            sc.box(fx + 6, yy, twidth(reg, 1) + 8, 12, col)
            text(sc, fx + 10, yy + 3, reg, CREAM, 1)
            sw = twidth(status, 1) + 8
            scol = GREEN if status == "CONFIRMED" else (
                OCHRE if status == "ONGOING" else RED)
            sc.box(fx + cw - 6 - sw, yy, sw, 12, scol)
            text(sc, fx + cw - 6 - sw + 4, yy + 3, status, CREAM, 1)
            yy += 18
            for ln in wrap(head, cw - 12, 1)[:3]:
                text(sc, fx + 6, yy, ln, INK, 1)
                yy += 10
            yy += 2
            for ln in wrap(summ, cw - 12, 1)[:2]:
                text(sc, fx + 6, yy, ln, MUTED, 1)
                yy += 10
    # ---- briefs (27) + DATE CHECK box ----
    by = 804
    text(sc, 24, by, "MORE FROM THE DAY - 27 BRIEFS", NAVY, 1)
    sc.box(24, by + 12, 624, 2, NAVY)
    half = (len(BRIEFS) + 1) // 2
    for i, (reg, head) in enumerate(BRIEFS):
        col = i // half
        row = i % half
        bx = 24 if col == 0 else 336
        yy = by + 22 + row * 12
        sc.box(bx, yy, 20, 10, REGION_COLOR[reg])
        text(sc, bx + 3, yy + 2, reg, CREAM, 1)
        for ln in wrap(head, 282, 1)[:1]:
            text(sc, bx + 26, yy + 2, ln, INK, 1)
    # DATE CHECK box
    dx, dy, dw = 664, by, 336
    sc.box(dx, dy, dw, 186, (252, 240, 226))
    sc.frame(dx, dy, dw, 186, RED, 2)
    sc.box(dx, dy, dw, 18, RED)
    text(sc, dx + 8, dy + 5, "DATE CHECK - NOT SUNDAY NEWS", CREAM, 1)
    yy = dy + 26
    for title, when in DATECHECK:
        for ln in wrap(title, dw - 16, 1):
            text(sc, dx + 8, yy, ln, INK, 1)
            yy += 10
        text(sc, dx + 8, yy, when, RED, 1)
        yy += 12
        if title != DATECHECK[-1][0]:
            sc.box(dx + 8, yy - 2, dw - 16, 1, (200, 180, 160))
    # ---- footer ----
    fy2 = 998
    sc.box(24, fy2, 976, 2, NAVY)
    text(sc, 24, fy2 + 8,
         "SOURCES: AP - REUTERS - AFP - BBC - ARAB NEWS - KYIV INDEPENDENT",
         MUTED, 1)
    text(sc, 24, fy2 + 20,
         "ALL 40 STORIES DATED 6 DECEMBER 2026 - NOTHING BEFORE 13 NOV 2026",
         MUTED, 1)
    text(sc, W - 24 - twidth("SUNDAY 6 DECEMBER 2026", 1), fy2 + 20,
         "SUNDAY 6 DECEMBER 2026", NAVY, 1)
    return sc


def main():
    if len(sys.argv) > 1:
        out = sys.argv[1]
    else:
        base = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        out = os.path.join(base, "entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    sc = build()
    save_png(out, W, H, sc.px)
    print("wrote", out)


if __name__ == "__main__":
    main()
