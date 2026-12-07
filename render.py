#!/usr/bin/env python3
"""Render the news image for news-image-20261207 v1.

Pure-stdlib Python: hand-rolled PNG encoder, a 5x7 bitmap font defined
below, and simple vector drawing. No PIL, no network, deterministic.
Run: python3 render.py  -> writes entry.png next to this file.
"""
import struct
import zlib

W, H = 1024, 1024

PAPER = (250, 246, 238)
INK = (28, 28, 28)
RED = (178, 34, 34)
DARKRED = (128, 20, 20)
GREY = (110, 108, 100)
LIGHT = (232, 226, 214)
CARD = (255, 253, 247)
BLUE = (38, 84, 124)
GOLD = (176, 132, 40)
TEAL = (24, 110, 104)
GREEN = (46, 110, 58)

# ---------------------------------------------------------------- font
# Each glyph: 7 rows of 5 bits, written as strings of 0/1.
FONT = {}
def _g(ch, rows):
    FONT[ch] = rows

_g('A', ("01110", "10001", "10001", "11111", "10001", "10001", "10001"))
_g('B', ("11110", "10001", "10001", "11110", "10001", "10001", "11110"))
_g('C', ("01110", "10001", "10000", "10000", "10000", "10001", "01110"))
_g('D', ("11110", "10001", "10001", "10001", "10001", "10001", "11110"))
_g('E', ("11111", "10000", "10000", "11110", "10000", "10000", "11111"))
_g('F', ("11111", "10000", "10000", "11110", "10000", "10000", "10000"))
_g('G', ("01110", "10001", "10000", "10111", "10001", "10001", "01111"))
_g('H', ("10001", "10001", "10001", "11111", "10001", "10001", "10001"))
_g('I', ("01110", "00100", "00100", "00100", "00100", "00100", "01110"))
_g('J', ("00111", "00010", "00010", "00010", "00010", "10010", "01100"))
_g('K', ("10001", "10010", "10100", "11000", "10100", "10010", "10001"))
_g('L', ("10000", "10000", "10000", "10000", "10000", "10000", "11111"))
_g('M', ("10001", "11011", "10101", "10101", "10001", "10001", "10001"))
_g('N', ("10001", "11001", "10101", "10011", "10001", "10001", "10001"))
_g('O', ("01110", "10001", "10001", "10001", "10001", "10001", "01110"))
_g('P', ("11110", "10001", "10001", "11110", "10000", "10000", "10000"))
_g('Q', ("01110", "10001", "10001", "10001", "10101", "10010", "01101"))
_g('R', ("11110", "10001", "10001", "11110", "10100", "10010", "10001"))
_g('S', ("01111", "10000", "10000", "01110", "00001", "00001", "11110"))
_g('T', ("11111", "00100", "00100", "00100", "00100", "00100", "00100"))
_g('U', ("10001", "10001", "10001", "10001", "10001", "10001", "01110"))
_g('V', ("10001", "10001", "10001", "10001", "10001", "01010", "00100"))
_g('W', ("10001", "10001", "10001", "10101", "10101", "11011", "10001"))
_g('X', ("10001", "10001", "01010", "00100", "01010", "10001", "10001"))
_g('Y', ("10001", "10001", "01010", "00100", "00100", "00100", "00100"))
_g('Z', ("11111", "00001", "00010", "00100", "01000", "10000", "11111"))

