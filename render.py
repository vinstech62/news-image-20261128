#!/usr/bin/env python3
"""Draw a one-page newspaper front page summing up 28 November 2026.

Pure Python 3 standard library. Deterministic: no clock, no randomness,
fixed zlib level, fixed filter choice. Renders 1024x1024 RGB and writes
entry.png next to this file (or to $PNG_OUT when set).
"""

import os
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (246, 241, 227)
INK = (20, 20, 20)
NAVY = (27, 58, 92)
RED = (163, 31, 31)
GREY = (110, 110, 105)
LIGHT_BLUE = (178, 205, 224)
TAN = (214, 196, 160)
ORANGE = (232, 116, 30)
YELLOW = (244, 196, 66)
WHITE = (255, 255, 255)
GREEN = (46, 110, 62)
TEAL = (24, 96, 96)

# ---------------------------------------------------------------- font ----
# A 5x7 bitmap font, written for this entry. Each glyph is 7 rows of 5 bits.
# Only capitals, digits and common punctuation; draw_text uppercases input.
F = {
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
    'W': ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    'X': ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    'Z': ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    '0': ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    '1': ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    '2': ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    '3': ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    '4': ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    '5': ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    '6': ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
    '7': ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    '8': ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    '9': ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    ' ': ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ',': ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    ':': ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    ';': ["00000", "01100", "01100", "00000", "01100", "00100", "01000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    '-': ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    '(': ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ')': ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    '$': ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    '%': ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    '+': ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    '/': ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    '&': ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    '?': ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    '"': ["01010", "01010", "00000", "00000", "00000", "00000", "00000"],
    '*': ["00000", "00100", "10101", "01110", "10101", "00100", "00000"],
    '=': ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    '<': ["00010", "00100", "01000", "10000", "01000", "00100", "00010"],
    '>': ["01000", "00100", "00010", "00001", "00010", "00100", "01000"],
}
# Characters outside the font map to these shapes.
FALLBACK = {'\u2014': '-', '\u2013': '-', '\u2019': "'", '\u201c': '"',
            '\u201d': '"', '\u2022': '*', '\u00b7': '*', '\u00e9': 'E',
            '\u20ac': 'E'}


def glyph(ch):
    if ch in F:
        return F[ch]
    return F[FALLBACK.get(ch, ' ')]


def text_width(text, scale):
    return sum(6 * scale for _ in text.upper()) - scale


# -------------------------------------------------------------- canvas ----
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            base = (yy * self.w + x) * 3
            for xx in range(w):
                i = base + xx * 3
                if 0 <= x + xx < self.w and 0 <= yy < self.h:
                    self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x0, x1, y, c, t=1):
        for yy in range(y, y + t):
            for x in range(x0, x1 + 1):
                self.set(x, yy, c)

    def vline(self, x, y0, y1, c, t=1):
        for xx in range(x, x + t):
            for y in range(y0, y1 + 1):
                self.set(xx, y, c)

    def frame(self, x, y, w, h, c, t=2):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, c)
                elif r * r - 2 * r <= d2 <= r * r:
                    self.set(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        # Fill by scanline: sort vertices by y, walk edges.
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        if ay == cy:
            return
        def edge_x(xa, ya, xb, yb, y):
            if ya == yb:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(ay, cy + 1):
            if y < by:
                xa = edge_x(ax, ay, bx, by, y)
                xb = edge_x(ax, ay, cx, cy, y)
            else:
                xa = edge_x(bx, by, cx, cy, y)
                xb = edge_x(ax, ay, cx, cy, y)
            lo, hi = (xa, xb) if xa <= xb else (xb, xa)
            for x in range(int(lo), int(hi) + 1):
                self.set(x, y, c)

    def burst(self, cx, cy, r1, r2, spikes, c):
        # Starburst: alternating outer/inner points joined as triangles.
        import math
        pts = []
        for i in range(spikes * 2):
            r = r1 if i % 2 == 0 else r2
            a = math.pi * i / spikes - math.pi / 2
            pts.append((cx + int(r * math.cos(a)), cy + int(r * math.sin(a))))
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            self.triangle(cx, cy, x0, y0, x1, y1, c)


# ---------------------------------------------------------------- text ----
def draw_char(cv, x, y, ch, scale, color):
    g = glyph(ch)
    for r in range(7):
        row = g[r]
        for col in range(5):
            if row[col] == '1':
                cv.rect(x + col * scale, y + r * scale, scale, scale, color)


def draw_text(cv, x, y, text, scale, color):
    text = text.upper()
    cx = x
    for ch in text:
        draw_char(cv, cx, y, ch, scale, color)
        cx += 6 * scale
    return cx


def draw_centered(cv, cx, y, text, scale, color):
    w = text_width(text, scale)
    draw_text(cv, cx - w // 2, y, text, scale, color)


def wrap_lines(text, scale, max_width):
    words = text.upper().split(' ')
    lines = []
    cur = ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, text, scale, color, max_width, leading=None):
    if leading is None:
        leading = 9 * scale
    for line in wrap_lines(text, scale, max_width):
        draw_text(cv, x, y, line, scale, color)
        y += leading
    return y


# ----------------------------------------------------------------- png ----
def chunk(tag, data):
    return struct.pack('>I', len(data)) + tag + data + struct.pack(
        '>I', zlib.crc32(tag + data) & 0xFFFFFFFF)


def write_png(cv, path):
    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: None
        raw += cv.px[y * stride:(y + 1) * stride]
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
           + chunk(b'IDAT', zlib.compress(bytes(raw), 9))
           + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


# -------------------------------------------------------------- scenes ----
def draw_school_scene(cv, x, y, w, h):
    """School building, mountains behind, blast burst beside it."""
    cv.rect(x, y, w, h, LIGHT_BLUE)
    # Mountains.
    cv.triangle(x, y + h - 40, x + 90, y + 18, x + 180, y + h - 40, (120, 138, 150))
    cv.triangle(x + 130, y + h - 40, x + 250, y + 6, x + 360, y + h - 40, (96, 116, 130))
    cv.triangle(x + 250, y + 6, x + 268, y + 30, x + 232, y + 30, WHITE)
    # Ground.
    cv.rect(x, y + h - 40, w, 40, TAN)
    cv.hline(x, x + w - 1, y + h - 40, (150, 128, 92), 2)
    # School: white walls, brown roof, windows, door, flag.
    sx, sy = x + 190, y + h - 108
    cv.triangle(sx - 8, sy, sx + 62, sy, sx + 27, sy - 26, (122, 74, 44))
    cv.rect(sx, sy, 55, 68, WHITE)
    cv.frame(sx, sy, 55, 68, INK, 2)
    for wx in (sx + 8, sx + 24, sx + 40):
        cv.rect(wx, sy + 12, 8, 10, NAVY)
    cv.rect(sx + 22, sy + 44, 12, 24, (122, 74, 44))
    cv.vline(sx + 62, sy - 26, sy - 58, INK, 2)
    cv.triangle(sx + 62, sy - 58, sx + 84, sy - 50, sx + 62, sy - 42, RED)
    # Blast burst beside the school, with smoke.
    bx, by = x + 108, y + h - 78
    cv.circle(bx - 26, by - 30, 16, (170, 170, 165))
    cv.circle(bx - 8, by - 42, 20, (190, 190, 185))
    cv.circle(bx + 12, by - 34, 14, (170, 170, 165))
    cv.burst(bx, by, 44, 20, 10, ORANGE)
    cv.burst(bx, by, 30, 14, 10, YELLOW)
    cv.burst(bx, by, 16, 8, 8, WHITE)
    # Debris dots.
    for dx, dy in ((-52, -8), (-38, 12), (30, -52), (48, -30), (58, 4)):
        cv.circle(bx + dx, by + dy, 3, INK)


# -------------------------------------------------------------- layout ----
STORIES = [
    ('UKRAINE', NAVY,
     'RUSSIA: 1,246',
     'DRONES DOWNED',
     'Moscow said it shot down 1,246 Ukrainian drones. Kyiv said Russia '
     'launched 162 drones, and its drones sank the warship Merkury.'),
    ('GULF', RED,
     'RIYADH MISSILE',
     'INTERCEPTED',
     'Saudi air defences intercepted a Houthi cruise missile aimed at '
     'Riyadh. The US disabled the ship Pacific Archer in the Gulf of Oman.'),
    ('GAZA', (90, 30, 30),
     'TWO MSF STAFF',
     'KILLED IN GAZA',
     'An Israeli strike killed two Medecins Sans Frontieres staff in Gaza '
     'City, the aid group said.'),
    ('AUSTRALIA', GREEN,
     'CONSERVATIVES',
     'SWEEP VICTORIA',
     'Conservatives won a landslide in the Victoria state election, ending '
     '12 years of Labor rule.'),
    ('TAIWAN', TEAL,
     'TAIWAN VOTES',
     'CHINA CIRCLES',
     'Taiwan voted in local elections and a nuclear referendum as China sent '
     '33 warplanes and 8 warships around the island.'),
    ('MARKETS', (120, 80, 10),
     'BLACK FRIDAY',
     '$13.1BN ONLINE',
     'US online Black Friday spending hit $13.1 billion, up 11 percent on '
     'last year.'),
]


def draw_story(cv, x, y, w, h, kicker, color, head1, head2, body):
    cv.frame(x, y, w, h, INK, 2)
    cv.rect(x + 2, y + 2, w - 4, 26, color)
    draw_text(cv, x + 10, y + 8, kicker, 2, WHITE)
    draw_text(cv, x + 10, y + 38, head1, 3, INK)
    draw_text(cv, x + 10, y + 64, head2, 3, INK)
    cv.hline(x + 10, x + w - 11, y + 96, color, 3)
    draw_para(cv, x + 10, y + 106, body, 2, INK, w - 20, leading=15)


def build():
    cv = Canvas(W, H, PAPER)
    cv.frame(12, 12, W - 24, H - 24, INK, 4)
    # Masthead.
    draw_centered(cv, W // 2, 30, 'THE WORLD IN ONE DAY', 5, INK)
    cv.hline(40, W - 41, 108, INK, 3)
    draw_centered(cv, W // 2, 120, "ONE DAY  *  ONE PAGE  *  THE WORLD'S NEWS", 2, GREY)
    # Date bar.
    cv.rect(24, 146, W - 48, 40, NAVY)
    draw_centered(cv, W // 2, 156, 'SATURDAY 28 NOVEMBER 2026', 4, WHITE)
    # Lead story.
    cv.frame(24, 198, W - 48, 272, INK, 3)
    draw_text(cv, 40, 210, 'LEAD STORY  *  AFGHANISTAN', 2, RED)
    draw_text(cv, 40, 238, 'BLAST BESIDE SCHOOL', 4, INK)
    draw_text(cv, 40, 270, 'KILLS PUPILS IN', 4, INK)
    draw_text(cv, 40, 302, 'AFGHANISTAN', 4, INK)
    cv.hline(40, 584, 336, RED, 4)
    draw_para(cv, 40, 352,
              'A blast beside a school in Asadabad, in Kunar province, killed '
              '7 to 10 students and wounded about 100 people, officials said.',
              2, INK, 548, leading=18)
    # Key figures under the deck.
    stats = [('7-10', 'KILLED'), ('100', 'WOUNDED'),
             ('KUNAR', 'PROVINCE')]
    for i, (num, label) in enumerate(stats):
        sx = 40 + i * 182
        cv.frame(sx, 416, 170, 44, INK, 2)
        draw_centered(cv, sx + 85, 422, num, 3, RED)
        draw_centered(cv, sx + 85, 444, label, 2, INK)
    draw_school_scene(cv, 620, 210, 364, 236)
    draw_text(cv, 620, 450, 'ASADABAD, KUNAR PROVINCE', 2, GREY)
    # Story grid: 3 columns x 2 rows.
    gx, gy = 24, 482
    cw, chh, gap = 317, 202, 13
    for i, s in enumerate(STORIES):
        col, row = i % 3, i // 3
        draw_story(cv, gx + col * (cw + gap), gy + row * (chh + gap),
                   cw, chh, *s)
    # Also-today strip.
    ty = 908
    cv.frame(24, ty, W - 48, 60, INK, 2)
    draw_text(cv, 40, ty + 8, 'ALSO TODAY:', 2, RED)
    draw_para(cv, 40, ty + 28,
              'Spain votes Sunday, conservatives ahead in polls. Germany passes '
              'a record EUR 556bn budget. Kenya cult leader guilty over 123 '
              'deaths. Myanmar strikes kill dozens. Peru helicopter crash kills 8.',
              2, INK, W - 96, leading=17)
    # Footer.
    draw_centered(cv, W // 2, 982, 'SOURCES: AP  *  REUTERS  *  ALL EVENTS REPORTED 28 NOVEMBER 2026', 2, GREY)
    return cv


def main():
    out = os.environ.get('PNG_OUT', os.path.join(
        os.path.dirname(os.path.abspath(__file__)), 'entry.png'))
    cv = build()
    n = write_png(cv, out)
    print('wrote %s (%d bytes, %dx%d)' % (out, n, W, H))


if __name__ == '__main__':
    main()
