"""Deny Everything: The Cat on the Keyboard.

One-frame comedy picture drawn with a small pure-Python rasterizer
(standard library only) and written as a PNG to /output/entry.png.
Scene: a ginger cat caught sitting on a keyboard, one paw still
planted on the keys, huge innocent eyes denying everything, while
the monitor behind it glows with the gibberish it just typed.
"""

import math
import os
import struct
import zlib

W, H, SS = 1024, 768, 2
CW, CH = W * SS, H * SS
pixels = bytearray(CW * CH * 3)


def put(x, y, color):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        pixels[i], pixels[i + 1], pixels[i + 2] = color


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0 * SS), int(y1 * SS)):
        for x in range(int(x0 * SS), int(x1 * SS)):
            put(x, y, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        for x in range(int((cx - rx) * SS), int((cx + rx) * SS) + 1):
            dx = (x / SS - cx) / rx
            dy = (y / SS - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put(x, y, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def polygon(points, color):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    for y in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        for x in range(int(min(xs) * SS), int(max(xs) * SS) + 1):
            px, py = x / SS, y / SS
            inside = False
            j = len(points) - 1
            for i in range(len(points)):
                xi, yi = points[i]
                xj, yj = points[j]
                if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                put(x, y, color)


def thick_line(x0, y0, x1, y1, width, color):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * SS) + 1
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color)


def rounded_rect(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, color)


# Tiny 5x7 font for the gibberish on screen (only glyphs we need).
FONT = {
    "a": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "s": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "d": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "f": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "g": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "h": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "j": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "k": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "l": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    ";": ["00000", "01100", "01100", "00000", "01100", "01100", "00100"],
    " ": ["00000"] * 7,
}


def draw_text(x, y, text, scale, color):
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "1":
                    rect(cx + col * scale, y + row * scale,
                         cx + (col + 1) * scale, y + (row + 1) * scale, color)
        cx += 6 * scale


def scene():
    # Night room wall and desk.
    rect(0, 0, W, H, (38, 42, 66))
    rect(0, 560, W, H, (92, 62, 44))
    rect(0, 560, W, 578, (116, 80, 56))

    # Monitor with glowing gibberish.
    rounded_rect(150, 60, 874, 470, 26, (22, 24, 34))
    rect(178, 88, 846, 442, (168, 224, 255))
    rect(178, 88, 846, 140, (120, 190, 240))
    for i, line in enumerate([
        "asdfghjkl; asdf asdf",
        "jjjj kkkk llll ;;;;",
        "ghghgh ffff dddd ss",
        "asdkfjgh alskdjfh g",
        "hhhh jjjj asdfghjk;",
    ]):
        draw_text(205, 168 + i * 52, line, 5, (30, 70, 110))
    rect(472, 470, 552, 545, (22, 24, 34))
    rounded_rect(392, 540, 632, 566, 12, (22, 24, 34))

    # Keyboard across the desk, keys visible around the cat.
    rounded_rect(90, 612, 934, 748, 22, (48, 50, 64))
    for row in range(3):
        for col in range(14):
            kx = 122 + col * 58
            ky = 632 + row * 38
            if 330 < kx < 700 and row < 2:
                continue  # the cat is sitting on these
            rounded_rect(kx, ky, kx + 46, ky + 28, 6, (196, 202, 220))

    ginger = (240, 150, 62)
    ginger_dark = (214, 116, 40)
    cream = (255, 232, 196)

    # Tail curling out from behind the keyboard, tip flicking.
    thick_line(700, 660, 820, 690, 44, ginger)
    thick_line(820, 690, 880, 620, 40, ginger)
    circle(880, 612, 26, ginger_dark)

    # Body loafed on the keyboard.
    ellipse(512, 620, 205, 105, ginger)
    ellipse(512, 648, 150, 72, cream)
    for sx in (392, 452, 572, 632):
        thick_line(sx, 545, sx - 14, 596, 15, ginger_dark)

    # Front legs: one paw planted squarely on the keys (the evidence),
    # the other raised mid-denial.
    thick_line(420, 640, 392, 716, 52, ginger)
    ellipse(388, 722, 46, 26, cream)
    for tx in (362, 388, 414):
        thick_line(tx, 712, tx, 730, 5, ginger_dark)
    thick_line(612, 620, 700, 540, 48, ginger)
    ellipse(712, 528, 42, 36, cream)
    for tx, ty in ((688, 512), (712, 504), (736, 512)):
        circle(tx, ty, 11, (244, 150, 160))

    # Head: big, round, facing the viewer.
    polygon([(368, 330), (392, 196), (486, 272)], ginger)   # left ear
    polygon([(656, 330), (632, 196), (538, 272)], ginger)   # right ear
    polygon([(392, 308), (404, 232), (462, 278)], (244, 150, 160))
    polygon([(632, 308), (620, 232), (562, 278)], (244, 150, 160))
    ellipse(512, 408, 178, 152, ginger)
    ellipse(512, 478, 104, 72, cream)
    for sx in (452, 512, 572):
        thick_line(sx, 272, sx, 318, 14, ginger_dark)

    # Huge innocent eyes, looking straight at the accuser.
    for ex in (440, 584):
        ellipse(ex, 404, 47, 56, (255, 255, 255))
        ellipse(ex, 410, 30, 40, (66, 140, 84))
        ellipse(ex, 412, 15, 30, (18, 20, 24))
        circle(ex - 11, 388, 10, (255, 255, 255))
        circle(ex + 12, 428, 5, (255, 255, 255))
    # Raised worried brows: pure denial.
    thick_line(396, 330, 478, 312, 11, ginger_dark)
    thick_line(628, 330, 546, 312, 11, ginger_dark)

    # Tiny nose and a small flat "who, me?" mouth.
    polygon([(494, 468), (530, 468), (512, 488)], (232, 110, 128))
    thick_line(512, 488, 512, 502, 6, (150, 80, 60))
    thick_line(512, 502, 484, 512, 6, (150, 80, 60))
    thick_line(512, 502, 540, 512, 6, (150, 80, 60))

    # Whiskers.
    for wy, tilt in ((452, -16), (476, 0), (500, 16)):
        thick_line(428, wy, 300, wy + tilt, 5, (250, 244, 230))
        thick_line(596, wy, 724, wy + tilt, 5, (250, 244, 230))

    # Blush of guilt.
    ellipse(392, 472, 34, 18, (248, 170, 150))
    ellipse(632, 472, 34, 18, (248, 170, 150))


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += pixels[i]
                    g += pixels[i + 1]
                    b += pixels[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    scene()
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png")


if __name__ == "__main__":
    main()
