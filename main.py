#!/usr/bin/env python3
"""Draw a 1024x1024 newspaper front page for Thursday 3 December 2026.

Pure standard library: a tiny 5x7 bitmap font, rectangle/circle/line
primitives on an RGB buffer, and a hand-written PNG encoder.
"""
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)

CREAM = (246, 240, 224)
INK = (24, 24, 30)
RED = (178, 34, 34)
NAVY = (28, 52, 96)
TEAL = (16, 110, 110)
GOLD = (196, 140, 30)
GREY = (90, 90, 96)
WHITE = (255, 255, 255)
SKY = (170, 205, 230)
SEA = (40, 110, 160)
SAND = (232, 205, 150)

FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": ["....."] * 7,
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", "#...."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "%": ["##..#", "##.#.", "...#.", "..#..", ".#...", ".#.##", "#..##"],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
}


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x, y, w, h, c):
    for yy in range(max(0, y), min(H, y + h)):
        base = yy * W * 3
        row = bytes(c) * w
        px[base + x * 3: base + (x + w) * 3] = row


def frame(x, y, w, h, c, t=3):
    rect(x, y, w, t, c)
    rect(x, y + h - t, w, t, c)
    rect(x, y, t, h, c)
    rect(x + w - t, y, t, h, c)


def circle(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                put(xx, yy, c)


def line(x0, y0, x1, y1, c, t=3):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        rect(x - t // 2, y - t // 2, t, t, c)


def text(x, y, s, scale, c=INK):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "#":
                    rect(cx + gx * scale, y + gy * scale, scale, scale, c)
        cx += 6 * scale
    return cx


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def centered(y, s, scale, c=INK):
    text((W - text_w(s, scale)) // 2, y, s, scale, c)


def wrap(s, max_chars):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > max_chars:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def panel(x, y, w, h, kicker, head, body, accent):
    rect(x, y, w, h, WHITE)
    frame(x, y, w, h, INK, 3)
    rect(x, y, w, 34, accent)
    text(x + 14, y + 8, kicker, 3, WHITE)
    yy = y + 48
    for ln in wrap(head, (w - 28) // 24):
        text(x + 14, yy, ln, 4, INK)
        yy += 36
    yy += 4
    for ln in wrap(body, (w - 28) // 18):
        text(x + 14, yy, ln, 3, GREY)
        yy += 27


def draw():
    rect(0, 0, W, H, CREAM)
    # Masthead
    centered(26, "THE WORLD TODAY", 11, INK)
    rect(40, 118, W - 80, 5, INK)
    rect(40, 130, W - 80, 52, RED)
    centered(140, "THURSDAY 3 DECEMBER 2026", 5, WHITE)
    # Lead story: Kyiv
    x, y, w, h = 40, 200, W - 80, 252
    rect(x, y, w, h, WHITE)
    frame(x, y, w, h, INK, 4)
    rect(x, y, w, 38, NAVY)
    text(x + 16, y + 9, "UKRAINE - KYIV", 3, WHITE)
    text(x + 16, y + 56, "DRONE HITS BY", 6, INK)
    text(x + 16, y + 108, "GERMAN EMBASSY", 6, INK)
    for i, ln in enumerate(wrap(
            "Russian strikes killed 8 in Kyiv, 24 across Ukraine. "
            "Embassy facade damaged; staff unhurt.", 32)):
        text(x + 16, y + 170 + i * 27, ln, 3, GREY)
    # skyline + drone illustration, right side
    ix = x + 660
    rect(ix, y + 56, 250, 150, SKY)
    for bx, bh in [(0, 70), (45, 105), (95, 60), (140, 95), (195, 75)]:
        rect(ix + bx, y + 206 - bh, 40, bh, NAVY)
    circle(ix + 185, y + 92, 26, GOLD)
    circle(ix + 185, y + 92, 15, RED)
    line(ix + 60, y + 70, ix + 165, y + 88, INK, 4)
    rect(ix + 42, y + 58, 36, 12, INK)
    rect(ix + 52, y + 48, 16, 10, INK)
    # Grid of four stories
    panel(40, 470, 462, 238, "ASIA - BEIJING",
          "KIM'S FIRST STATE VISIT TO CHINA",
          "Kim Jong Un met Xi Jinping: first state visit by a North "
          "Korean leader in 44 years.",
          TEAL)
    panel(522, 470, 462, 238, "AFRICA - ATLANTIC",
          "MIGRANT BOAT TRAGEDY",
          "Over 100 feared dead as a Senegal boat bound for Spain "
          "capsized off Mauritania.", SEA)
    panel(40, 726, 462, 238, "CLIMATE - COPERNICUS",
          "NOVEMBER FIRST +2C MONTH",
          "November averaged 2.05C above pre-industrial levels, "
          "first month over 2C on record.", RED)
    panel(522, 726, 462, 238, "INDIA - PARLIAMENT",
          "SEATS BILL PASSES 363-166",
          "Lok Sabha backed 50% more seats and 33% women's "
          "reservation in legislatures.", GOLD)
    # Bottom strip: US / markets
    rect(40, 978, W - 80, 34, INK)
    centered(986, "US MINERS PAY GRID COSTS - GOLD $3630S BTC $59-61K", 3, WHITE)


def png_bytes():
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += px[yy * W * 3:(yy + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png_bytes())


if __name__ == "__main__":
    main()
