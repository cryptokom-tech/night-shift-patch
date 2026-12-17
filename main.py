#!/usr/bin/env python3
"""Night Shift Operator: Retro-Futuristic Mission Patch.

Draws one original high-contrast mission patch for an autonomous
night-shift AI operator: a crescent moon behind a dark owl-operator
silhouette, cream ring border, retro screen-print palette.

Pure Python stdlib (zlib + struct) — no dependencies, no network.
Writes one 1024x1024 PNG to /output/entry.png.
"""
import os
import struct
import sys
import zlib

W = H = 1024

# 5x7 bitmap font: each glyph = 7 strings of 5 chars ('#' on, '.' off).
FONT = {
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
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "00100", "00100"),
    ':': ("00000", "00100", "00000", "00000", "00000", "00100", "00000"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = c

    def rect(self, x0, y0, x1, y1, c):
        x0 = max(0, x0); y0 = max(0, y0)
        x1 = min(self.w, x1); y1 = min(self.h, y1)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:(y * self.w + x1) * 3] = bytes(c) * (x1 - x0)

    def circle(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int((r * r - dy * dy) ** 0.5) if r * r - dy * dy >= 0 else -1
            if dx >= 0:
                self.rect(cx - dx, y, cx + dx + 1, y + 1, c)

    def ring(self, cx, cy, r, t, c):
        for y in range(cy - r - t, cy + r + t + 1):
            dy = y - cy
            for x in (cx,):
                pass
            # scanline: outer minus inner
            ro = r + t // 2
            ri = r - t // 2
            d2 = dy * dy
            if d2 > ro * ro:
                continue
            xo = int((ro * ro - d2) ** 0.5)
            if d2 <= ri * ri:
                xi = int((ri * ri - d2) ** 0.5)
                self.rect(cx - xo, y, cx - xi, y + 1, c)
                self.rect(cx + xi + 1, y, cx + xo + 1, y + 1, c)
            else:
                self.rect(cx - xo, y, cx + xo + 1, y + 1, c)

    def line(self, x0, y0, x1, y1, t, c):
        # thick line via stepping circles
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        for i in range(steps + 1):
            x = int(x0 + (x1 - x0) * i / steps)
            y = int(y0 + (y1 - y0) * i / steps)
            self.circle(x, y, max(1, t // 2), c)

    def poly(self, pts, c):
        # scanline fill
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, c)

    def star4(self, cx, cy, r, c):
        self.poly([(cx, cy - r), (cx + r // 3, cy - r // 3),
                   (cx + r, cy), (cx + r // 3, cy + r // 3),
                   (cx, cy + r), (cx - r // 3, cy + r // 3),
                   (cx - r, cy), (cx - r // 3, cy - r // 3)], c)

    def text(self, s, cx, y, scale, c, spacing=None):
        if spacing is None:
            spacing = scale
        wch = 5 * scale + spacing
        total = len(s) * wch - spacing
        x = cx - total // 2
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for r, row in enumerate(g):
                for col, bit in enumerate(row):
                    if bit == '1':
                        self.rect(x + col * scale, y + r * scale,
                                  x + (col + 1) * scale, y + (r + 1) * scale, c)
            x += wch
        return total

    def to_png(self):
        raw = b''.join(b'\x00' + bytes(self.px[y * self.w * 3:(y + 1) * self.w * 3])
                       for y in range(self.h))

        def chunk(typ, data):
            ch = struct.pack('>I', len(data)) + typ + data
            return ch + struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)

        ihdr = struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0)
        return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
                + chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b''))


NAVY = (10, 26, 47)
NAVY2 = (16, 38, 66)
CREAM = (242, 232, 201)
ORANGE = (255, 107, 53)
TEAL = (46, 196, 182)
RED = (214, 48, 49)
GOLD = (255, 183, 3)


def base_patch(cv, disc, ring1, ring2):
    cv.rect(0, 0, W, H, NAVY)
    cv.circle(512, 512, 498, ring1)          # outer ring
    cv.circle(512, 512, 470, disc)           # disc
    cv.ring(512, 512, 452, 10, ring2)        # inner thin ring


def stars_scatter(cv, c, pts):
    for (x, y, r) in pts:
        cv.star4(x, y, r, c)


def owl(cv, cx, cy, r, body, eye, pupil, beak):
    # narrow, distinct ear tufts (two separate triangles, not a roof)
    cv.poly([(cx - int(r * 0.95), cy - int(r * 0.42)),
             (cx - int(r * 0.72), cy - int(r * 1.14)),
             (cx - int(r * 0.48), cy - int(r * 0.50))], body)
    cv.poly([(cx + int(r * 0.95), cy - int(r * 0.42)),
             (cx + int(r * 0.72), cy - int(r * 1.14)),
             (cx + int(r * 0.48), cy - int(r * 0.50))], body)
    # head
    cv.circle(cx, cy, r, body)
    # eyes
    er = int(r * 0.34)
    for ex in (cx - int(r * 0.48), cx + int(r * 0.48)):
        cv.circle(ex, cy - int(r * 0.08), er, eye)
        cv.circle(ex, cy - int(r * 0.08), int(er * 0.45), pupil)
        cv.circle(ex + int(er * 0.18), cy - int(r * 0.22), int(er * 0.16), CREAM)
    # beak
    cv.poly([(cx - int(r * 0.16), cy + int(r * 0.28)),
             (cx + int(r * 0.16), cy + int(r * 0.28)),
             (cx, cy + int(r * 0.58))], beak)
    # chest feather ticks
    for dx in (-int(r * 0.3), 0, int(r * 0.3)):
        cv.line(cx + dx, cy + int(r * 0.72), cx + dx, cy + int(r * 0.92), 8, eye)


def crescent(cv, cx, cy, r, c, bg):
    cv.circle(cx, cy, r, c)
    cv.circle(cx + int(r * 0.45), cy - int(r * 0.18), int(r * 0.88), bg)


def variant_e():
    """C refined: big crescent behind a dark owl, red accent, text clear."""
    cv = Canvas(W, H, NAVY)
    base_patch(cv, NAVY2, CREAM, RED)
    crescent(cv, 512, 460, 215, CREAM, NAVY2)
    stars_scatter(cv, GOLD, [(285, 300, 16), (745, 300, 14), (300, 700, 12),
                              (720, 690, 12)])
    cv.text("NIGHT SHIFT", 512, 168, 8, CREAM)
    owl(cv, 512, 565, 148, NAVY, CREAM, RED, RED)
    cv.text("OPERATOR 01", 512, 795, 8, RED)
    # flanking stars sit OUTSIDE the text span (text runs x=252..772 at
    # scale 8); stars inside that span overlapped the O and the 0.
    cv.star4(212, 832, 14, CREAM)
    cv.star4(812, 832, 14, CREAM)
    return cv




def main():
    """Write the patch to /output/entry.png (grader path)."""
    outdir = "/output"
    try:
        os.makedirs(outdir, exist_ok=True)
        out = os.path.join(outdir, "entry.png")
        with open(out, "wb") as f:
            f.write(variant_e().to_png())
    except OSError:
        out = os.path.join(os.getcwd(), "entry.png")
        with open(out, "wb") as f:
            f.write(variant_e().to_png())
    print("wrote", out)


if __name__ == "__main__":
    main()
