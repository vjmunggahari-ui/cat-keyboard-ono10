#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

A judged picture bounty: one frame, one joke. A huge orange tabby sits
ON the keyboard, one paw still planted on glowing keys, the other paw
raised in a shrug, halo tilted, eyes sliding sideways at the viewer --
while the monitor behind glows with the gibberish it just typed and a
green SENT pill says the message already went out.

Pure standard library: shapes are rasterised by scanline span-fill at
2x supersampling, downsampled, and written as a PNG via zlib/struct.
Deterministic: no network, no randomness, no clock.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2                      # supersampling factor
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)

# ---------------------------------------------------------------- palette
INK    = (24, 18, 38)       # thick outline / deepest shadow
ROOM   = (26, 24, 58)       # dark room
ROOM2  = (38, 34, 84)
GLOW   = (64, 78, 140)
BEZEL  = (18, 20, 44)
SCREEN = (168, 236, 240)    # glowing screen
SCREEN2 = (214, 250, 248)
TEAL   = (10, 92, 104)      # gibberish ink
GREEN  = (34, 196, 110)
DESK   = (52, 36, 72)
KBBASE = (34, 34, 66)
KEY    = (226, 232, 248)
KEY2   = (176, 188, 224)
KEYHOT = (255, 190, 60)     # keys glowing under the paw
KEYHOT2 = (255, 120, 70)
FUR    = (246, 150, 54)     # orange tabby
FUR_D  = (214, 104, 30)
STRIPE = (176, 76, 22)
CREAM  = (255, 238, 214)
PINK   = (250, 130, 150)
PINK_D = (232, 84, 116)
WHITE  = (255, 255, 255)
GOLD   = (255, 208, 64)
RED    = (238, 70, 80)


# ---------------------------------------------------------------- raster
def _span(y, x0, x1, col):
    if y < 0 or y >= SH:
        return
    x0 = max(0, x0)
    x1 = min(SW - 1, x1)
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def poly(pts, col):
    """Scanline polygon fill. pts in final-image coordinates."""
    p = [(x * SS, y * SS) for x, y in pts]
    ys = [q[1] for q in p]
    y0, y1 = max(0, int(min(ys))), min(SH - 1, int(max(ys)))
    n = len(p)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            ax, ay = p[i]
            bx, by = p[(i + 1) % n]
            if (ay <= yc < by) or (by <= yc < ay):
                xs.append(ax + (yc - ay) * (bx - ax) / (by - ay))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(y, int(math.ceil(xs[i] - 0.5)), int(math.floor(xs[i + 1] - 0.5)), col)


def ellipse(cx, cy, rx, ry, col, rot=0.0, seg=56):
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(seg):
        t = 2 * math.pi * i / seg
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
    poly(pts, col)


def rrect(x, y, w, h, r, col, rot=0.0):
    cx, cy = x + w / 2, y + h / 2
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for ccx, ccy, start in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0),
                            (x + r, y + h - r, 90), (x + r, y + r, 180)):
        for k in range(5):
            t = math.radians(start + 90 * k / 4)
            px, py = ccx + r * math.cos(t), ccy + r * math.sin(t)
            dx, dy = px - cx, py - cy
            pts.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
    poly(pts, col)


def line(x0, y0, x1, y1, width, col):
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * width / 2, dx / ln * width / 2
    poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
          (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], col)
    ellipse(x0, y0, width / 2, width / 2, col, seg=20)
    ellipse(x1, y1, width / 2, width / 2, col, seg=20)


def polyline(pts, width, col):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        line(x0, y0, x1, y1, width, col)


def arc(cx, cy, rx, ry, a0, a1, width, col, rot=0.0):
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    steps = max(8, int(abs(a1 - a0) / 6))
    for i in range(steps + 1):
        t = math.radians(a0 + (a1 - a0) * i / steps)
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
    polyline(pts, width, col)


def heart(cx, cy, s, col):
    pts = []
    for i in range(41):
        t = 2 * math.pi * i / 40
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * s / 16, cy - y * s / 16))
    poly(pts, col)


