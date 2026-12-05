#!/usr/bin/env python3
"""Draw the Cutest Puppy — a code-drawn golden puppy sitting in a basket.

Pure Python stdlib. Deterministic: no randomness, no time, no network, no
absolute paths in output. Renders a 1024x1024 PNG to /output/entry.png
with 2x supersampling and a hand-rolled PNG encoder (zlib + struct).

Scene: a golden puppy with floppy ears and huge glossy eyes sits in a
woven basket on a warm rug, tiny paws draped over the rim, a red ball
and a little bone beside it, soft hearts floating in a sunny room.
"""

import math
import os
import struct
import zlib

W = H = 1024
SS = 2
SW = W * SS
SH = H * SS

buf = bytearray(SW * SH * 3)


def _blend(px, py, r, g, b, a):
    i = (py * SW + px) * 3
    ia = 255 - a
    buf[i] = (r * a + buf[i] * ia) // 255
    buf[i + 1] = (g * a + buf[i + 1] * ia) // 255
    buf[i + 2] = (b * a + buf[i + 2] * ia) // 255


def rect(x0, y0, x1, y1, col):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(SW, x1)
    y1 = min(SH, y1)
    if x1 <= x0 or y1 <= y0:
        return
    r, g, b = col
    row = bytes((r, g, b)) * (x1 - x0)
    for y in range(y0, y1):
        i = (y * SW + x0) * 3
        buf[i:i + len(row)] = row


def ell(cx, cy, rx, ry, col, alpha=None):
    """Filled ellipse, centre/radii in supersampled pixels."""
    r, g, b = col
    y0 = max(0, cy - ry)
    y1 = min(SH, cy + ry + 1)
    for y in range(y0, y1):
        dy = (y - cy) / ry
        t = 1.0 - dy * dy
        if t <= 0:
            continue
        dx = int(rx * math.sqrt(t))
        x0 = max(0, cx - dx)
        x1 = min(SW, cx + dx + 1)
        if alpha is None:
            row = bytes((r, g, b)) * (x1 - x0)
            i = (y * SW + x0) * 3
            buf[i:i + len(row)] = row
        else:
            for x in range(x0, x1):
                _blend(x, y, r, g, b, alpha)


def circ(cx, cy, rad, col, alpha=None):
    ell(cx, cy, rad, rad, col, alpha)


