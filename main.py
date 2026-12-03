#!/usr/bin/env python3
"""World news of Thursday 3 December 2026, drawn as one image.

A single self-contained Python program. It uses only the standard library
(zlib, struct, math, os, sys). No network, no clock, no randomness, no
system fonts. It paints a 1024x1024 newspaper front page with a hand-made
5x7 bitmap font, a rough world map with numbered story markers, one
geometric icon per story, and a hero story with stat chips. Then it encodes
the picture as a PNG by hand (IHDR / IDAT / IEND chunks with CRC32) and
writes it to /output/entry.png, or to the path given as argv[1].

Running it twice produces byte-identical files, because every pixel comes
from fixed constants in this file.
"""

import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (248, 246, 238)      # warm newspaper paper
INK = (22, 22, 26)           # near-black text
RED = (176, 32, 32)          # accent red: masthead rule, markers, chips
NAVY = (28, 52, 92)          # dark blue for icons and rules
OCEAN = (196, 216, 234)      # map sea
GRID = (175, 198, 222)       # map graticule lines
LAND = (208, 192, 152)       # map land fill
LAND_LINE = (150, 132, 92)   # map coastline
WHITE = (255, 255, 255)
GREY = (130, 128, 122)
CARD = (255, 255, 255)
ORANGE = (214, 110, 30)
GOLD = (198, 158, 40)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows of 5 cells. "#" is ink, "." is empty. The letter
# shapes are my own hand-drawn designs on a 5 by 7 grid. Only capital
# letters, digits and a small set of punctuation are provided on purpose:
# every string in this program is written in capitals, and draw_text raises
# an error for any character that is not in this table.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
}


