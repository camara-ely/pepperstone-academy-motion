#!/usr/bin/env python3
"""Static "Up next" card.   python3 make_card.py out.png "How a CFD trade works"      (pass two strings to force two lines)
One line: up to 149 px, shrinks to fit 1741 px; below 118 px it must become two lines of 126 px, 142 px apart."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(H, "reference_card.png"); BG, BLUE = (242, 244, 251), (69, 141, 249)
ft = lambda s: ImageFont.truetype(os.path.join(H, "..", "fonts", "Poppins-Bold.ttf"), s); d0 = ImageDraw.Draw(Image.new("L", (10, 10)))
def bb(t, s): return d0.textbbox((0, 0), t, font=ft(s))
def card(lines):
    one = " ".join(lines); s = 149
    while bb(one, s)[2] - bb(one, s)[0] > 1741: s -= 1
    if s >= 118: lines = [one]
    elif len(lines) == 1: raise SystemExit("too long for one line: pass the title as two strings")
    else: s = 126
    im = Image.open(REF).convert("RGB"); d = ImageDraw.Draw(im); d.rectangle((0, 400, 1920, 1080), fill=BG)
    f = ft(s); n = len(lines); bs = [bb(t, s) for t in lines]; y = 914 - bs[-1][3]; ys = [y - 142 * (n - 1 - i) for i in range(n)]
    for t, b, yy in zip(lines, bs, ys): d.text((93 - b[0], yy), t, font=f, fill=(0, 0, 0))
    top = ys[0] + bs[0][1]; u = bb("Up next", 60); d.text((93 - u[0], top - 47 - u[3]), "Up next", font=ft(60), fill=BLUE); return im
if __name__ == "__main__": card(sys.argv[2:]).save(sys.argv[1]); print(sys.argv[1])
