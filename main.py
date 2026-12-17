#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

A big orange cat sits on the keyboard, one paw planted on the keys,
the other raised in flat denial, eyes sliding sideways toward the
monitor full of gibberish it definitely did not type.

Pure standard library. Renders entry.png at 1024x1024 with 2x
supersampling so the bold flat shapes stay clean at thumbnail size.
No text anywhere: the screen shows code-shaped bars, not words.
"""
import os
import struct
import zlib

SS = 2                      # supersample factor
W = H = 1024 * SS
px = bytearray(W * H * 3)

NAVY_TOP = (24, 38, 66)
NAVY_BOT = (13, 20, 38)
FRAME = (36, 44, 64)
SCREEN = (178, 226, 252)
SCREEN_BOT = (128, 196, 240)
INK = (26, 62, 88)
CURSOR = (235, 80, 80)
DESK = (54, 44, 60)
KEYBOARD = (206, 213, 226)
KEYBOARD_EDGE = (148, 158, 176)
KEY = (240, 243, 249)
ORANGE = (246, 156, 62)
ORANGE_DARK = (215, 117, 33)
CREAM = (255, 241, 216)
PINK = (245, 141, 161)
BLUSH = (248, 168, 168)
DARK = (42, 32, 30)
WHITE = (255, 255, 255)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i:i + 3] = bytes(color)
        else:
            for k in range(3):
                px[i + k] = int(px[i + k] * (1 - alpha) + color[k] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        span = rx * (1 - ((y - cy) / ry) ** 2) ** 0.5 if abs(y - cy) < ry else 0
        for x in range(int(cx - span), int(cx + span) + 1):
            blend(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def polygon(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, color, alpha)


def thick_line(x1, y1, x2, y2, width, color, alpha=1.0):
    r = width / 2
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1
    for y in range(int(min(y1, y2) - r), int(max(y1, y2) + r) + 1):
        for x in range(int(min(x1, x2) - r), int(max(x1, x2) + r) + 1):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
            if (x - x1 - t * dx) ** 2 + (y - y1 - t * dy) ** 2 <= r * r:
                blend(x, y, color, alpha)


def rounded(x0, y0, x1, y1, rad, color, alpha=1.0):
    rect(x0 + rad, y0, x1 - rad, y1, color, alpha)
    rect(x0, y0 + rad, x1, y1 - rad, color, alpha)
    for cx, cy in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad),
                   (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
        circle(cx, cy, rad, color, alpha)


def S(v):
    """Scale a 1024-space coordinate into supersampled space."""
    return int(v * SS)


def scene():
    # Night-room backdrop with a soft glow behind the monitor.
    for y in range(H):
        t = y / H
        rect(0, y, W, y + 1,
             tuple(int(NAVY_TOP[k] + (NAVY_BOT[k] - NAVY_TOP[k]) * t)
                   for k in range(3)))
    ellipse(S(350), S(280), S(430), S(305), SCREEN, 0.15)
    ellipse(S(350), S(280), S(305), S(215), SCREEN, 0.13)

    # Monitor: frame, glowing screen, stand.
    rounded(S(64), S(64), S(636), S(486), S(26), FRAME)
    for y in range(S(92), S(458)):
        t = (y - S(92)) / S(366)
        rect(S(92), y, S(608), y + 1,
             tuple(int(SCREEN[k] + (SCREEN_BOT[k] - SCREEN[k]) * t)
                   for k in range(3)))
    rect(S(300), S(486), S(400), S(540), FRAME)
    rounded(S(230), S(532), S(470), S(562), S(12), FRAME)

    # Gibberish "code" the cat absolutely did not type: bars, not text.
    rows = [(130, [46, 30, 58, 24, 40]), (182, [30, 62, 26, 48, 34, 22]),
            (234, [70, 26, 26, 54, 30]), (286, [24] * 7),
            (338, [52, 38, 66, 28, 44])]
    for y, widths in rows:
        x = 128
        for w in widths:
            rounded(S(x), S(y), S(x + w), S(y + 22), S(9), INK, 0.85)
            x += w + 18
    rounded(S(128), S(392), S(150), S(430), S(4), CURSOR)
    rounded(S(168), S(398), S(330), S(420), S(9), INK, 0.85)

    # Desk and the keyboard, seen in rough perspective.
    rect(0, S(880), W, H, DESK)
    ellipse(S(512), S(990), S(530), S(95), (0, 0, 0), 0.25)
    polygon([(S(120), H), (S(820), H), (S(700), S(690)), (S(250), S(690))],
            KEYBOARD)
    polygon([(S(120), H), (S(820), H), (S(800), S(972)), (S(150), S(972))],
            KEYBOARD_EDGE)
    for row in range(4):
        y0 = 716 + row * 66
        kw = 52 + row * 7
        for col in range(8):
            x0 = 268 - row * 26 + col * (kw + 12)
            if x0 + kw > 830 - row * 4:
                break
            color = CURSOR if (row, col) in ((2, 3), (3, 3)) else KEY
            rounded(S(x0), S(y0), S(x0 + kw), S(y0 + 46), S(9), color)
    rounded(S(330), S(958), S(640), S(1002), S(10), KEY)

    # Striped tail sweeping across the keys.
    for i in range(27):
        t = i / 26
        cx = 520 - 335 * t
        cy = 982 - 98 * t ** 1.6 + 22 * t ** 3
        circle(S(cx), S(cy), S(34),
               ORANGE_DARK if i % 6 in (3, 4) else ORANGE)

    # Body and cream belly.
    ellipse(S(712), S(790), S(238), S(262), ORANGE)
    ellipse(S(700), S(848), S(138), S(168), CREAM)
    for dx in (-150, -70, 90, 165):
        thick_line(S(712 + dx), S(640 + abs(dx) // 3),
                   S(712 + dx * 1.12), S(730 + abs(dx) // 3),
                   S(17), ORANGE_DARK, 0.75)

    # Left paw planted squarely on the keyboard, with a soft contact
    # shadow so it reads as pressing the keys down, not floating.
    ellipse(S(470), S(918), S(96), S(30), (60, 66, 84), 0.35)
    thick_line(S(615), S(795), S(478), S(878), S(84), ORANGE)
    ellipse(S(462), S(892), S(70), S(46), ORANGE)
    for dx in (-36, 0, 36):
        thick_line(S(462 + dx), S(864), S(462 + dx), S(896), S(7), ORANGE_DARK)

    # Right paw raised in denial, pink pads to the viewer.
    thick_line(S(855), S(770), S(905), S(640), S(80), ORANGE)
    ellipse(S(912), S(600), S(62), S(74), ORANGE)
    ellipse(S(912), S(624), S(30), S(34), PINK)
    for dx, dy in ((-38, -34), (0, -48), (38, -34)):
        ellipse(S(912 + dx), S(600 + dy), S(15), S(19), PINK)
    # Short motion ticks beside the raised paw: the universal
    # "no no no" wave, readable even at thumbnail size.
    for x1, y1, x2, y2 in ((982, 540, 1006, 512), (992, 600, 1018, 592),
                           (982, 660, 1006, 684)):
        thick_line(S(x1), S(y1), S(x2), S(y2), S(10), WHITE, 0.8)

    # Ears, then the big round head.
    polygon([(S(566), S(330)), (S(596), S(168)), (S(692), S(282))], ORANGE)
    polygon([(S(858), S(330)), (S(828), S(168)), (S(732), S(282))], ORANGE)
    polygon([(S(592), S(306)), (S(610), S(216)), (S(662), S(282))], PINK)
    polygon([(S(832), S(306)), (S(814), S(216)), (S(762), S(282))], PINK)
    circle(S(712), S(440), S(196), ORANGE)
    for dx in (-64, 0, 64):
        thick_line(S(712 + dx), S(262), S(712 + dx), S(322),
                   S(16), ORANGE_DARK, 0.8)

    # Muzzle, blush, nose, small denying mouth.
    ellipse(S(712), S(545), S(108), S(74), CREAM)
    ellipse(S(640), S(520), S(44), S(26), BLUSH, 0.55)
    ellipse(S(784), S(520), S(44), S(26), BLUSH, 0.55)
    polygon([(S(690), S(516)), (S(734), S(516)), (S(712), S(540))], PINK)
    thick_line(S(712), S(540), S(712), S(556), S(6), DARK)
    thick_line(S(712), S(556), S(688), S(570), S(6), DARK)
    thick_line(S(712), S(556), S(736), S(570), S(6), DARK)

    # Innocent side-eye, pupils slid toward the monitor.
    for cx in (632, 792):
        ellipse(S(cx), S(438), S(52), S(62), WHITE)
        circle(S(cx - 26), S(446), S(21), DARK)
        circle(S(cx - 33), S(438), S(7), WHITE)
        thick_line(S(cx - 46), S(352), S(cx + 40), S(338), S(11), ORANGE_DARK)

    # Whiskers.
    for dy, tilt in ((-16, -26), (8, 0), (32, 28)):
        thick_line(S(600), S(528 + dy), S(452), S(528 + dy + tilt),
                   S(6), WHITE, 0.85)
        thick_line(S(824), S(528 + dy), S(972), S(528 + dy + tilt),
                   S(6), WHITE, 0.85)

    # One guilty sweat drop.
    polygon([(S(928), S(300)), (S(902), S(362)), (S(954), S(362))], SCREEN)
    circle(S(928), S(364), S(27), SCREEN)
    circle(S(918), S(356), S(8), WHITE)


def downsample():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        for x in range(1024):
            i = (y * 1024 + x) * 3
            for k in range(3):
                total = 0
                for dy in range(SS):
                    base = ((y * SS + dy) * W + x * SS) * 3 + k
                    for dx in range(SS):
                        total += px[base + dx * 3]
                out[i + k] = total // (SS * SS)
    return bytes(out)


def write_png(path, rgb, size=1024):
    raw = b"".join(b"\x00" + rgb[y * size * 3:(y + 1) * size * 3]
                   for y in range(size))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    scene()
    rgb = downsample()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, rgb)
    print(f"entry.png 1024x1024 {size} bytes")


if __name__ == "__main__":
    main()
