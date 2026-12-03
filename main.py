#!/usr/bin/env python3
"""Deterministic world-news summary image for make.fun bounty
"Sum up 3 December's world news in one image".

Python 3.13 standard library ONLY. No Pillow, no network, no external
files, no font files. The PNG is encoded by hand (zlib + struct) and
all text is drawn with a hand-coded 5x7 bitmap font.

Run:  python3 main.py
Output: /output/entry.png if /output exists / is creatable,
        otherwise ./output/entry.png
The output is byte-identical on every run.
"""

import os
import struct
import zlib
from pathlib import Path

W, H = 1024, 1024

# ---------------------------------------------------------------- colours
PAPER = (246, 241, 231)
NAVY = (15, 42, 68)
NAVY_LIGHT = (24, 58, 90)
GOLD = (201, 162, 39)
WHITE = (255, 255, 255)
INK = (24, 28, 34)
GREY = (90, 96, 104)
LIGHT_GREY = (222, 218, 208)
TILE_BG = (255, 255, 255)
FOOTER_BG = (232, 228, 218)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 characters, '#' = ink, '.' = blank.
_G = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}
# Normalise: lowercase maps to uppercase (all copy is set in caps).
for _ch in list(_G):
    _G.setdefault(_ch.lower(), _G[_ch])
FONT = _G


def text_width(text, scale):
    """Pixel width of text at the given scale (6 units per char)."""
    return len(text) * 6 * scale - scale if text else 0