def poly(points, col):
    """Filled polygon, scanline fill, supersampled coords."""
    r, g, b = col
    ys = [p[1] for p in points]
    y0 = max(0, min(ys))
    y1 = min(SH, max(ys) + 1)
    n = len(points)
    for y in range(y0, y1):
        xs = []
        for i in range(n):
            x1, y1p = points[i]
            x2, y2p = points[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                xs.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            xa = max(0, int(xs[k]))
            xb = min(SW, int(xs[k + 1]) + 1)
            if xb > xa:
                row = bytes((r, g, b)) * (xb - xa)
                j = (y * SW + xa) * 3
                buf[j:j + len(row)] = row


def thick_line(x0, y0, x1, y1, rad, col):
    """Thick line as a chain of discs, supersampled coords."""
    dx = x1 - x0
    dy = y1 - y0
    steps = int(max(abs(dx), abs(dy)) / max(1, rad)) + 1
    for s in range(steps + 1):
        t = s / steps
        circ(int(x0 + dx * t), int(y0 + dy * t), rad, col)


def arc(cx, cy, rad, a0, a1, col, thick):
    n = max(4, int(abs(a1 - a0) * rad / max(1, thick)) + 1)
    for s in range(n + 1):
        a = a0 + (a1 - a0) * s / n
        circ(int(cx + rad * math.cos(a)), int(cy + rad * math.sin(a)),
             thick, col)


def heart(cx, cy, s, col, alpha=None):
    """Small heart centred at (cx, cy), size s, supersampled coords."""
    circ(cx - s // 2, cy - s // 4, s // 2, col, alpha)
    circ(cx + s // 2, cy - s // 4, s // 2, col, alpha)
    poly([(cx - s, cy - s // 6), (cx + s, cy - s // 6),
          (cx, cy + s)], col)


# ---------------------------------------------------------------- palette
SKY_TOP = (255, 243, 222)
SKY_BOT = (250, 214, 178)
GLOW = (255, 250, 235)
RUG = (222, 158, 110)
RUG_DARK = (205, 138, 92)
RUG_LIGHT = (240, 196, 152)
BASKET = (196, 141, 84)
BASKET_DARK = (168, 112, 60)
BASKET_LIGHT = (222, 172, 116)
FUR = (240, 180, 104)
FUR_DARK = (206, 138, 66)
FUR_LIGHT = (255, 224, 178)
EAR = (196, 124, 58)
EAR_IN = (232, 168, 110)
CREAM = (255, 240, 214)
PINK = (244, 158, 148)
PINK_SOFT = (248, 178, 168)
NOSE = (96, 58, 44)
EYE = (62, 40, 30)
WHITE = (255, 255, 255)
LINE = (150, 96, 58)
TONGUE = (242, 130, 130)
BALL = (224, 84, 72)
BALL_DARK = (192, 60, 52)
BONE = (252, 244, 228)

S = SS  # coords below are in 1024-space, multiplied by S


def draw():
    # ---- background: warm vertical gradient --------------------------
    for y in range(SH):
        t = y / (SH - 1)
        r = int(SKY_TOP[0] + (SKY_BOT[0] - SKY_TOP[0]) * t)
        g = int(SKY_TOP[1] + (SKY_BOT[1] - SKY_TOP[1]) * t)
        b = int(SKY_TOP[2] + (SKY_BOT[2] - SKY_TOP[2]) * t)
        row = bytes((r, g, b)) * SW
        i = y * SW * 3
        buf[i:i + len(row)] = row

    # ---- soft sun glow, upper left (wide + faint, no visible edge) ---
    ell(280 * S, 190 * S, 580 * S, 580 * S, GLOW, alpha=42)

    # ---- floating hearts ---------------------------------------------
    heart(836 * S, 176 * S, 26 * S, PINK_SOFT, alpha=200)
    heart(892 * S, 268 * S, 18 * S, PINK_SOFT, alpha=170)
    heart(160 * S, 300 * S, 16 * S, PINK_SOFT, alpha=150)

    # ---- rug: big soft ellipse along the bottom ----------------------
    ell(512 * S, 1080 * S, 760 * S, 330 * S, RUG)
    ell(512 * S, 1080 * S, 660 * S, 280 * S, RUG_LIGHT)
    ell(512 * S, 1080 * S, 560 * S, 230 * S, RUG)

    # ---- red ball, lower right (fully clear of the basket) -----------
    circ(884 * S, 896 * S, 58 * S, BALL)
    ell(884 * S, 896 * S, 58 * S, 19 * S, BALL_DARK)
    arc(884 * S, 896 * S, 43 * S, 3.4, 5.9, WHITE, 6 * S)
    circ(866 * S, 872 * S, 11 * S, WHITE, alpha=220)

    # ---- little bone, lower left (fully clear of the basket) ---------
    rect(96 * S, 906 * S, 192 * S, 930 * S, BONE)
    circ(96 * S, 918 * S, 16 * S, BONE)
    circ(108 * S, 902 * S, 13 * S, BONE)
    circ(108 * S, 934 * S, 13 * S, BONE)
    circ(192 * S, 918 * S, 16 * S, BONE)
    circ(180 * S, 902 * S, 13 * S, BONE)
    circ(180 * S, 934 * S, 13 * S, BONE)

    # ---- basket body (behind paws, in front of rug) ------------------
    # shorter, wider basket so it reads as a basket, not a barrel
    ell(512 * S, 768 * S, 288 * S, 190 * S, BASKET)
    rect(224 * S, 768 * S, 800 * S, 958 * S, BASKET)
    ell(512 * S, 958 * S, 288 * S, 52 * S, BASKET)
    # weave: two horizontal bands + soft vertical slats
    for y in (812, 884):
        rect(228 * S, y * S, 796 * S, (y + 12) * S, BASKET_DARK)
    for cx in range(268, 760, 56):
        rect(cx * S, 752 * S, (cx + 16) * S, 962 * S, BASKET_LIGHT)
    # rim: deeper opening so it reads as a basket mouth
    ell(512 * S, 756 * S, 300 * S, 66 * S, BASKET_DARK)
    ell(512 * S, 750 * S, 286 * S, 54 * S, BASKET_LIGHT)
    ell(512 * S, 750 * S, 250 * S, 38 * S, BASKET)

    # ---- floppy ears (behind head, hanging CLEAR of the head) --------
    # left ear: long droopy flap, outer edge bulging past the head
    poly([(352 * S, 296 * S), (268 * S, 360 * S), (238 * S, 480 * S),
          (258 * S, 606 * S), (312 * S, 640 * S), (356 * S, 560 * S),
          (372 * S, 420 * S), (372 * S, 320 * S)], EAR)
    ell(300 * S, 480 * S, 30 * S, 96 * S, EAR_IN, alpha=130)
    # right ear, mirrored
    poly([(672 * S, 296 * S), (756 * S, 360 * S), (786 * S, 480 * S),
          (766 * S, 606 * S), (712 * S, 640 * S), (668 * S, 560 * S),
          (652 * S, 420 * S), (652 * S, 320 * S)], EAR)
    ell(724 * S, 480 * S, 30 * S, 96 * S, EAR_IN, alpha=130)

    # ---- head: oversized, round --------------------------------------
    ell(512 * S, 440 * S, 252 * S, 228 * S, FUR)
    # forehead tuft: three soft spikes
    poly([(470 * S, 236 * S), (492 * S, 178 * S), (512 * S, 232 * S)], FUR)
    poly([(500 * S, 232 * S), (524 * S, 168 * S), (546 * S, 230 * S)], FUR)
    poly([(530 * S, 230 * S), (556 * S, 180 * S), (572 * S, 236 * S)], FUR_LIGHT)
    # cheek fluff
    ell(292 * S, 500 * S, 46 * S, 60 * S, FUR_LIGHT, alpha=140)
    ell(732 * S, 500 * S, 46 * S, 60 * S, FUR_LIGHT, alpha=140)

    # ---- muzzle ------------------------------------------------------
    ell(512 * S, 552 * S, 150 * S, 96 * S, CREAM)
    # blush
    ell(388 * S, 528 * S, 36 * S, 22 * S, PINK, alpha=120)
    ell(636 * S, 528 * S, 36 * S, 22 * S, PINK, alpha=120)

    # ---- eyes: huge, glossy, sweet -----------------------------------
    for cx in (404, 620):
        circ(cx * S, 420 * S, 48 * S, EYE)
        circ((cx - 16) * S, (420 - 18) * S, 17 * S, WHITE)
        circ((cx + 15) * S, (420 + 16) * S, 7 * S, WHITE)
        # tiny lower sparkle
        circ((cx - 4) * S, (420 + 26) * S, 4 * S, WHITE, alpha=200)
    # happy lower lids: gentle upward curve under each eye
    arc(404 * S, 436 * S, 52 * S, 0.35, 2.79, FUR_DARK, 4 * S)
    arc(620 * S, 436 * S, 52 * S, 0.35, 2.79, FUR_DARK, 4 * S)

    # ---- nose --------------------------------------------------------
    poly([(478 * S, 506 * S), (546 * S, 506 * S), (528 * S, 536 * S),
          (496 * S, 536 * S)], NOSE)
    ell(512 * S, 514 * S, 34 * S, 18 * S, NOSE)
    circ(500 * S, 510 * S, 7 * S, WHITE, alpha=200)

    # ---- mouth + tongue ----------------------------------------------
    # smile: two small upward arcs from the nose down
    arc(490 * S, 540 * S, 22 * S, 0.15, 2.9, LINE, 4 * S)
    arc(534 * S, 540 * S, 22 * S, 0.25, 3.0, LINE, 4 * S)
    # tongue peeking out, centre
    ell(512 * S, 596 * S, 30 * S, 34 * S, TONGUE)
    thick_line(512 * S, 576 * S, 512 * S, 606 * S, 3 * S, (214, 96, 96))

    # ---- whiskers -----------------------------------------------------
    for (x0, y0, x1, y1) in (
        (386, 528, 272, 500), (386, 546, 276, 546), (386, 564, 282, 590),
        (638, 528, 752, 500), (638, 546, 748, 546), (638, 564, 742, 590),
    ):
        thick_line(x0 * S, y0 * S, x1 * S, y1 * S, 3 * S, LINE)

    # ---- tiny paws draped over the basket rim ------------------------
    for cx in (392, 632):
        ell(cx * S, 742 * S, 74 * S, 52 * S, FUR_LIGHT)
        ell(cx * S, 728 * S, 74 * S, 40 * S, CREAM)
        # toe lines
        for dx in (-26, 0, 26):
            thick_line((cx + dx) * S, 732 * S, (cx + dx) * S, 764 * S,
                       3 * S, LINE)
        # paw pads hint
        ell(cx * S, 764 * S, 20 * S, 10 * S, PINK, alpha=90)


def downsample():
    rows = []
    for y in range(H):
        src0 = (2 * y) * SW * 3
        src1 = (2 * y + 1) * SW * 3
        out = bytearray(W * 3)
        for x in range(W):
            i0 = src0 + x * 6
            i1 = src1 + x * 6
            o = x * 3
            out[o] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3] + 2) // 4
            out[o + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] +
                          buf[i1 + 4] + 2) // 4
            out[o + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] +
                          buf[i1 + 5] + 2) // 4
        rows.append(bytes(out))
    return rows


def write_png(rows, path):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = b"".join(b"\x00" + r for r in rows)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
           chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    rows = downsample()
    os.makedirs("/output", exist_ok=True)
    n = write_png(rows, "/output/entry.png")
    print("wrote /output/entry.png", n, "bytes", W, "x", H)


if __name__ == "__main__":
    main()