# ------------------------------------------------------------------- canvas
class Canvas:
    """A plain RGB pixel buffer with simple drawing primitives."""

    def __init__(self, w, h, color):
        self.w = w
        self.h = h
        self.px = bytearray(color * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def rect_outline(self, x, y, w, h, color, t=1):
        for k in range(t):
            self.rect(x + k, y + k, w - 2 * k, 1, color)
            self.rect(x + k, y + h - 1 - k, w - 2 * k, 1, color)
            self.rect(x + k, y + k, 1, h - 2 * k, color)
            self.rect(x + w - 1 - k, y + k, 1, h - 2 * k, color)

    def line(self, x0, y0, x1, y1, color):
        # Bresenham's line algorithm.
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            span = r * r - dy * dy
            if span < 0:
                continue
            dx = int(span ** 0.5)
            for x in range(cx - dx, cx + dx + 1):
                self.set(x, y, color)

    def circle_outline(self, cx, cy, r, color):
        steps = max(24, r * 8)
        for i in range(steps):
            a = 2.0 * math.pi * i / steps
            self.set(cx + int(r * math.cos(a)), cy + int(r * math.sin(a)), color)

    def triangle(self, p1, p2, p3, color):
        self.polygon([p1, p2, p3], color)

    def polygon(self, pts, color):
        # Even-odd scanline fill.
        ys = [p[1] for p in pts]
        n = len(pts)
        for y in range(min(ys), max(ys) + 1):
            xs = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                x0 = int(xs[k] + 0.5)
                x1 = int(xs[k + 1] + 0.5)
                for x in range(x0, x1 + 1):
                    self.set(x, y, color)

    def text_w(self, s, scale):
        return len(s) * 6 * scale

    def text(self, x, y, s, scale, color):
        """Draw one line. Raises ValueError for any unknown character."""
        cx = x
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                raise ValueError("GLYPH MISSING: " + repr(ch))
            for r, row in enumerate(glyph):
                for c, bit in enumerate(row):
                    if bit == "#":
                        self.rect(cx + c * scale, y + r * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx - x

    def text_centered(self, y, s, scale, color):
        x = (self.w - self.text_w(s, scale)) // 2
        self.text(x, y, s, scale, color)

    def para(self, x, y, w, s, scale, lh, color, max_h):
        """Word-wrap a paragraph into a box. Raises ValueError on overflow.

        A single word wider than the box, or text taller than max_h, is an
        error: this program never silently cuts text off.
        """
        words = s.split(" ")
        lines = []
        cur = ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if self.text_w(trial, scale) <= w:
                cur = trial
            else:
                if not cur:
                    raise ValueError("WORD TOO WIDE: " + wd)
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        if len(lines) * lh > max_h:
            raise ValueError(
                "PARAGRAPH OVERFLOW: %d LINES NEED %d PX, BOX IS %d PX"
                % (len(lines), len(lines) * lh, max_h))
        for i, ln in enumerate(lines):
            self.text(x, y + i * lh, ln, scale, color)
        return len(lines) * lh


# ------------------------------------------------------------------ png out
def _chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data +
            struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def save_png(cv, path):
    raw = b"".join(
        b"\x00" + bytes(cv.px[y * W * 3:(y + 1) * W * 3])
        for y in range(H))
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
           _chunk(b"IDAT", zlib.compress(raw, 6)) + _chunk(b"IEND", b""))
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


# ------------------------------------------------------------ world map data
# Rough continent outlines as (longitude, latitude) points, traced by hand
# from a world map. They are deliberately coarse: a newspaper sketch, not
# a survey. Antarctica is a simple band along the bottom edge.
NORTH_AMERICA = [
    (-168, 66), (-145, 70), (-130, 71), (-115, 73), (-100, 73), (-90, 74),
    (-82, 73), (-76, 71), (-68, 66), (-60, 60), (-55, 52), (-60, 47),
    (-65, 44), (-70, 42), (-74, 39), (-76, 35), (-80, 32), (-81, 26),
    (-84, 30), (-88, 29), (-91, 29), (-94, 29), (-97, 26), (-97, 22),
    (-96, 19), (-93, 18), (-91, 19), (-90, 21), (-88, 18), (-86, 15),
    (-83, 15), (-82, 10), (-79, 9), (-82, 10), (-85, 12), (-88, 13),
    (-91, 14), (-94, 16), (-97, 16), (-101, 18), (-105, 20), (-110, 23),
    (-114, 28), (-117, 33), (-122, 37),
    (-124, 42), (-124, 48), (-128, 52), (-135, 58), (-145, 60), (-155, 58),
    (-162, 58), (-166, 60), (-168, 66),
]
SOUTH_AMERICA = [
    (-79, 9), (-77, 7), (-77, 4), (-80, -2), (-81, -5), (-79, -9),
    (-76, -14), (-72, -18), (-70, -22), (-70, -28), (-72, -33), (-73, -38),
    (-73, -44), (-71, -50), (-68, -54), (-66, -55), (-68, -51), (-66, -46),
    (-63, -41), (-59, -36), (-55, -34), (-51, -31), (-48, -27), (-42, -23),
    (-39, -18), (-35, -9), (-35, -6), (-39, -4), (-43, -3), (-48, -1),
    (-51, 2), (-54, 5), (-58, 7), (-62, 9), (-66, 11), (-70, 12),
    (-73, 11), (-76, 10), (-79, 9),
]
AFRICA = [
    (-6, 35), (-9, 32), (-13, 28), (-16, 24), (-17, 20), (-17, 16),
    (-16, 12), (-13, 8), (-8, 5), (-4, 5), (1, 6), (6, 4), (9, 4),
    (12, 1), (13, -4), (12, -9), (13, -14), (12, -18), (13, -23),
    (15, -27), (17, -31), (19, -34), (20, -35), (25, -34), (29, -31),
    (32, -28), (35, -24), (36, -20), (38, -16), (40, -12), (40, -8),
    (41, -4), (44, -1), (48, 1), (51, 4), (51, 10), (48, 11), (44, 12),
    (41, 14), (39, 17), (38, 20), (36, 23), (34, 27), (32, 31),
    (28, 31), (23, 33), (19, 33), (15, 32), (11, 34), (8, 36),
    (4, 37), (0, 36), (-4, 35), (-6, 35),
]
EUROPE = [
    (-10, 36), (-9, 38), (-9, 42), (-6, 44), (-2, 44), (-2, 46),
    (-4, 48), (-1, 49), (1, 51), (3, 53), (6, 54), (8, 55), (8, 57),
    (10, 59), (6, 61), (5, 63), (10, 65), (13, 67), (18, 69), (23, 70),
    (28, 71), (31, 70), (34, 68), (38, 66), (42, 64), (46, 62),
    (48, 60), (46, 58), (42, 56), (38, 54), (36, 52), (34, 50),
    (32, 48), (30, 46), (28, 44), (26, 42), (23, 40), (22, 37),
    (23, 36), (25, 38), (27, 40), (29, 42), (28, 44), (26, 45),
    (23, 44), (20, 44), (18, 42), (16, 40), (14, 38), (12, 38),
    (10, 37), (8, 39), (6, 39), (3, 38), (0, 38), (-2, 37), (-5, 36),
    (-8, 37), (-10, 36),
]
ASIA = [
    (28, 36), (33, 36), (36, 36), (36, 33), (35, 31), (35, 29),
    (38, 24), (39, 21), (41, 18), (43, 14), (45, 13), (48, 14),
    (52, 15), (55, 17), (58, 20), (59, 22), (57, 25), (54, 27),
    (51, 28), (48, 29), (47, 30), (45, 32), (43, 34), (41, 36),
    (40, 38), (42, 40), (44, 42), (46, 43), (48, 44), (50, 45),
    (52, 46), (54, 47), (56, 49), (58, 51), (60, 53), (62, 55),
    (65, 57), (68, 59), (71, 61), (74, 63), (77, 65), (80, 67),
    (83, 69), (86, 70), (89, 71), (92, 72), (95, 73), (98, 74),
    (101, 75), (104, 75), (107, 74), (110, 73), (113, 73), (116, 72),
    (119, 72), (122, 71), (125, 71), (128, 70), (131, 70), (134, 69),
    (137, 68), (140, 66), (142, 63), (142, 59), (141, 55), (140, 51),
    (139, 47), (137, 44), (135, 43), (133, 42), (131, 40), (129, 38),
    (127, 36), (125, 34), (123, 31), (121, 28), (119, 25), (116, 23),
    (113, 21), (110, 18), (108, 15), (106, 11), (104, 9), (102, 7),
    (100, 6), (98, 8), (97, 10), (96, 14), (94, 17), (92, 20),
    (90, 22), (88, 22), (86, 20), (84, 18), (82, 16), (80, 14),
    (78, 11), (77, 8), (76, 10), (74, 14), (72, 18), (70, 21),
    (68, 23), (66, 25), (63, 25), (60, 25), (58, 26), (56, 27),
    (54, 28), (52, 29), (50, 29), (48, 29), (46, 30), (44, 30),
    (42, 31), (40, 32), (38, 33), (36, 34), (34, 35), (32, 35),
    (30, 36), (28, 36),
]
AUSTRALIA = [
    (113, -22), (114, -28), (115, -33), (118, -35), (124, -33), (129, -32),
    (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
    (153, -32), (153, -27), (151, -24), (147, -19), (142, -15), (142, -11),
    (140, -17), (136, -15), (135, -12), (132, -12), (130, -13), (126, -14),
    (122, -17), (118, -20), (114, -22), (113, -22),
]
GREENLAND = [
    (-55, 60), (-52, 60), (-46, 60), (-42, 61), (-38, 64), (-32, 68),
    (-26, 70), (-22, 72), (-20, 74), (-22, 77), (-28, 79), (-36, 80),
    (-44, 80), (-52, 78), (-58, 76), (-60, 73), (-58, 69), (-56, 64),
    (-55, 60),
]
UNITED_KINGDOM = [
    (-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
    (1, 51), (-3, 50), (-5, 50),
]
JAPAN = [
    (130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 36),
    (141, 38), (141, 41), (142, 43), (144, 44), (143, 42), (141, 39),
    (140, 37), (138, 34), (136, 33), (134, 32), (131, 31), (130, 31),
]
NEW_ZEALAND = [
    (167, -45), (169, -43), (172, -41), (174, -39), (176, -38), (178, -38),
    (176, -40), (174, -42), (172, -44), (169, -46), (167, -45),
]
ANTARCTICA = [
    (-180, -72), (-120, -72), (-60, -72), (0, -72), (60, -72),
    (120, -72), (180, -72), (180, -90), (-180, -90),
]
CONTINENTS = [
    NORTH_AMERICA, SOUTH_AMERICA, AFRICA, EUROPE, ASIA, AUSTRALIA,
    GREENLAND, UNITED_KINGDOM, JAPAN, NEW_ZEALAND, ANTARCTICA,
]

# ------------------------------------------------------------- story content
# All seven stories are from the news day of Thursday 3 December 2026.
# The hero is story 1; stories 2-7 fill the six cards below the map.
# Marker positions are (longitude, latitude); dx, dy nudge a badge a few
# pixels so the three close US markers do not overlap each other.
HERO = {
    "num": 1,
    "kicker": "MICHIGAN, USA",
    "head": "GUNMAN RAMS TRUCK INTO SYNAGOGUE, IS SHOT DEAD",
    "body": ("AN ATTACKER DROVE A TRUCK INTO TEMPLE ISRAEL IN WEST "
             "BLOOMFIELD AND OPENED FIRE. SECURITY GUARDS SHOT HIM DEAD. "
             "ALL 140 CHILDREN AT THE TEMPLE SCHOOL WERE SAFE. ONE GUARD "
             "WAS HURT. THE FBI CALLS IT A TARGETED ATTACK ON THE JEWISH "
             "COMMUNITY."),
    "note": ("SUSPECT LATER NAMED AS AYMAN GHAZALI, 41, A NATURALIZED "
             "CITIZEN BORN IN LEBANON."),
    "chips": ["140 CHILDREN SAFE", "1 GUARD HURT", "1 SUSPECT DEAD"],
    "lon": -83.4, "lat": 42.5, "dx": 0, "dy": 0,
}
STORIES = [
    {
        "num": 2, "kicker": "NEW YORK, USA",
        "head": "JFK TERMINAL 6 OPENS ITS DOORS",
        "body": ("THE FIRST PHASE OF A 4.2 BILLION DOLLAR TERMINAL "
                 "WELCOMES PASSENGERS TODAY. FIVE GATES OPEN NOW, FIVE "
                 "MORE BY 2028. THE OLD TERMINAL 7 CLOSES."),
        "icon": "plane", "lon": -73.8, "lat": 40.6, "dx": 13, "dy": 13,
    },
    {
        "num": 3, "kicker": "TEXAS, USA",
        "head": "HASAN FIRING SQUAD SET FOR TODAY",
        "body": ("A FEDERAL APPEALS COURT ON WEDNESDAY CLEARED THE WAY "
                 "FOR THE FIRST US MILITARY EXECUTION SINCE 1961. THE "
                 "FORT HOOD GUNMAN IS DUE TO FACE A FIRING SQUAD AT 1 PM. "
                 "A SUPREME COURT APPEAL IS EXPECTED."),
        "icon": "clock", "lon": -97.8, "lat": 31.1, "dx": 0, "dy": 0,
    },
    {
        "num": 4, "kicker": "UKRAINE",
        "head": "25 KILLED AS STRIKES HIT KYIV EMBASSY",
        "body": ("RUSSIAN DRONE AND MISSILE STRIKES KILLED AT LEAST 25 "
                 "PEOPLE ACROSS UKRAINE. THE GERMAN EMBASSY IN KYIV WAS "
                 "DAMAGED AND CARS BURNED OUTSIDE THE OPERA HOUSE. NINE "
                 "DIED IN THE CAPITAL."),
        "icon": "burst", "lon": 30.5, "lat": 50.5, "dx": 0, "dy": 0,
    },
    {
        "num": 5, "kicker": "MAURITANIA",
        "head": "BOAT TOLL CLIMBS TO 224 DEAD",
        "body": ("A BOAT THAT LEFT SENEGAL FOR SPAIN CAPSIZED OFF "
                 "MAURITANIA WITH 395 PEOPLE ABOARD. ONLY 171 SURVIVED. "
                 "IT IS THE DEADLIEST WRECK ON THE ATLANTIC ROUTE THIS "
                 "YEAR."),
        "icon": "boat", "lon": -17.0, "lat": 20.9, "dx": 0, "dy": 0,
    },
    {
        "num": 6, "kicker": "INDIA",
        "head": "INDIA VOTES ON 850-SEAT PARLIAMENT",
        "body": ("THE RAJYA SABHA VOTES TODAY ON BILLS TO EXPAND THE LOK "
                 "SABHA TO 850 SEATS AND RESERVE A THIRD OF SEATS FOR "
                 "WOMEN. THE LOK SABHA PASSED THE PACKAGE 363 TO 166."),
        "icon": "parliament", "lon": 77.2, "lat": 28.6, "dx": 0, "dy": 0,
    },
    {
        "num": 7, "kicker": "SOUTH AFRICA",
        "head": "122 BODIES IN FUNERAL FRAUD PROBE",
        "body": ("POLICE IN CAPE TOWN FOUND 122 BODIES IN A FUNERAL "
                 "PARLOUR FRAUD CASE. FAMILIES WERE GIVEN WOOD ASH "
                 "INSTEAD OF THEIR LOVED ONES ASHES. THIRTY BODIES ARE "
                 "IDENTIFIED SO FAR."),
        "icon": "magnifier", "lon": 18.4, "lat": -33.9, "dx": 0, "dy": 0,
    },
]
LEGEND = [
    "1 MICHIGAN  2 NEW YORK  3 TEXAS  4 KYIV",
    "5 NOUADHIBOU  6 NEW DELHI  7 CAPE TOWN",
]


# --------------------------------------------------------------------- icons
def draw_plane(cv, x, y, col):
    cv.rect(x + 2, y + 16, 32, 5, col)
    cv.triangle((x + 34, y + 16), (x + 40, y + 18), (x + 34, y + 21), col)
    cv.triangle((x + 4, y + 16), (x + 8, y + 6), (x + 12, y + 16), col)
    cv.triangle((x + 14, y + 21), (x + 20, y + 34), (x + 25, y + 21), col)
    cv.triangle((x + 6, y + 21), (x + 9, y + 28), (x + 12, y + 21), col)


def draw_clock(cv, x, y, col):
    cx, cy = x + 18, y + 18
    cv.circle_outline(cx, cy, 15, col)
    cv.line(cx, cy, cx + 8, cy - 8, col)
    cv.line(cx, cy, cx - 1, cy + 9, col)
    cv.circle(cx, cy, 2, col)


def draw_burst(cv, x, y, col):
    cx, cy = x + 18, y + 18
    pts = []
    for i in range(16):
        a = math.pi * i / 8
        r = 17 if i % 2 == 0 else 7
        pts.append((cx + int(r * math.cos(a)), cy + int(r * math.sin(a))))
    cv.polygon(pts, col)


def draw_boat(cv, x, y, col):
    cv.polygon([(x + 2, y + 24), (x + 36, y + 24),
                (x + 31, y + 32), (x + 7, y + 32)], col)
    cv.line(x + 18, y + 6, x + 18, y + 24, col)
    cv.triangle((x + 18, y + 7), (x + 18, y + 22), (x + 31, y + 22), col)
    cv.line(x + 2, y + 35, x + 14, y + 35, col)
    cv.line(x + 22, y + 35, x + 36, y + 35, col)


def draw_parliament(cv, x, y, col):
    cv.triangle((x + 2, y + 14), (x + 18, y + 2), (x + 34, y + 14), col)
    cv.rect(x + 6, y + 17, 4, 12, col)
    cv.rect(x + 16, y + 17, 4, 12, col)
    cv.rect(x + 26, y + 17, 4, 12, col)
    cv.rect(x + 2, y + 31, 32, 4, col)


def draw_magnifier(cv, x, y, col):
    cx, cy = x + 14, y + 14
    cv.circle_outline(cx, cy, 11, col)
    cv.line(cx + 8, cy + 8, cx + 17, cy + 17, col)
    cv.line(cx + 9, cy + 7, cx + 18, cy + 16, col)
    cv.line(cx + 7, cy + 9, cx + 16, cy + 18, col)
    cv.line(cx - 5, cy - 5, cx - 1, cy - 1, col)


ICONS = {
    "plane": draw_plane,
    "clock": draw_clock,
    "burst": draw_burst,
    "boat": draw_boat,
    "parliament": draw_parliament,
    "magnifier": draw_magnifier,
}


# ---------------------------------------------------------------------- map
def project(mx, my, mw, mh, lon, lat):
    """Equirectangular projection into the map rectangle."""
    return (mx + int((lon + 180.0) / 360.0 * mw),
            my + int((90.0 - lat) / 180.0 * mh))


def draw_map(cv, mx, my, mw, mh):
    cv.rect(mx, my, mw, mh, OCEAN)
    for lon in range(-150, 181, 30):
        gx = mx + int((lon + 180) / 360.0 * mw)
        cv.line(gx, my, gx, my + mh, GRID)
    for lat in range(-60, 91, 30):
        gy = my + int((90 - lat) / 180.0 * mh)
        cv.line(mx, gy, mx + mw, gy, GRID)
    for poly in CONTINENTS:
        pts = [project(mx, my, mw, mh, lon, lat) for lon, lat in poly]
        cv.polygon(pts, LAND)
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            cv.line(x0, y0, x1, y1, LAND_LINE)
    cv.rect_outline(mx, my, mw, mh, INK, 2)


def draw_marker(cv, mx, my, mw, mh, story):
    px, py = project(mx, my, mw, mh, story["lon"], story["lat"])
    bx, by = px + story["dx"], py + story["dy"]
    cv.circle(px, py, 3, RED)
    if story["dx"] or story["dy"]:
        cv.line(px, py, bx, by, RED)
    cv.circle(bx, by, 10, RED)
    cv.circle_outline(bx, by, 10, WHITE)
    cv.text(bx - 2, by - 3, str(story["num"]), 1, WHITE)


# -------------------------------------------------------------------- layout
def draw_chip(cv, x, y, text):
    w = cv.text_w(text, 1) + 16
    cv.rect(x, y, w, 24, RED)
    cv.text(x + 8, y + 8, text, 1, WHITE)
    return w


def draw_card(cv, cx, cy, story):
    cv.rect(cx, cy, 480, 168, CARD)
    cv.rect_outline(cx, cy, 480, 168, GREY, 1)
    cv.circle(cx + 26, cy + 26, 13, RED)
    cv.text(cx + 24, cy + 23, str(story["num"]), 1, WHITE)
    cv.text(cx + 48, cy + 20, story["kicker"], 1, RED)
    ICONS[story["icon"]](cv, cx + 428, cy + 10, NAVY)
    cv.para(cx + 12, cy + 48, 400, story["head"], 2, 22, INK, 48)
    cv.rect(cx + 12, cy + 94, 456, 1, GREY)
    cv.para(cx + 12, cy + 102, 456, story["body"], 1, 10, INK, 58)


def draw_page(cv):
    cv.rect(0, 0, W, H, PAPER)
    cv.rect_outline(10, 10, 1004, 1004, INK, 2)

    # Masthead.
    cv.text_centered(28, "WORLD NEWS", 6, INK)
    cv.text_centered(78, "THURSDAY 3 DECEMBER 2026", 2, RED)
    cv.rect(24, 104, 976, 3, RED)

    # Hero story, left half.
    cv.circle(35, 131, 11, RED)
    cv.text(33, 128, "1", 1, WHITE)
    cv.text(52, 124, HERO["kicker"], 2, RED)
    cv.para(24, 150, 516, HERO["head"], 3, 26, INK, 60)
    cv.para(24, 216, 516, HERO["body"], 2, 18, INK, 130)
    chip_x = 24
    for chip in HERO["chips"]:
        chip_x += draw_chip(cv, chip_x, 360, chip) + 10
    cv.text(24, 398, HERO["note"], 1, INK)

    # World map, right half.
    cv.text(556, 120, "WHERE IT HAPPENED", 2, RED)
    draw_map(cv, 556, 144, 444, 222)
    draw_marker(cv, 556, 144, 444, 222, HERO)
    for story in STORIES:
        draw_marker(cv, 556, 144, 444, 222, story)
    cv.text(556, 378, LEGEND[0], 1, INK)
    cv.text(556, 394, LEGEND[1], 1, INK)

    # Divider, then six cards in two columns and three rows.
    cv.rect(24, 436, 976, 2, INK)
    rows = [448, 628, 808]
    cols = [24, 520]
    for i, story in enumerate(STORIES):
        draw_card(cv, cols[i % 2], rows[i // 2], story)

    # Footer.
    cv.text_centered(986, "SOURCES: AP, FOX NEWS, REUTERS, BBC, "
                          "PORT AUTHORITY OF NEW YORK AND NEW JERSEY", 1, INK)
    cv.text_centered(1002, "ALL STORIES FROM THURSDAY 3 DECEMBER 2026",
                     1, GREY)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    cv = Canvas(W, H, PAPER)
    draw_page(cv)
    save_png(cv, out)
    print("WROTE " + out)


if __name__ == "__main__":
    main()