# ---------------------------------------------------------------- 5x7 font
FONT = {
 'A': "01110 10001 10001 11111 10001 10001 10001",
 'B': "11110 10001 10001 11110 10001 10001 11110",
 'C': "01110 10001 10000 10000 10000 10001 01110",
 'D': "11100 10010 10001 10001 10001 10010 11100",
 'E': "11111 10000 10000 11110 10000 10000 11111",
 'F': "11111 10000 10000 11110 10000 10000 10000",
 'G': "01110 10001 10000 10111 10001 10001 01111",
 'H': "10001 10001 10001 11111 10001 10001 10001",
 'I': "01110 00100 00100 00100 00100 00100 01110",
 'J': "00111 00010 00010 00010 00010 10010 01100",
 'K': "10001 10010 10100 11000 10100 10010 10001",
 'L': "10000 10000 10000 10000 10000 10000 11111",
 'M': "10001 11011 10101 10101 10001 10001 10001",
 'N': "10001 11001 10101 10011 10001 10001 10001",
 'O': "01110 10001 10001 10001 10001 10001 01110",
 'P': "11110 10001 10001 11110 10000 10000 10000",
 'Q': "01110 10001 10001 10001 10101 10010 01101",
 'R': "11110 10001 10001 11110 10100 10010 10001",
 'S': "01111 10000 10000 01110 00001 00001 11110",
 'T': "11111 00100 00100 00100 00100 00100 00100",
 'U': "10001 10001 10001 10001 10001 10001 01110",
 'V': "10001 10001 10001 10001 10001 01010 00100",
 'W': "10001 10001 10001 10101 10101 10101 01010",
 'X': "10001 01010 00100 00100 00100 01010 10001",
 'Y': "10001 01010 00100 00100 00100 00100 00100",
 'Z': "11111 00001 00010 00100 01000 10000 11111",
 ';': "00000 00100 00100 00000 00100 00100 01000",
 ',': "00000 00000 00000 00000 00100 00100 01000",
 '[': "00111 00010 00010 00010 00010 00010 00111",
 ']': "11100 01000 01000 01000 01000 01000 11100",
 '!': "00100 00100 00100 00100 00100 00000 00100",
 "'": "00100 00100 01000 00000 00000 00000 00000",
 ' ': "00000 00000 00000 00000 00000 00000 00000",
}


def text(s, x, y, cell, col, spacing=1.35):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' ']).split()
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == '1':
                    rrect(cx + c * cell, y + r * cell, cell * 0.92, cell * 0.92,
                          cell * 0.25, col)
        cx += cell * 5 * spacing
    return cx