_g('a', ("00000", "00000", "01110", "00001", "01111", "10001", "01111"))
_g('b', ("10000", "10000", "11110", "10001", "10001", "10001", "11110"))
_g('c', ("00000", "00000", "01110", "10000", "10000", "10001", "01110"))
_g('d', ("00001", "00001", "01111", "10001", "10001", "10001", "01111"))
_g('e', ("00000", "00000", "01110", "10001", "11111", "10000", "01110"))
_g('f', ("00110", "01001", "01000", "11110", "01000", "01000", "01000"))
_g('g', ("00000", "01111", "10001", "10001", "01111", "00001", "01110"))
_g('h', ("10000", "10000", "11110", "10001", "10001", "10001", "10001"))
_g('i', ("00100", "00000", "01100", "00100", "00100", "00100", "01110"))
_g('j', ("00010", "00000", "00110", "00010", "00010", "10010", "01100"))
_g('k', ("10000", "10000", "10010", "10100", "11000", "10100", "10010"))
_g('l', ("01100", "00100", "00100", "00100", "00100", "00100", "01110"))
_g('m', ("00000", "00000", "11010", "10101", "10101", "10101", "10101"))
_g('n', ("00000", "00000", "11110", "10001", "10001", "10001", "10001"))
_g('o', ("00000", "00000", "01110", "10001", "10001", "10001", "01110"))
_g('p', ("00000", "00000", "11110", "10001", "10001", "11110", "10000"))
_g('q', ("00000", "00000", "01111", "10001", "10001", "01111", "00001"))
_g('r', ("00000", "00000", "10110", "11001", "10000", "10000", "10000"))
_g('s', ("00000", "00000", "01111", "10000", "01110", "00001", "11110"))
_g('t', ("01000", "01000", "11110", "01000", "01000", "01001", "00110"))
_g('u', ("00000", "00000", "10001", "10001", "10001", "10011", "01101"))
_g('v', ("00000", "00000", "10001", "10001", "10001", "01010", "00100"))
_g('w', ("00000", "00000", "10001", "10101", "10101", "10101", "01010"))
_g('x', ("00000", "00000", "10001", "01010", "00100", "01010", "10001"))
_g('y', ("00000", "00000", "10001", "10001", "01111", "00001", "01110"))
_g('z', ("00000", "00000", "11111", "00010", "00100", "01000", "11111"))

_g('0', ("01110", "10001", "10011", "10101", "11001", "10001", "01110"))
_g('1', ("00100", "01100", "00100", "00100", "00100", "00100", "01110"))
_g('2', ("01110", "10001", "00001", "00110", "01000", "10000", "11111"))
_g('3', ("11110", "00001", "00001", "01110", "00001", "00001", "11110"))
_g('4', ("00010", "00110", "01010", "10010", "11111", "00010", "00010"))
_g('5', ("11111", "10000", "11110", "00001", "00001", "10001", "01110"))
_g('6', ("01110", "10000", "10000", "11110", "10001", "10001", "01110"))
_g('7', ("11111", "00001", "00010", "00100", "01000", "01000", "01000"))
_g('8', ("01110", "10001", "10001", "01110", "10001", "10001", "01110"))
_g('9', ("01110", "10001", "10001", "01111", "00001", "00001", "01110"))

