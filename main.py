#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot's first sourdough.

Procedural flat-shape illustration, stdlib only, deterministic.
Writes a 1024x1024 PNG to /output/entry.png (or argv[1]).
Rendered at 2x and box-downsampled for clean edges.
"""
import math
import os
import struct
import sys
import zlib

S = 2            # supersampling
W = H = 1024
buf = bytearray(W * S * H * S * 3)


def _span(y, x0, x1, rgb):
    if y < 0 or y >= H * S:
        return
    x0 = max(0, int(x0)); x1 = min(W * S - 1, int(x1))
    if x1 < x0:
        return
    i = (y * W * S + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, rgb):
    for y in range(int(y0 * S), int(y1 * S) + 1):
        _span(y, x0 * S, x1 * S, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        t = (yy / S - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(yy, (cx - dx) * S, (cx + dx) * S, rgb)


def rrect(x0, y0, x1, y1, r, rgb):
    rect(x0 + r, y0, x1 - r, y1, rgb)
    rect(x0, y0 + r, x1, y1 - r, rgb)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, rgb)


def poly(points, rgb):
    ys = [p[1] for p in points]
    n = len(points)
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        for i in range(n):
            x1, y1 = points[i]; x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(yy, xs[i] * S, xs[i + 1] * S, rgb)


def capsule(x1, y1, x2, y2, r, rgb):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, rgb)


def arc(cx, cy, rx, ry, a0, a1, r, rgb):
    steps = 60
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            capsule(prev[0], prev[1], p[0], p[1], r, rgb)
        prev = p


# palette
CREAM = (252, 238, 214); PEACH = (246, 197, 148); WALL = (243, 205, 160)
SAGE = (168, 196, 168); SAGE_D = (126, 162, 138); WOOD = (166, 104, 62)
WOOD_D = (128, 76, 44); TEAL = (64, 160, 158); TEAL_D = (42, 116, 120)
TEAL_L = (140, 214, 205); NAVY = (30, 42, 66); AMBER = (255, 190, 72)
CORAL = (244, 120, 96); WHITE = (255, 252, 246); FLOUR = (255, 250, 238)
CRUST = (196, 116, 52); CRUST_D = (150, 80, 36); CRUST_L = (232, 168, 92)
DOUGH = (246, 214, 158); RED = (206, 84, 70)


def scene():
    # warm wall gradient
    for y in range(H):
        t = y / H
        c = tuple(int(WALL[i] + (PEACH[i] - WALL[i]) * t) for i in range(3))
        rect(0, y, W, y + 1, c)
    # arched window: semicircle top + straight sides
    ellipse(512, 330, 312, 262, SAGE)
    rect(200, 330, 824, 792, SAGE)
    ellipse(512, 330, 282, 232, (226, 238, 208))
    rect(230, 330, 794, 792, (226, 238, 208))
    ellipse(512, 360, 210, 230, (246, 242, 204))
    capsule(512, 104, 512, 788, 8, SAGE_D)
    capsule(234, 560, 790, 560, 8, SAGE_D)
    # counter / floor
    rect(0, 800, W, H, WOOD)
    rect(0, 800, W, 826, WOOD_D)
    for x in range(60, W, 190):
        capsule(x, 856, x - 26, 1006, 4, WOOD_D)
    # hanging lamps
    for lx in (118, 906):
        capsule(lx, 0, lx, 90, 5, WOOD_D)
        poly([(lx - 44, 148), (lx + 44, 148), (lx + 20, 90), (lx - 20, 90)], RED)
        ellipse(lx, 156, 25, 13, AMBER)

    # flour sack, lower left: squat sack, folded cuff, wheat label, spill
    poly([(118, 844), (246, 844), (262, 956), (102, 956)], (234, 216, 182))
    rect(110, 820, 254, 856, (208, 184, 142))
    ellipse(182, 902, 32, 32, CREAM)
    capsule(182, 926, 182, 878, 4, CRUST)
    for dy in (0, 14, 28):
        ellipse(170, 890 + dy, 11, 6, CRUST_L)
        ellipse(194, 890 + dy, 11, 6, CRUST_L)
    ellipse(318, 944, 96, 24, FLOUR)
    ellipse(262, 924, 58, 19, WHITE)
    # rolling pin, lower right
    capsule(748, 918, 916, 882, 24, (222, 172, 112))
    capsule(720, 924, 754, 916, 11, WOOD_D)
    capsule(910, 884, 946, 876, 11, WOOD_D)
    ellipse(826, 948, 84, 16, FLOUR)

    # soft shadow grounding the robot on the floorboards
    ellipse(516, 872, 190, 26, (140, 86, 50))
    ellipse(516, 868, 150, 20, (152, 96, 58))

    # ---- legs and feet, in front of the floor ----
    capsule(466, 756, 458, 836, 27, TEAL_D)
    capsule(566, 756, 580, 836, 27, TEAL_D)
    ellipse(442, 856, 56, 23, NAVY)
    ellipse(596, 856, 56, 23, NAVY)
    ellipse(442, 848, 56, 16, (54, 70, 98))
    ellipse(596, 848, 56, 16, (54, 70, 98))

    # ---- body: one clean rounded form ----
    rrect(376, 566, 656, 792, 78, TEAL)
    ellipse(516, 592, 128, 34, TEAL_L)
    # apron
    poly([(442, 584), (590, 584), (624, 776), (408, 776)], CREAM)
    capsule(446, 586, 476, 540, 9, CREAM)
    capsule(586, 586, 556, 540, 9, CREAM)
    rect(408, 748, 624, 776, (238, 220, 188))
    rrect(474, 682, 558, 748, 15, (240, 224, 192))
    capsule(516, 742, 516, 696, 5, CRUST)
    for dy in (0, 15, 30):
        ellipse(502, 710 + dy, 12, 7, CRUST_L)
        ellipse(530, 710 + dy, 12, 7, CRUST_L)
    # flour handprint on apron
    ellipse(466, 656, 23, 27, WHITE)
    for dx, dy in ((-22, -32), (-8, -40), (8, -40), (22, -30)):
        ellipse(466 + dx, 656 + dy, 7, 14, WHITE)
    for cx, cy, rx, ry in ((586, 720, 30, 14), (430, 728, 22, 11),
                           (578, 624, 18, 9)):
        ellipse(cx, cy, rx, ry, FLOUR)
    ellipse(516, 606, 14, 14, AMBER)

    # ---- arms OUTSIDE the silhouette, reaching up to the board ----
    capsule(392, 630, 292, 386, 32, TEAL_D)
    capsule(640, 630, 742, 398, 32, TEAL_D)
    ellipse(392, 630, 44, 44, TEAL)
    ellipse(640, 630, 44, 44, TEAL)
    ellipse(392, 630, 20, 20, TEAL_L)
    ellipse(640, 630, 20, 20, TEAL_L)

    # ---- head ----
    ellipse(348, 492, 28, 50, TEAL_D)
    ellipse(684, 492, 28, 50, TEAL_D)
    ellipse(348, 492, 14, 28, AMBER)
    ellipse(684, 492, 14, 28, AMBER)
    rrect(356, 382, 676, 596, 96, TEAL)
    ellipse(516, 410, 150, 40, TEAL_L)
    rrect(398, 424, 634, 562, 66, NAVY)
    # left eye wide and glowing; right eye squinting with pride
    ellipse(472, 490, 33, 41, AMBER)
    ellipse(472, 490, 18, 25, (255, 226, 150))
    ellipse(460, 474, 9, 12, WHITE)
    arc(576, 498, 35, 25, 200, 340, 11, AMBER)
    ellipse(430, 534, 25, 14, CORAL)
    ellipse(604, 534, 25, 14, CORAL)
    ellipse(516, 538, 23, 17, (255, 240, 220))
    ellipse(516, 530, 23, 11, NAVY)
    # flour cap + drips over the head
    ellipse(470, 394, 118, 38, FLOUR)
    ellipse(600, 402, 76, 30, WHITE)
    ellipse(398, 436, 30, 48, FLOUR)
    ellipse(642, 448, 23, 40, FLOUR)
    for cx, cy, r in ((516, 382, 20), (428, 380, 15), (616, 388, 14)):
        ellipse(cx, cy, r, r * 0.8, WHITE)

    # ---- lopsided sourdough first, board drawn over its base ----
    ellipse(470, 196, 252, 122, CRUST_D)
    ellipse(462, 184, 246, 118, CRUST)
    ellipse(408, 150, 168, 86, CRUST_L)
    ellipse(664, 248, 126, 82, CRUST)          # sagging right lobe
    ellipse(384, 124, 104, 42, (246, 198, 122))
    # scoring: three diagonal leaf slashes, pale dough inside
    for cx, cy in ((340, 168), (452, 144), (562, 164)):
        capsule(cx - 34, cy + 15, cx + 34, cy - 15, 11, DOUGH)
        capsule(cx - 22, cy + 10, cx + 22, cy - 10, 4, (252, 234, 200))
    # light flour dusting, small speckles only
    for cx, cy, rx, ry in ((318, 228, 32, 12), (540, 232, 38, 13),
                           (440, 268, 42, 12)):
        ellipse(cx, cy, rx, ry, (250, 236, 210))
    # steam curls rising off the fresh loaf
    for sx in (330, 478):
        arc(sx, 88, 22, 30, 280, 440, 6, (255, 248, 232))
        arc(sx + 6, 48, 16, 22, 100, 260, 5, (255, 248, 232))

    # ---- board, tilted hard, over the loaf base: sliding right ----
    poly([(188, 292), (846, 366), (838, 406), (180, 332)], WOOD)
    poly([(188, 292), (846, 366), (844, 382), (186, 308)], (198, 140, 86))
    ellipse(232, 316, 15, 9, WOOD_D)
    # sagging lobe spills over the board edge, one drip
    ellipse(716, 322, 62, 56, CRUST)
    ellipse(736, 372, 28, 38, CRUST_L)
    ellipse(712, 306, 32, 20, (246, 198, 122))
    # hands gripping the board edge
    ellipse(286, 360, 38, 32, TEAL)
    ellipse(748, 398, 38, 32, TEAL)
    for dx in (-20, 0, 20):
        ellipse(286 + dx, 336, 11, 14, TEAL_L)
        ellipse(748 + dx, 374, 11, 14, TEAL_L)
    # flour puffs in the air
    for cx, cy, r in ((168, 222, 17), (132, 306, 13), (872, 272, 16),
                      (836, 184, 11), (244, 124, 12)):
        ellipse(cx, cy, r, r * 0.75, FLOUR)


def write_png(path):
    scene()
    # box downsample 2x
    raw = bytearray()
    sw = W * S
    for y in range(H):
        raw.append(0)
        r0 = (2 * y) * sw * 3
        r1 = (2 * y + 1) * sw * 3
        for x in range(W):
            i0 = r0 + 6 * x; i1 = r1 + 6 * x
            raw.append((buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2)
            raw.append((buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4]) >> 2)
            raw.append((buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5]) >> 2)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)


if __name__ == "__main__":
    write_png(sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png")