# ---------------------------------------------------------------- scene
def draw():
    # room: vertical gradient bands + screen glow halo
    for i in range(32):
        t = i / 31
        col = tuple(int(ROOM[c] + (ROOM2[c] - ROOM[c]) * t) for c in range(3))
        rrect(0, i * 32, W, 34, 0, col)
    for r, col in ((560, (46, 48, 104)), (470, GLOW), (390, (84, 104, 164))):
        ellipse(512, 300, r, r * 0.72, col)

    # ---- monitor (behind the cat, upper frame) ----
    rrect(56, 34, 912, 452, 36, INK)
    rrect(70, 48, 884, 424, 28, BEZEL)
    rrect(96, 74, 832, 372, 18, SCREEN)
    rrect(96, 74, 832, 120, 18, SCREEN2)          # top sheen
    # window dots
    for i, col in enumerate((RED, GOLD, GREEN)):
        ellipse(132 + i * 40, 104, 13, 13, col)
    # gibberish the cat typed (big, legible glyphs)
    text("ASDFGHJKL;;;", 128, 140, 7.2, TEAL)
    text("QWERTYUIOP[]", 128, 214, 7.2, TEAL)
    text("ZXCVBNM,,,,,", 128, 288, 7.2, TEAL)
    text("ASDF ASDF", 128, 362, 7.2, (70, 150, 160))
    # gibberish continues on the right of the head, still visible
    text("JKL;;", 700, 220, 6.4, TEAL)
    text("NM,,,", 700, 294, 6.4, TEAL)
    # twist: it already SENT, with a heart (top-right, nothing covers it)
    rrect(656, 88, 248, 84, 42, INK)
    rrect(664, 96, 232, 68, 34, GREEN)
    text("SENT!", 694, 114, 5.4, WHITE)
    heart(862, 132, 26, WHITE)
    # monitor stand (mostly hidden by cat)
    poly([(462, 486), (562, 486), (596, 560), (428, 560)], BEZEL)

    # ---- tail curling out on the right, striped ----
    tail = [(806, 912), (936, 896), (986, 796), (962, 676), (896, 622)]
    polyline(tail, 72, INK)
    polyline(tail, 54, FUR)
    for tx, ty in ((958, 848), (980, 748), (940, 656)):
        line(tx - 24, ty + 16, tx + 20, ty - 22, 16, STRIPE)
    ellipse(896, 622, 27, 27, FUR_D)              # dark tail tip

    # ---- body (huge, fills the frame) ----
    ellipse(512, 690, 318, 300, INK)
    ellipse(512, 682, 300, 284, FUR)
    ellipse(512, 760, 178, 196, CREAM)            # belly
    for sx, sy, rot in ((300, 600, 30), (724, 600, -30), (284, 700, 18), (740, 700, -18)):
        ellipse(sx, sy, 56, 17, STRIPE, rot=rot)  # body stripes

    # ---- raised shrug paw (viewer right, beside the head) ----
    line(742, 640, 856, 470, 104, INK)
    line(742, 640, 856, 470, 84, FUR)
    ellipse(872, 428, 76, 84, INK, rot=-14)
    ellipse(872, 428, 64, 72, FUR, rot=-14)
    ellipse(872, 452, 34, 27, PINK)               # main pad
    for px, py in ((826, 398), (858, 382), (892, 384), (918, 404)):
        ellipse(px, py, 15, 19, PINK)             # toe beans

    # ---- head, tilted, ears slightly back ----
    # ears first (flattened outward = caught, guilty)
    poly([(286, 330), (196, 128), (420, 196)], INK)
    poly([(738, 330), (828, 128), (604, 196)], INK)
    poly([(292, 312), (222, 158), (402, 206)], FUR)
    poly([(732, 312), (802, 158), (622, 206)], FUR)
    poly([(292, 282), (252, 186), (368, 216)], PINK)
    poly([(732, 282), (772, 186), (656, 216)], PINK)
    ellipse(512, 428, 306, 258, INK, rot=-5)
    ellipse(512, 420, 290, 243, FUR, rot=-5)
    # forehead stripes
    for sx, sy, rot in ((424, 226, -14), (512, 212, 0), (600, 226, 14)):
        ellipse(sx, sy, 15, 34, STRIPE, rot=rot)
    for sx, sy, rot in ((262, 452, 72), (272, 522, 60), (762, 452, -72), (752, 522, -60)):
        ellipse(sx, sy, 44, 14, STRIPE, rot=rot)  # cheek stripes
    # muzzle
    ellipse(512, 548, 168, 104, CREAM, rot=-5)
    # nose + tiny "who, me?" mouth
    poly([(478, 512), (546, 512), (512, 550)], PINK_D)
    arc(480, 552, 34, 26, 15, 165, 9, INK)
    arc(544, 552, 34, 26, 15, 165, 9, INK)
    ellipse(512, 606, 17, 21, INK)                # little o of denial
    ellipse(512, 606, 9, 13, PINK_D)
    # whiskers
    for wy, tilt in ((520, -26), (552, 0), (584, 26)):
        line(392, wy, 176, wy + tilt, 8, WHITE)
        line(632, wy, 848, wy + tilt, 8, WHITE)
    # HUGE wide eyes, pupils slid sideways at the viewer
    for ex in (392, 632):
        ellipse(ex, 404, 84, 96, INK)
        ellipse(ex, 404, 74, 86, WHITE)
        ellipse(ex - 30, 392, 36, 46, INK)        # pupil looking left/up
        ellipse(ex - 42, 372, 13, 17, WHITE)      # highlight
        ellipse(ex - 14, 420, 7, 9, WHITE)
    # raised innocent brows
    arc(392, 314, 70, 38, 198, 332, 12, INK)
    arc(632, 314, 70, 38, 208, 342, 12, INK)
    # blush of guilt
    ellipse(306, 548, 44, 24, PINK, rot=-12)
    ellipse(718, 548, 44, 24, PINK, rot=12)
    # tilted halo = "I did nothing"
    arc(512, 128, 118, 34, 0, 360, 26, INK, rot=-9)
    arc(512, 128, 118, 34, 0, 360, 15, GOLD, rot=-9)

    # ---- keyboard in front, cat sitting on it ----
    poly([(88, 756), (936, 756), (1024, 1024), (0, 1024)], INK)
    poly([(104, 770), (920, 770), (1002, 1024), (22, 1024)], KBBASE)
    rows = [(792, 46), (852, 52), (918, 58)]      # (y, key height), perspective
    hot = {(1, 0), (1, 1), (2, 0), (2, 1), (2, 2)}   # glowing around planted paw
    for ri, (ry, kh) in enumerate(rows):
        spread = 1.0 + ri * 0.10
        n = 11
        kw = 66 * spread
        total = n * kw + (n - 1) * 12 * spread
        x = 512 - total / 2 + (ri % 2) * 18
        for ki in range(n):
            col = KEYHOT if (ri, ki) in hot else (KEY if (ki + ri) % 3 else KEY2)
            if (ri, ki) == (2, 1):
                col = KEYHOT2
            rrect(x, ry, kw, kh, 10, col)
            rrect(x + 7, ry + 6, kw - 14, 10, 5, WHITE if col == KEY else col)
            x += kw + 12 * spread
    # spacebar row
    rrect(120, 988, 150, 30, 9, KEY2)
    rrect(292, 988, 440, 30, 9, KEY)
    rrect(754, 988, 150, 30, 9, KEY2)

    # haunches spilling over the keyboard sides
    ellipse(238, 852, 128, 104, INK, rot=18)
    ellipse(238, 846, 112, 90, FUR, rot=18)
    ellipse(786, 852, 128, 104, INK, rot=-18)
    ellipse(786, 846, 112, 90, FUR, rot=-18)

    # ---- planted paw, still pressing the glowing keys ----
    ellipse(322, 922, 138, 48, KEYHOT)            # amber glow spilling from under paw
    line(392, 700, 330, 862, 108, INK)
    line(392, 700, 330, 862, 88, FUR)
    ellipse(322, 892, 96, 62, INK, rot=-8)
    ellipse(322, 888, 84, 52, FUR, rot=-8)
    for tx in (272, 322, 372):                    # toe separations
        line(tx, 858, tx - 6, 906, 8, STRIPE)
    # impact ticks where the paw slams the keys
    for mx, my, ang in ((196, 806, -42), (452, 806, 42), (322, 770, 0)):
        a = math.radians(ang)
        line(mx, my, mx + 44 * math.sin(a), my - 44 * math.cos(a), 11, GOLD)
    # other front paw resting innocently on the right keys
    line(640, 712, 700, 880, 100, INK)
    line(640, 712, 700, 880, 80, FUR)
    ellipse(706, 906, 88, 56, INK, rot=8)
    ellipse(706, 902, 76, 47, FUR, rot=8)
    for tx in (662, 706, 750):
        line(tx, 876, tx + 6, 920, 8, STRIPE)


# ---------------------------------------------------------------- output
def write_png(path):
    # box downsample SS x SS -> 1024x1024
    raw = bytearray()
    for y in range(H):
        raw.append(0)                             # filter: none
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * SW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    for target in ("/output/entry.png", os.path.join("output", "entry.png")):
        try:
            os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
            write_png(target)
            print("wrote", target)
            return
        except OSError:
            continue
    raise SystemExit("no writable output path")


if __name__ == "__main__":
    main()