_g(' ', ("00000", "00000", "00000", "00000", "00000", "00000", "00000"))
_g('.', ("00000", "00000", "00000", "00000", "00000", "01100", "01100"))
_g(',', ("00000", "00000", "00000", "00000", "01100", "00100", "01000"))
_g(':', ("00000", "01100", "01100", "00000", "01100", "01100", "00000"))
_g(';', ("00000", "01100", "01100", "00000", "01100", "00100", "01000"))
_g('!', ("00100", "00100", "00100", "00100", "00100", "00000", "00100"))
_g('?', ("01110", "10001", "00001", "00010", "00100", "00000", "00100"))
_g('-', ("00000", "00000", "00000", "01110", "00000", "00000", "00000"))
_g('\u2013', ("00000", "00000", "00000", "11111", "00000", "00000", "00000"))
_g('\u2014', ("00000", "00000", "00000", "11111", "00000", "00000", "00000"))
_g("'", ("00100", "00100", "01000", "00000", "00000", "00000", "00000"))
_g('\u2019', ("00100", "00100", "01000", "00000", "00000", "00000", "00000"))
_g('"', ("01010", "01010", "01010", "00000", "00000", "00000", "00000"))
_g('(', ("00010", "00100", "01000", "01000", "01000", "00100", "00010"))
_g(')', ("01000", "00100", "00010", "00010", "00010", "00100", "01000"))
_g('/', ("00001", "00010", "00010", "00100", "01000", "01000", "10000"))
_g('%', ("11001", "11010", "00010", "00100", "01000", "01011", "10011"))
_g('$', ("00100", "01111", "10100", "01110", "00101", "11110", "00100"))
_g('&', ("01100", "10010", "10100", "01000", "10101", "10010", "01101"))
_g('+', ("00000", "00100", "00100", "11111", "00100", "00100", "00000"))
_g('=', ("00000", "00000", "11111", "00000", "11111", "00000", "00000"))
_g('*', ("00000", "10101", "01110", "11111", "01110", "10101", "00000"))
_g('#', ("01010", "01010", "11111", "01010", "11111", "01010", "01010"))
_g('@', ("01110", "10001", "10111", "10101", "10110", "10000", "01110"))
_g('_', ("00000", "00000", "00000", "00000", "00000", "00000", "11111"))
_g('<', ("00010", "00100", "01000", "10000", "01000", "00100", "00010"))
_g('>', ("01000", "00100", "00010", "00001", "00010", "00100", "01000"))
_g('[', ("01110", "01000", "01000", "01000", "01000", "01000", "01110"))
_g(']', ("01110", "00010", "00010", "00010", "00010", "00010", "01110"))
_g('\u2022', ("00000", "00000", "01100", "01100", "01100", "00000", "00000"))
_g('\u00d7', ("00000", "10001", "01010", "00100", "01010", "10001", "00000"))
_g('\u00a3', ("00110", "01001", "01000", "11100", "01000", "01001", "11110"))
_g('\u20ac', ("01110", "10001", "11110", "10000", "11110", "10001", "01110"))
_g('\u00b0', ("01100", "10010", "10010", "01100", "00000", "00000", "00000"))
_g('\u201c', ("01010", "01010", "00100", "00000", "00000", "00000", "00000"))
_g('\u201d', ("01010", "01010", "00100", "00000", "00000", "00000", "00000"))

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c):
        self.fill_rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill_rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        if fill:
            for dy in range(-r, r + 1):
                dx = int((r * r - dy * dy) ** 0.5)
                self.hline(cx - dx, cy + dy, 2 * dx + 1, c)
        else:
            for a in range(360):
                import math
                self.set(cx + int(r * math.cos(math.radians(a))),
                         cy + int(r * math.sin(math.radians(a))), c)

    def triangle(self, pts, c):
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for y in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= y < max(ay, by) or y == ymax and y == max(ay, by):
                    t = (y - ay) / (by - ay)
                    xs.append(ax + t * (bx - ax))
            if len(xs) >= 2:
                xa, xb = int(min(xs)), int(max(xs))
                self.hline(xa, y, xb - xa + 1, c)

    # ------------------------------------------------------------ text
    def glyph(self, ch, x, y, scale, c):
        rows = FONT.get(ch)
        if rows is None:
            return
        for r, row in enumerate(rows):
            for col, bit in enumerate(row):
                if bit == '1':
                    self.fill_rect(x + col * scale, y + r * scale,
                                   scale, scale, c)

    def text(self, s, x, y, scale, c):
        cx = x
        for ch in s:
            self.glyph(ch, cx, y, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_center(self, s, cx, y, scale, c):
        self.text(s, cx - self.text_w(s, scale) // 2, y, scale, c)

    def para(self, s, x, y, max_w, scale, c, lh=None):
        """Word-wrap paragraph; returns y after the last line."""
        lh = lh or (7 * scale + 4)
        words, lines, cur = s.split(' '), [], ''
        for wd in words:
            trial = (cur + ' ' + wd).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        for ln in lines:
            self.text(ln, x, y, scale, c)
            y += lh
        return y


def wrap_lines(s, max_chars):
    words, lines, cur = s.split(' '), [], ''
    for wd in words:
        trial = (cur + ' ' + wd).strip()
        if len(trial) <= max_chars or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- PNG
def _chunk(kind, data):
    out = struct.pack('>I', len(data)) + kind + data
    out += struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def save_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    data = b'\x89PNG\r\n\x1a\n'
    data += _chunk(b'IHDR', struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0))
    data += _chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    data += _chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(data)

# ---------------------------------------------------------------- icons
def draw_icon(cv, kind, x, y, s, c):
    """Simple pictogram inside a square of side s at (x, y)."""
    u = s / 40.0  # unit

    def R(dx, dy, w, h):
        cv.fill_rect(int(x + dx * u), int(y + dy * u),
                     max(1, int(w * u)), max(1, int(h * u)), c)

    def T(pts):
        cv.triangle([(int(x + px * u), int(y + py * u)) for px, py in pts], c)

    def C(cx, cy, r):
        cv.circle(int(x + cx * u), int(y + cy * u), max(1, int(r * u)), c)

    if kind == 'jet':          # F-16
        T([(6, 20), (34, 14), (34, 26)])
        R(30, 16, 8, 8)
        T([(14, 20), (22, 8), (24, 20)])
        T([(14, 20), (22, 32), (24, 20)])
        R(2, 18, 6, 4)
    elif kind == 'gov':        # government / parliament
        C(20, 12, 8)
        R(8, 20, 24, 3)
        for dx in (9, 15, 21, 27):
            R(dx, 23, 3, 10)
        R(6, 33, 28, 3)
    elif kind == 'tower':      # Riyadh tower
        R(14, 14, 12, 22)
        T([(20, 2), (17, 14), (23, 14)])
        R(16, 36, 8, 3)
        for dy in (18, 23, 28):
            R(17, dy, 6, 2)
    elif kind == 'vote':       # ballot box + marble
        C(20, 8, 5)
        R(10, 16, 20, 16)
        R(17, 14, 6, 3)
        R(13, 24, 14, 2)
    elif kind == 'phone':      # social media / phone
        R(12, 4, 16, 32)
        C(20, 15, 5)
        R(15, 24, 10, 8)
        R(17, 2, 6, 1)
    elif kind == 'ball':       # football
        C(20, 20, 14)
        C(20, 20, 4)
        for dx, dy in ((-10, -8), (10, -8), (-12, 6), (12, 6), (0, 12)):
            C(20 + dx, 20 + dy, 2)
    elif kind == 'virus':      # Ebola
        C(20, 20, 10)
        for dx, dy in ((0, -16), (0, 16), (-16, 0), (16, 0),
                       (-11, -11), (11, -11), (-11, 11), (11, 11)):
            cv.line(int(x + (20 + dx * 0.7) * u), int(y + (20 + dy * 0.7) * u),
                    int(x + (20 + dx) * u), int(y + (20 + dy) * u), c)
    elif kind == 'blast':      # explosion / attack
        for dx, dy in ((0, -16), (0, 16), (-16, 0), (16, 0),
                       (-12, -12), (12, -12), (-12, 12), (12, 12)):
            cv.line(int(x + 20 * u), int(y + 20 * u),
                    int(x + (20 + dx) * u), int(y + (20 + dy) * u), c)
        C(20, 20, 5)
    elif kind == 'dome':       # senate / capitol
        C(20, 18, 9)
        R(11, 18, 18, 3)
        for dx in (11, 17, 23):
            R(dx, 21, 3, 12)
        R(8, 33, 24, 3)
    elif kind == 'drone':      # drone strike
        C(20, 20, 6)
        for dx, dy in ((-14, -10), (14, -10), (-14, 10), (14, 10)):
            C(20 + dx, 20 + dy, 4)
            cv.line(int(x + 20 * u), int(y + 20 * u),
                    int(x + (20 + dx) * u), int(y + (20 + dy) * u), c)
    elif kind == 'ship':       # boat / tanker
        T([(8, 22), (32, 22), (28, 32)])
        T([(8, 22), (28, 32), (12, 32)])
        R(19, 8, 2, 14)
        R(21, 10, 8, 6)
        R(6, 34, 28, 2)
    elif kind == 'tanker':     # oil tanker
        R(4, 24, 32, 8)
        R(8, 16, 6, 8)
        R(16, 18, 6, 6)
        R(24, 14, 6, 10)
        R(30, 8, 3, 16)
    elif kind == 'mountain':   # landslide
        T([(4, 34), (20, 6), (36, 34)])
        C(10, 30, 3)
        C(26, 28, 2)
        C(32, 32, 3)
        R(4, 34, 32, 2)


# ---------------------------------------------------------------- map
LAND = [
    (-168, -55, 15, 71),    # North America
    (-105, -77, 7, 20),     # Central America
    (-81, -34, -56, 12),    # South America
    (-11, 45, 36, 71),      # Europe
    (-18, 52, -35, 37),     # Africa
    (26, 180, 5, 77),       # Asia
    (95, 141, -11, 6),      # SE Asia islands
    (110, 180, -50, -10),   # Oceania
    (-58, -20, 60, 84),     # Greenland
    (-5, 2, 50, 59),        # Britain
    (129, 146, 30, 46),     # Japan
    (43, 51, -26, -12),     # Madagascar
    (166, 179, -47, -34),   # New Zealand
]


def draw_map(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (228, 236, 240))
    cv.rect(x, y, w, h, GREY)
    lat_top, lat_bot = 85.0, -60.0
    cw = max(2, int(3 / 360.0 * w))
    ch = max(2, int(3 / (lat_top - lat_bot) * h))
    for (lo0, lo1, la0, la1) in LAND:
        lo = lo0
        while lo <= lo1:
            la = la0
            while la <= la1:
                px = x + int((lo + 180) / 360.0 * w)
                py = y + int((lat_top - la) / (lat_top - lat_bot) * h)
                cv.fill_rect(px, py, cw, ch, (120, 130, 140))
                la += 3
            lo += 3
    return (lambda lon, lat: (x + int((lon + 180) / 360.0 * w),
                              y + int((lat_top - lat) / (lat_top - lat_bot) * h)))


PINS = [  # (number, lon, lat, nudge dx, dy in px)
    (1, 56, 26, -12, -12),
    (2, 35, 31, -14, -8),
    (3, 47, 25, 0, 12),
    (4, -16, 13, -10, 0),
    (5, 151, -34, 0, 0),
    (6, -2, 53, -12, -4),
    (7, 25, -2, 10, 6),
    (8, 8, 9, -12, 8),
    (9, -77, 39, -4, -8),
    (10, 35, 48, 12, -10),
    (11, -75, 18, 12, 10),
    (12, 58, 24, 14, 4),
    (13, -79, -1, -8, -10),
]


def draw_pins(cv, to_xy):
    for num, lon, lat, dx, dy in PINS:
        px, py = to_xy(lon, lat)
        qx, qy = px + dx, py + dy
        if dx or dy:
            cv.line(px, py, qx, qy, RED)
            cv.circle(px, py, 2, RED)
        cv.circle(qx, qy, 8, RED)
        cv.circle(qx, qy, 8, PAPER, fill=False)
        label = str(num)
        tw = cv.text_w(label, 1)
        cv.text(label, qx - tw // 2, qy - 3, 1, PAPER)

# ---------------------------------------------------------------- content
HEADLINE = [
    "FRIENDLY FIRE DOWNED THE F-16,",
    "EISENKOT FORMS A GOVERNMENT,",
    "AND A DRONE HITS RIYADH'S TOWER",
]
LEDE = ("Washington says its own aircraft wrongly targeted the F-16 near "
        "Hormuz, Eisenkot says he can form a government to unseat Netanyahu, "
        "and Houthi drones strike Riyadh's tower \u2014 while Barrow wins a "
        "third term in Gambia, Meta cuts 1.5 million teen accounts, and "
        "Schumer says he will not run again.")

TIMELINE = [
    ("00-04 UTC", "Eisenkot announces a government; Gambia result confirmed"),
    ("04-08 UTC", "F-16 cause confirmed; Zaporizhzhia hit"),
    ("08-12 UTC", "Meta cuts teen accounts; Man City ruling out"),
    ("12-16 UTC", "Schumer bows out; Nigeria toll hits 80"),
    ("16-20 UTC", "Houthis claim Riyadh tower; US hits tanker"),
    ("20-24 UTC", "DOJ Huang probe; Fed hike priced in"),
]

NUMBERS = [
    ("1.5M", "teen accounts cut by Meta"),
    ("958", "pages in Man City ruling"),
    ("80", "dead in Nigeria attacks"),
    ("5", "children killed in Ecuador slide"),
    ("$150K", "Price defamation damages"),
    ("39%", "Barrow's vote in Gambia"),
]

# (number, icon, title, sub, source) — big cards carry a sub line
BIG_CARDS = [
    (1, 'jet', "F-16 DOWNED BY FRIENDLY FIRE",
     "CENTCOM: 'incorrect targeting' by another US jet; pilot rescued by drone boat",
     "BBC"),
    (2, 'gov', "EISENKOT FORMS A GOVERNMENT",
     "Confidence vote to unseat Netanyahu; deadline met shortly before midnight",
     "BBC"),
    (3, 'tower', "DRONE HITS RIYADH'S TOWER",
     "Houthis claim tower strike; island power plant also hit; no injuries",
     "GUARDIAN"),
]

# (number, icon, title, source)
SMALL_CARDS = [
    (4, 'vote', "BARROW WINS THIRD TERM IN GAMBIA", "REUTERS"),
    (5, 'phone', "META CUTS 1.5M TEEN ACCOUNTS", "META"),
    (6, 'ball', "MAN CITY RULING: LEADERS KNEW", "PREMIER LEAGUE"),
    (7, 'virus', "TWO EBOLA WORKERS KILLED IN CONGO", "WHO"),
    (8, 'blast', "NIGERIA ATTACKS TOLL REACHES 80", "REUTERS"),
    (9, 'dome', "SCHUMER WILL NOT RUN IN 2028", "SENATE"),
    (10, 'drone', "ZAPORIZHZHIA STRIKES WOUND 24", "UKRAINE"),
    (11, 'ship', "US KILLS 2 IN CARIBBEAN BOAT STRIKE", "GUARDIAN"),
    (12, 'tanker', "US HITS IRAN-LINKED TANKER", "CENTCOM"),
    (13, 'mountain', "ECUADOR LANDSLIDE KILLS 5 CHILDREN", "ECUADOR"),
]

BRIEFS = [
    "Zelensky doubts Trump on Putin after G20 snub \u2014 observe.earth",
    "US envoy invokes Pearl Harbor in UK defence plea \u2014 Independent",
    "DOJ probes Alice Huang over foreign-agent claims \u2014 CBS",
    "Bank of Japan seen lifting rate to 1.5% on Dec 17-18 \u2014 jagranjosh",
    "NSA weighs AI crypto curbs; OpenAI, Anthropic pause work \u2014 Reuters",
    "Saylor: Bitcoin safe from quantum; hints at buy \u2014 The Block",
    "Fed seen hiking a quarter point on Wednesday \u2014 Bloomberg",
    "India U-19 women whitewash England 5-0 \u2014 jagranjosh",
    "NZ Labour wins recount; Luxon takes finance Dec 9 \u2014 jagranjosh",
    "Pope Leo: no reason justifies attacks on civilians \u2014 Repubblica",
    "Carney likely at Modi's Toronto rally Dec 11 \u2014 India Today",
    "Harry Potter TV show to reveal new plot lines \u2014 BBC",
    "Swift on Toy Story 5: 'You can matter for just a time' \u2014 Variety",
    "Price pays $150,000 in defamation case \u2014 Guardian",
    "Hospitals get a month to end corridor care \u2014 BBC",
    "Officer: add full stop to sign to avoid arrest \u2014 Independent",
    "BT engineers face surge in abuse, assaults \u2014 Guardian",
    "NI hospice to get \u00a3600,000 a year \u2014 BBC",
    "Perth man faces Thai trial over suitcase killing \u2014 PerthNow",
    "Killer Bodi Mckee wanted over bail breach \u2014 NZ media",
    "Australia: Labor vote crashes; coalition rises \u2014 observe.earth",
    "Vitalik: Ethereum validator crypto 'no longer safe' \u2014 The Block",
    "Doha Forum: Lavrov's show; Americans absent \u2014 Repubblica",
    "More charges in Auckland therapy clinic probe \u2014 NZ media",
    "Canada holds federal by-elections today \u2014 Newsquawk",
    "Eurozone Q3 GDP due; BoE's Bailey speaks \u2014 Newsquawk",
]

DATE_CHECK = [
    "Fort Hood: Hasan executed \u2014 5 Dec (AP)",
    "Fujian tunnel fire kills 26 \u2014 5 Dec (BBC)",
    "Reko Diq siege: 8 hostages dead \u2014 5 Dec (Reuters)",
    "Hamas chief Sabih killed in Gaza \u2014 6 Dec (Reuters)",
    "US sweeps 9 relays; 32 records in Beijing \u2014 6 Dec (AP)",
    "Bitcoin below $42,000 \u2014 4-5 Dec (Bloomberg)",
    "Tianwen-2 samples asteroid \u2014 5 Dec (CNSA)",
    "Nvidia: Huang 'I don't recall' 250+ times \u2014 5 Dec",
    "MI6: 600,000+ Russian troops killed \u2014 5 Dec (BBC)",
    "India lifts key rate to 6% \u2014 4 Dec (RBI)",
    "Abiy to become president \u2014 approved 3 Dec",
]


# ---------------------------------------------------------------- build
def build():
    cv = Canvas(W, H, PAPER)
    M = 24
    y = 8

    # masthead
    cv.text("THE WORLD IN ONE PICTURE", M, y, 2, RED)
    cv.text("MONDAY 7 DECEMBER 2026", W - M - cv.text_w("MONDAY 7 DECEMBER 2026", 2),
            y, 2, INK)
    y += 22
    cv.fill_rect(M, y, W - 2 * M, 3, RED)
    y += 12

    # headline
    for ln in HEADLINE:
        cv.text(ln, M, y, 4, INK)
        y += 30
    y += 6

    # lede
    y = cv.para(LEDE, M, y, W - 2 * M, 2, DARKRED, lh=17)
    y += 6

    # timeline
    col_w = (W - 2 * M - 5 * 8) // 6
    for i, (band, item) in enumerate(TIMELINE):
        cx = M + i * (col_w + 8)
        cv.text(band, cx, y, 1, RED)
        lines = wrap_lines(item, 26)
        yy = y + 10
        for ln in lines[:2]:
            cv.text(ln, cx, yy, 1, INK)
            yy += 9
        if i < 5:
            cv.vline(cx + col_w + 4, y, 28, LIGHT)
    y += 34

    # numbers strip
    nb_w = (W - 2 * M - 5 * 6) // 6
    for i, (num, label) in enumerate(NUMBERS):
        nx = M + i * (nb_w + 6)
        cv.fill_rect(nx, y, nb_w, 48, CARD)
        cv.rect(nx, y, nb_w, 48, GREY)
        cv.text_center(num, nx + nb_w // 2, y + 5, 3, RED)
        lines = wrap_lines(label, 24)
        yy = y + 29
        for ln in lines[:2]:
            cv.text_center(ln, nx + nb_w // 2, yy, 1, INK)
            yy += 9
    y += 48 + 6

    # scene cards: 3 big, then 2 rows of 5 small
    big_w = (W - 2 * M - 2 * 8) // 3
    for i, (num, icon, title, sub, src) in enumerate(BIG_CARDS):
        bx = M + i * (big_w + 8)
        cv.fill_rect(bx, y, big_w, 122, CARD)
        cv.rect(bx, y, big_w, 122, GREY)
        cv.fill_rect(bx + 6, y + 6, 20, 20, RED)
        cv.text_center(str(num), bx + 16, y + 9, 2, PAPER)
        lines = wrap_lines(title, 23)
        yy = y + 8
        for ln in lines[:3]:
            cv.text(ln, bx + 32, yy, 2, INK)
            yy += 18
        draw_icon(cv, icon, bx + 8, y + 66, 40, BLUE)
        sub_lines = wrap_lines(sub, 43)
        yy = y + 68
        for ln in sub_lines[:2]:
            cv.text(ln, bx + 54, yy, 1, INK)
            yy += 10
        cv.text(src, bx + big_w - 6 - cv.text_w(src, 1), y + 122 - 13, 1, GREY)
    y += 122 + 6

    sm_w = (W - 2 * M - 4 * 8) // 5
    for row in range(2):
        for col in range(5):
            k = row * 5 + col
            num, icon, title, src = SMALL_CARDS[k]
            bx = M + col * (sm_w + 8)
            cv.fill_rect(bx, y, sm_w, 96, CARD)
            cv.rect(bx, y, sm_w, 96, GREY)
            cv.fill_rect(bx + 5, y + 5, 16, 16, RED)
            cv.text_center(str(num), bx + 13, y + 8, 1, PAPER)
            draw_icon(cv, icon, bx + sm_w - 31, y + 5, 26, TEAL)
            lines = wrap_lines(title, 14)
            yy = y + 34
            for ln in lines[:3]:
                cv.text(ln, bx + 5, yy, 2, INK)
                yy += 17
            cv.text(src, bx + 5, y + 96 - 11, 1, GREY)
        y += 96 + 6
    y -= 6

    # world map
    y += 8
    to_xy = draw_map(cv, M, y, W - 2 * M, 110)
    cv.text("THE WORLD \u2014 WHERE IT HAPPENED", M + 6, y + 5, 1, INK)
    draw_pins(cv, to_xy)
    y += 110 + 8

    # AND ALSO briefs, two columns
    cv.text("AND ALSO", M, y, 2, RED)
    cv.text("39 STORIES \u2022 11 REGIONS \u2022 6 CONTINENTS",
            M + cv.text_w("AND ALSO", 2) + 16, y + 3, 1, GREY)
    y += 18
    col2_x = M + (W - 2 * M) // 2 + 12
    for i, brief in enumerate(BRIEFS):
        if i < 13:
            bx, by = M, y + i * 10
        else:
            bx, by = col2_x, y + (i - 13) * 10
        cv.text(str(i + 1) + ".", bx, by, 1, RED)
        cv.text(brief, bx + 18, by, 1, INK)
    y += 13 * 10 + 6

    # DATE CHECK, three columns
    cv.text("DATE CHECK \u2014 NOT 7 DECEMBER (SHOWN HONESTLY)", M, y, 1, RED)
    y += 12
    dc_w = (W - 2 * M - 2 * 12) // 3
    for i, item in enumerate(DATE_CHECK):
        col, r = divmod(i, 4)
        cv.text("\u2022 " + item, M + col * (dc_w + 12), y + r * 10, 1, GREY)
    y += 4 * 10 + 6

    # footer
    cv.fill_rect(M, y, W - 2 * M, 2, RED)
    y += 8
    cv.text_center("HOW SURE: EVERY STORY CHECKED AGAINST A NAMED SOURCE. "
                   "DRAWN BY HAND \u2014 NO PHOTOS.",
                   W // 2, y, 1, INK)
    y += 10
    cv.text_center("SOURCES: BBC, REUTERS, GUARDIAN, AP, INDEPENDENT, CBS, "
                   "XINHUA, BLOOMBERG, THE BLOCK, VARIETY.",
                   W // 2, y, 1, GREY)
    y += 10
    assert y <= H, "layout overflow: y=%d" % y
    return cv


if __name__ == '__main__':
    import os
    cv = build()
    save_png(cv, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              'entry.png'))
    print("wrote entry.png", cv.w, "x", cv.h)
