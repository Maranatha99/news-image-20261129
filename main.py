#!/usr/bin/env python3
"""news-image-20261129 — one-page newspaper front page summing up the
world's news of Sunday, 29 November 2026.

Pure Python standard library: its own 5x7 bitmap font, its own PNG
writer (zlib), no Pillow, no network. Deterministic: two runs give
byte-identical output. Writes entry.png (1024x1024) in the current
directory and, when /output exists, also to /output/entry.png.
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font ---
# 5x7 bitmap font, one row per string, '#' = ink. Written from scratch.
FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'J': ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'Q': ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    'W': ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    'X': ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    'Z': ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    'a': ["00000", "00000", "01110", "00001", "01111", "10001", "01111"],
    'b': ["10000", "10000", "11110", "10001", "10001", "10001", "11110"],
    'c': ["00000", "00000", "01110", "10001", "10000", "10001", "01110"],
    'd': ["00001", "00001", "01111", "10001", "10001", "10001", "01111"],
    'e': ["00000", "00000", "01110", "10001", "11111", "10000", "01110"],
    'f': ["00110", "01001", "01000", "11110", "01000", "01000", "01000"],
    'g': ["00000", "01111", "10001", "10001", "01111", "00001", "01110"],
    'h': ["10000", "10000", "11110", "10001", "10001", "10001", "10001"],
    'i': ["00100", "00000", "01100", "00100", "00100", "00100", "01110"],
    'j': ["00010", "00000", "00110", "00010", "00010", "10010", "01100"],
    'k': ["10000", "10000", "10010", "10100", "11000", "10100", "10010"],
    'l': ["01100", "00100", "00100", "00100", "00100", "00100", "01110"],
    'm': ["00000", "00000", "11010", "10101", "10101", "10101", "10101"],
    'n': ["00000", "00000", "11110", "10001", "10001", "10001", "10001"],
    'o': ["00000", "00000", "01110", "10001", "10001", "10001", "01110"],
    'p': ["00000", "11110", "10001", "10001", "11110", "10000", "10000"],
    'q': ["00000", "01111", "10001", "10001", "01111", "00001", "00001"],
    'r': ["00000", "00000", "10110", "11001", "10000", "10000", "10000"],
    's': ["00000", "00000", "01111", "10000", "01110", "00001", "11110"],
    't': ["01000", "01000", "11110", "01000", "01000", "01001", "00110"],
    'u': ["00000", "00000", "10001", "10001", "10001", "10011", "01101"],
    'v': ["00000", "00000", "10001", "10001", "10001", "01010", "00100"],
    'w': ["00000", "00000", "10001", "10101", "10101", "10101", "01010"],
    'x': ["00000", "00000", "10001", "01010", "00100", "01010", "10001"],
    'y': ["00000", "00000", "10001", "10001", "10011", "01101", "00100"],
    'z': ["00000", "00000", "11111", "00010", "00100", "01000", "11111"],
    '0': ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    '1': ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    '2': ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    '3': ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    '4': ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    '5': ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    '6': ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    '7': ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    '8': ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    '9': ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ' ': ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ',': ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    ':': ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    ';': ["00000", "01100", "01100", "00000", "01100", "00100", "01000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    '-': ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    '?': ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    '(': ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ')': ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    '%': ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    '$': ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    '/': ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    '&': ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    '+': ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    '=': ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    '"': ["01010", "01010", "00000", "00000", "00000", "00000", "00000"],
    '\u2022': ["00000", "00000", "01110", "01110", "01110", "00000", "00000"],
    '\u00d7': ["00000", "10001", "01010", "00100", "01010", "10001", "00000"],
    '\u2014': ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    '\u2019': ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    '\u2192': ["00000", "00100", "00010", "11111", "00010", "00100", "00000"],
}

BLANK = ["00000"] * 7


def text_width(s, scale):
    return sum((6 if c != ' ' else 6) for c in s) * scale - scale


# -------------------------------------------------------------- canvas ---
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:(yy * self.w + x1) * 3] = bytes(c) * (x1 - x0)

    def frame(self, x, y, w, h, c, t=2):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(-(t // 2), t // 2 + 1):
                for b in range(-(t // 2), t // 2 + 1):
                    self.set(x0 + a, y0 + b, c)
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
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=3):
        import math
        steps = max(24, int(2 * math.pi * r))
        for i in range(steps):
            a = 2 * math.pi * i / steps
            for k in range(-(t // 2), t // 2 + 1):
                self.set(int(cx + (r + k) * math.cos(a)),
                         int(cy + (r + k) * math.sin(a)), c)

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0:
                    self.set(xx, yy, c)

    def ellipse_ring(self, cx, cy, rx, ry, c, t=3):
        import math
        steps = max(32, int(2 * math.pi * max(rx, ry)))
        for i in range(steps):
            a = 2 * math.pi * i / steps
            for k in range(-(t // 2), t // 2 + 1):
                self.set(int(cx + (rx + k) * math.cos(a)),
                         int(cy + (ry + k) * math.sin(a)), c)

    def ellipse_ring_rot(self, cx, cy, rx, ry, ang, c, t=3):
        import math
        steps = max(40, int(2 * math.pi * max(rx, ry)))
        ca, sa = math.cos(ang), math.sin(ang)
        for i in range(steps):
            a = 2 * math.pi * i / steps
            px = rx * math.cos(a)
            py = ry * math.sin(a)
            for k in range(-(t // 2), t // 2 + 1):
                self.set(int(cx + (px + k * 0.3) * ca - py * sa),
                         int(cy + (px + k * 0.3) * sa + py * ca), c)

    def poly(self, pts, c):
        # scanline fill of a simple polygon
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(x, y, c)

    def star(self, cx, cy, r_out, r_in, points, c):
        import math
        pts = []
        for i in range(points * 2):
            r = r_out if i % 2 == 0 else r_in
            a = -math.pi / 2 + i * math.pi / points
            pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
        self.poly(pts, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            g = FONT.get(ch, BLANK)
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == '1':
                        self.rect(cx + col * scale, y + r * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_c(self, cx, y, s, scale, c):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)

    def wrap(self, s, max_w, scale):
        words = s.split(' ')
        lines, cur = [], ''
        for wd in words:
            trial = (cur + ' ' + wd).strip()
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


# ----------------------------------------------------------------- png ---
def write_png(path, cv):
    def chunk(kind, data):
        out = struct.pack('>I', len(data)) + kind + data
        return out + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) +
           chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


# -------------------------------------------------------------- colours ---
PAPER = bytes([253, 246, 227])   # warm paper
CARD = bytes([255, 255, 255])
NAVY = bytes([20, 38, 76])
RED = bytes([214, 38, 61])
BLUE = bytes([38, 110, 190])
SKY = bytes([126, 200, 227])
LIGHTSKY = bytes([186, 228, 245])
YELLOW = bytes([255, 196, 0])
GOLD = bytes([232, 164, 32])
GREEN = bytes([46, 160, 90])
DARKGREEN = bytes([28, 110, 60])
INK = bytes([28, 28, 34])
GREY = bytes([90, 96, 110])
LIGHTGREY = bytes([226, 230, 236])
ORANGE = bytes([240, 120, 30])
FLAME = bytes([255, 140, 40])
SEA = bytes([30, 120, 160])
SAND = bytes([238, 214, 170])
BROWN = bytes([120, 72, 40])
TENNIS = bytes([190, 220, 60])
PURPLE = bytes([110, 70, 170])


# --------------------------------------------------------- illustrations ---
def draw_spain(cv, x, y, w, h):
    """Ballot box in Spanish red-yellow, ballot slip, big check."""
    cv.rect(x, y, w, h, LIGHTSKY)
    # sun
    cv.disc(x + w - 34, y + 30, 18, YELLOW)
    # ballot box
    bx, by, bw, bh = x + w // 2 - 78, y + h - 108, 156, 92
    cv.rect(bx, by, bw, 30, RED)
    cv.rect(bx, by + 30, bw, 31, YELLOW)
    cv.rect(bx, by + 61, bw, 31, RED)
    cv.frame(bx, by, bw, bh, NAVY, 3)
    cv.rect(bx + 58, by - 2, 40, 8, NAVY)  # slot
    # ballot slip going in (bottom edge meets the slot)
    cv.poly([(bx + 52, by - 58), (bx + 104, by - 58), (bx + 104, by + 2),
             (bx + 52, by + 2)], CARD)
    cv.frame(bx + 52, by - 58, 52, 60, NAVY, 2)
    cv.line(bx + 60, by - 44, bx + 96, by - 44, NAVY, 2)
    cv.line(bx + 60, by - 32, bx + 96, by - 32, NAVY, 2)
    cv.line(bx + 60, by - 20, bx + 82, by - 20, NAVY, 2)
    # big green check on the box
    cv.line(bx + 26, by + 52, bx + 52, by + 76, GREEN, 9)
    cv.line(bx + 52, by + 76, bx + 128, by + 12, GREEN, 9)
    # ground
    cv.rect(x, y + h - 16, w, 16, GREEN)


def draw_taiwan(cv, x, y, w, h):
    """Ballot paper with check + atom (nuclear referendum)."""
    cv.rect(x, y, w, h, bytes([224, 240, 255]))
    # atom: nucleus + three tilted orbits
    cx, cy = x + w // 2, y + 46
    import math
    for ang in (0.0, math.pi / 3, -math.pi / 3):
        cv.ellipse_ring_rot(cx, cy, 42, 15, ang, BLUE, 3)
    cv.disc(cx, cy, 12, RED)
    cv.disc(cx - 3, cy - 3, 4, bytes([255, 120, 120]))
    # ballot card below
    bx, by, bw, bh = x + 28, y + h - 66, w - 56, 52
    cv.rect(bx, by, bw, bh, CARD)
    cv.frame(bx, by, bw, bh, NAVY, 3)
    cv.rect(bx + 10, by + 11, 30, 30, CARD)
    cv.frame(bx + 10, by + 11, 30, 30, NAVY, 3)
    cv.line(bx + 14, by + 27, bx + 22, by + 35, GREEN, 5)
    cv.line(bx + 22, by + 35, bx + 36, by + 17, GREEN, 5)
    cv.text(bx + 52, by + 17, "62% YES", 2, NAVY)


def draw_afghanistan(cv, x, y, w, h):
    """Schoolhouse under a blast star, somber but clear."""
    cv.rect(x, y, w, h, bytes([255, 232, 200]))
    # school building
    sx, sy, sw, sh = x + w // 2 - 84, y + h - 96, 168, 80
    cv.rect(sx, sy, sw, sh, bytes([245, 200, 140]))
    cv.frame(sx, sy, sw, sh, BROWN, 3)
    cv.poly([(sx - 12, sy), (sx + sw // 2, sy - 34), (sx + sw + 12, sy)],
            RED)
    cv.rect(sx + 14, sy + 16, 26, 26, SKY)
    cv.frame(sx + 14, sy + 16, 26, 26, NAVY, 2)
    cv.rect(sx + sw - 40, sy + 16, 26, 26, SKY)
    cv.frame(sx + sw - 40, sy + 16, 26, 26, NAVY, 2)
    cv.rect(sx + sw // 2 - 14, sy + 40, 28, 40, BROWN)
    cv.frame(sx + sw // 2 - 14, sy + 40, 28, 40, NAVY, 2)
    # small flag on roof
    cv.line(sx + sw // 2, sy - 34, sx + sw // 2, sy - 58, NAVY, 2)
    cv.poly([(sx + sw // 2, sy - 58), (sx + sw // 2 + 26, sy - 52),
             (sx + sw // 2, sy - 46)], GREEN)
    cv.rect(x, y + h - 16, w, 16, SAND)
    # blast star, top-left corner, drawn last so it stays visible
    cv.star(x + 48, y + 40, 32, 13, 8, ORANGE)
    cv.star(x + 48, y + 40, 19, 8, 8, YELLOW)


def draw_hormuz(cv, x, y, w, h):
    """Oil tanker on a strait, sea mines, flames."""
    cv.rect(x, y, w, h, LIGHTSKY)
    # sun haze
    cv.disc(x + 40, y + 28, 16, YELLOW)
    # sea
    cv.rect(x, y + h - 64, w, 64, SEA)
    cv.line(x + 8, y + h - 52, x + w - 8, y + h - 52, CARD, 2)
    cv.line(x + 20, y + h - 40, x + w - 30, y + h - 40, CARD, 2)
    # tanker hull
    hx, hy = x + 30, y + h - 96
    cv.poly([(hx, hy + 34), (hx + 200, hy + 34), (hx + 186, hy + 62),
             (hx + 14, hy + 62)], RED)
    cv.rect(hx + 20, hy, 34, 34, CARD)
    cv.rect(hx + 60, hy + 8, 120, 26, YELLOW)
    cv.frame(hx + 60, hy + 8, 120, 26, NAVY, 2)
    cv.line(hx + 26, hy - 22, hx + 26, hy, NAVY, 3)
    # mine (spiky ball)
    mx, my = x + w - 62, y + h - 78
    cv.disc(mx, my, 14, INK)
    for dx, dy in [(0, -20), (0, 20), (-20, 0), (20, 0),
                   (-14, -14), (14, -14), (-14, 14), (14, 14)]:
        cv.line(mx, my, mx + dx, my + dy, INK, 3)
    # flames above tanker
    fx, fy = hx + 110, hy - 6
    cv.poly([(fx - 22, fy), (fx - 8, fy - 26), (fx + 2, fy - 8),
             (fx + 12, fy - 30), (fx + 24, fy)], FLAME)
    cv.poly([(fx - 10, fy), (fx, fy - 14), (fx + 10, fy)], YELLOW)


def draw_quake(cv, x, y, w, h):
    """City skyline, cracked ground, seismograph zigzag."""
    cv.rect(x, y, w, h, bytes([255, 226, 178]))
    # seismograph strip at the very top
    sy = y + 16
    cv.rect(x + 14, sy - 6, w - 28, 26, CARD)
    cv.frame(x + 14, sy - 6, w - 28, 26, NAVY, 2)
    zx = [x + 20, x + 70, x + 110, x + 130, x + 170, x + 200, x + 230,
          x + 260, x + w - 20]
    zy = [sy + 7, sy + 7, sy + 7, sy - 2, sy + 16, sy - 2, sy + 7, sy + 7,
          sy + 7]
    for a, b in zip(zip(zx, zy), zip(zx[1:], zy[1:])):
        cv.line(a[0], a[1], b[0], b[1], RED, 3)
    # skyline below the strip
    base = y + h - 40
    heights = [36, 52, 32, 48, 40, 52, 34]
    bw = w // 7
    for i, hh in enumerate(heights):
        bx = x + i * bw + 4
        cv.rect(bx, base - hh, bw - 8, hh, NAVY if i % 2 else BLUE)
        for wy in range(base - hh + 8, base - 8, 14):
            for wx in (bx + 6, bx + bw - 16):
                cv.rect(wx, wy, 6, 8, YELLOW)
    # cracked ground
    cv.rect(x, base, w, 40, SAND)
    pts = [(x + 10, base + 4), (x + 60, base + 14), (x + 110, base + 6),
           (x + 170, base + 22), (x + 230, base + 10), (x + w - 10, base + 18)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], INK, 3)


def draw_davis(cv, x, y, w, h):
    """Tennis ball, racket, gold trophy."""
    cv.rect(x, y, w, h, bytes([214, 240, 190]))
    # court lines
    cv.rect(x, y + h - 22, w, 22, GREEN)
    cv.line(x, y + h - 22, x + w, y + h - 22, CARD, 3)
    # trophy
    tx, ty = x + 34, y + 18
    cv.poly([(tx, ty), (tx + 44, ty), (tx + 38, ty + 34),
             (tx + 6, ty + 34)], GOLD)
    cv.rect(tx + 16, ty + 34, 12, 12, GOLD)
    cv.rect(tx + 6, ty + 46, 32, 8, GOLD)
    cv.line(tx - 2, ty + 4, tx - 14, ty + 20, GOLD, 4)
    cv.line(tx + 46, ty + 4, tx + 58, ty + 20, GOLD, 4)
    # tennis ball
    bx, by = x + w - 72, y + 58
    cv.disc(bx, by, 44, TENNIS)
    cv.ring(bx, by, 44, CARD, 4)
    cv.line(bx - 30, by - 32, bx - 8, by + 38, CARD, 4)
    cv.line(bx + 30, by - 32, bx + 8, by + 38, CARD, 4)
    # racket
    rx, ry = x + w // 2 - 10, y + h - 92
    cv.ellipse_ring(rx, ry, 30, 38, NAVY, 4)
    for i in range(-2, 3):
        cv.line(rx - 24, ry + i * 12, rx + 24, ry + i * 12, NAVY, 1)
        cv.line(rx + i * 10, ry - 32, rx + i * 10, ry + 32, NAVY, 1)
    cv.line(rx, ry + 38, rx + 6, ry + 66, NAVY, 5)


def draw_macys(cv, x, y, w, h):
    """Big parade balloon, confetti, city street."""
    cv.rect(x, y, w, h, bytes([200, 225, 255]))
    # buildings
    cv.rect(x + 8, y + h - 96, 34, 96, NAVY)
    cv.rect(x + w - 42, y + h - 110, 34, 110, BLUE)
    for wy in range(y + h - 88, y + h - 8, 16):
        cv.rect(x + 16, wy, 8, 10, YELLOW)
        cv.rect(x + w - 34, wy, 8, 10, YELLOW)
    # balloon: big round character balloon
    bx, by = x + w // 2, y + 62
    cv.ellipse(bx, by, 62, 52, RED)
    cv.ellipse(bx - 36, by - 30, 12, 9, bytes([255, 120, 120]))
    cv.disc(bx - 22, by - 8, 5, INK)
    cv.disc(bx + 18, by - 8, 5, INK)
    cv.line(bx - 12, by + 16, bx + 12, by + 16, INK, 3)
    # strings
    cv.line(bx - 30, by + 48, bx - 44, y + h - 30, NAVY, 2)
    cv.line(bx + 30, by + 48, bx + 44, y + h - 30, NAVY, 2)
    # confetti (kept inside the illustration box)
    cols = [RED, YELLOW, GREEN, BLUE, ORANGE, PURPLE]
    for i, (cx, cy) in enumerate([(x + 20, y + 30), (x + 60, y + 110),
                                  (x + w - 30, y + 40), (x + w - 70, y + 118),
                                  (x + 30, y + 118), (x + w - 26, y + 90),
                                  (x + 96, y + 26), (x + w - 110, y + 24)]):
        cv.rect(cx, cy, 9, 5, cols[i % len(cols)])
    # street
    cv.rect(x, y + h - 22, w, 22, GREY)
    cv.rect(x + 10, y + h - 12, 26, 4, YELLOW)
    cv.rect(x + w // 2 - 13, y + h - 12, 26, 4, YELLOW)
    cv.rect(x + w - 36, y + h - 12, 26, 4, YELLOW)


# -------------------------------------------------------------- layout ---
def story_card(cv, x, y, w, h, kicker, headline, sub, draw_fn, kc=RED):
    cv.rect(x, y, w, h, CARD)
    cv.frame(x, y, w, h, NAVY, 2)
    draw_fn(cv, x + 2, y + 2, w - 4, 132)
    cv.rect(x + 2, y + 134, w - 4, 3, kc)
    cv.text(x + 12, y + 146, kicker, 2, kc)
    lines = cv.wrap(headline, w - 24, 3)
    yy = y + 168
    for ln in lines[:2]:
        cv.text(x + 12, yy, ln, 3, INK)
        yy += 24
    subs = cv.wrap(sub, w - 24, 2)
    yy += 2
    for ln in subs[:2]:
        cv.text(x + 12, yy, ln, 2, GREY)
        yy += 17


def build():
    cv = Canvas(W, H, PAPER)

    # ---- masthead ------------------------------------------------------
    cv.rect(0, 0, W, 122, NAVY)
    cv.rect(0, 122, W, 5, RED)
    cv.text_c(W // 2, 12, "THE WORLD TODAY", 3, YELLOW)
    cv.text_c(W // 2, 40, "SUNDAY, 29 NOVEMBER 2026", 5, CARD)
    cv.text_c(W // 2, 92, "THE DAY'S NEWS IN ONE PAGE", 2, SKY)

    # ---- lead story: Spain votes ---------------------------------------
    lx, ly, lw, lh = 24, 138, 976, 296
    cv.rect(lx, ly, lw, lh, CARD)
    cv.frame(lx, ly, lw, lh, NAVY, 3)
    draw_spain(cv, lx + 3, ly + 3, 372, lh - 6)
    tx = lx + 392
    cv.text(tx, ly + 22, "LEAD STORY  \u2022  SPAIN", 2, RED)
    head = cv.wrap("SPAIN VOTES IN SNAP ELECTION", lw - 392 - 24, 4)
    yy = ly + 52
    for ln in head:
        cv.text(tx, yy, ln, 4, INK)
        yy += 34
    sub = cv.wrap("Conservatives lead the polls, but need far-right "
                  "Vox for a 176-seat majority in Congress.",
                  lw - 392 - 24, 2)
    yy += 8
    for ln in sub:
        cv.text(tx, yy, ln, 2, GREY)
        yy += 17
    yy += 10
    cv.rect(tx, yy, lw - 392 - 24, 3, LIGHTGREY)
    yy += 12
    facts = cv.wrap("38.7 million voters  \u2022  Polls 09:00-20:00  "
                    "\u2022  Result due tonight", lw - 392 - 24, 2)
    for ln in facts:
        cv.text(tx, yy, ln, 2, NAVY)
        yy += 17

    # ---- grid of six stories -------------------------------------------
    gx, gy = 24, 446
    cw, chh, gap = 320, 262, 8
    stories = [
        ("TAIWAN", "KMT WINS TAIWAN LOCALS",
         "Nuclear power wins referendum: 62% vote yes.",
         draw_taiwan, BLUE),
        ("AFGHANISTAN", "BLAST BESIDE SCHOOL KILLS 10",
         "110 hurt in Kunar, most of them children.",
         draw_afghanistan, ORANGE),
        ("STRAIT OF HORMUZ", "TWO MORE TANKERS HIT MINES",
         "Blasts and fires near Khasab port.",
         draw_hormuz, SEA),
        ("CALIFORNIA", "MAGNITUDE 5.0 SHAKES L.A.",
         "Quake off Manhattan Beach; no major damage.",
         draw_quake, RED),
        ("DAVIS CUP", "SPAIN REACHES THE FINAL",
         "Alcaraz leads a 2-0 win over Great Britain.",
         draw_davis, GREEN),
        ("NEW YORK", "100TH MACY'S PARADE STEPS OFF",
         "A day late after a first-ever storm delay.",
         draw_macys, PURPLE),
    ]
    for i, (kicker, head, sub, fn, kc) in enumerate(stories):
        cx = gx + (i % 3) * (cw + gap)
        cy = gy + (i // 3) * (chh + gap)
        story_card(cv, cx, cy, cw, chh, kicker, head, sub, fn, kc)

    # ---- footer ---------------------------------------------------------
    fy = 986
    cv.rect(0, fy, W, H - fy, NAVY)
    cv.text_c(W // 2, fy + 12, "WORLD NEWS  \u2022  SUNDAY 29 NOVEMBER 2026  "
              "\u2022  SEVEN STORIES, ONE PAGE", 2, CARD)
    return cv


def main():
    cv = build()
    paths = ["entry.png"]
    if os.path.isdir("/output"):
        paths.append("/output/entry.png")
    for p in paths:
        n = write_png(p, cv)
        print(f"wrote {p}: {n} bytes, {cv.w}x{cv.h}")


if __name__ == "__main__":
    main()