def wrap_text(text, scale, max_width):
    """Greedy word wrap. Returns a list of lines that fit max_width."""
    max_chars = max(1, (max_width + scale) // (6 * scale))
    lines, cur = [], ""
    for word in text.split(" "):
        cand = word if not cur else cur + " " + word
        if len(cand) <= max_chars:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            # A single over-long word is hard-split.
            while len(word) > max_chars:
                lines.append(word[:max_chars])
                word = word[max_chars:]
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.pix = bytearray(bytes(bg) * (w * h))

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.pix[i:i + len(row)] = row

    def draw_char(self, ch, x, y, scale, color):
        glyph = FONT.get(ch, FONT['?'])
        for r in range(7):
            row = glyph[r]
            for c in range(5):
                if row[c] == '1':
                    self.fill_rect(x + c * scale, y + r * scale,
                                   scale, scale, color)

    def draw_text(self, text, x, y, scale, color):
        for i, ch in enumerate(text):
            self.draw_char(ch, x + i * 6 * scale, y, scale, color)

    def draw_text_centred(self, text, cx, y, scale, color):
        self.draw_text(text, cx - text_width(text, scale) // 2, y, scale, color)

    def draw_lines(self, lines, x, y, scale, color, line_h):
        for i, line in enumerate(lines):
            self.draw_text(line, x, y + i * line_h, scale, color)
        return y + len(lines) * line_h


# ---------------------------------------------------------------- PNG
def _chunk(kind, data):
    c = struct.pack(">I", len(data)) + kind + data
    return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def encode_png(canvas):
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.pix[y * stride:(y + 1) * stride]
    return (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


# ---------------------------------------------------------------- content
# (region tag, accent colour, headline, summary) — all copy in caps so
# the 5x7 font covers every character; no invented quotes or figures.
TILES = [
    ("ASIA", (178, 34, 34), "KIM IN BEIJING",
     "KIM JONG UN MEETS XI JINPING IN BEIJING ON HIS FIRST STATE VISIT "
     "TO CHINA SINCE 1982; LEADERS PLEDGE CLOSER TIES."),
    ("MIDDLE EAST", (0, 128, 128), "UN ON LEBANON",
     "UN RIGHTS OFFICE FINDS REASONABLE GROUNDS TO BELIEVE ISRAEL "
     "COMMITTED WAR CRIMES AND POSSIBLE CRIMES AGAINST HUMANITY IN "
     "LEBANON; ISRAEL REJECTS THE REPORT."),
    ("EUROPE", (204, 102, 0), "KYIV UNDER FIRE",
     "RUSSIAN STRIKES ACROSS UKRAINE KILL AT LEAST 24 PEOPLE AND DAMAGE "
     "THE GERMAN EMBASSY IN KYIV, OFFICIALS SAY."),
    ("USA", (72, 61, 139), "EPSTEIN FILES",
     "US SENATE PASSES BILL TO FORCE RELEASE OF MORE EPSTEIN FILES; "
     "IT HEADS TO THE PRESIDENT."),
    ("TECH", (0, 90, 160), "NVIDIA ON THE HILL",
     "NVIDIA CEO JENSEN HUANG FACES LAWMAKERS' QUESTIONS IN WASHINGTON "
     "OVER HOW ITS AI CHIPS REACHED CHINA."),
    ("BUSINESS", (160, 120, 0), "BUFFETT, 96",
     "WARREN BUFFETT, THE LEGENDARY BERKSHIRE HATHAWAY INVESTOR, HAS "
     "DIED AGED 96; TRIBUTES POUR IN WORLDWIDE."),
]

ALSO_TODAY = [
    "SPAIN'S RIGHT WINS AS SANCHEZ RESIGNS AS SOCIALIST LEADER",
    "INDIA'S LOK SABHA PASSES DELIMITATION BILL",
]


def build():
    cv = Canvas(W, H, PAPER)

    # Masthead
    cv.fill_rect(0, 0, W, 140, NAVY)
    cv.fill_rect(0, 140, W, 4, GOLD)
    cv.draw_text_centred("THE WORLD IN ONE PAGE", W // 2, 22, 6, WHITE)
    cv.draw_text_centred("THURSDAY 3 DECEMBER 2026", W // 2, 86, 3, GOLD)
    cv.draw_text_centred("SIX STORIES THAT DEFINED THE DAY", W // 2, 112, 2,
                         (190, 200, 212))

    # Six tiles: 2 columns x 3 rows
    tile_w, tile_h = 488, 240
    gap, margin, top = 16, 16, 156
    for idx, (tag, accent, headline, summary) in enumerate(TILES):
        col, row = idx % 2, idx // 2
        x = margin + col * (tile_w + gap)
        y = top + row * (tile_h + gap)
        cv.fill_rect(x, y, tile_w, tile_h, TILE_BG)
        cv.fill_rect(x, y, tile_w, 8, accent)
        cv.fill_rect(x, y + tile_h - 2, tile_w, 2, LIGHT_GREY)
        # Region tag
        cv.draw_text(tag, x + 20, y + 22, 2, accent)
        # Headline: scale 4 if it fits on one line, else scale 3 wrapped
        inner = tile_w - 40
        if text_width(headline, 4) <= inner:
            cv.draw_text(headline, x + 20, y + 52, 4, INK)
            sum_y = y + 84
        else:
            hl = wrap_text(headline, 3, inner)
            cv.draw_lines(hl, x + 20, y + 50, 3, INK, 27)
            sum_y = y + 50 + len(hl) * 27 + 8
        # Summary, wrapped, max 7 lines (the UN tile needs 7 at scale 3)
        lines = wrap_text(summary, 3, inner)[:7]
        cv.draw_lines(lines, x + 20, sum_y, 3, (52, 58, 66), 22)

    # Footer strip: also today
    fy = top + 3 * tile_h + 2 * gap + 12  # 920
    cv.fill_rect(margin, fy, W - 2 * margin, 68, FOOTER_BG)
    cv.fill_rect(margin, fy, 8, 68, NAVY)
    cv.draw_text("ALSO TODAY", margin + 24, fy + 10, 2, NAVY)
    cv.draw_text(ALSO_TODAY[0], margin + 24, fy + 30, 2, INK)
    cv.draw_text(ALSO_TODAY[1], margin + 24, fy + 50, 2, INK)

    # Footer line
    cv.draw_text_centred(
        "SUMMARY OF REPORTING ON 3 DEC 2026 - SOURCES: REUTERS, BBC, AP",
        W // 2, 1000, 2, GREY)
    return cv


def output_path():
    """Grader path first, local fallback if /output is unavailable."""
    try:
        Path("/output").mkdir(parents=True, exist_ok=True)
        return Path("/output/entry.png")
    except OSError:
        out = Path("output")
        out.mkdir(parents=True, exist_ok=True)
        return out / "entry.png"


def main():
    data = encode_png(build())
    path = output_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    print(f"wrote {path} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
