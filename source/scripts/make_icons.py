"""Draws the Justujuu app icons (the header logo: navy square, white ring, red dot, white handle) as PNGs.
Run once: python3 source/scripts/make_icons.py  -> source/assets/icons/"""
import os
from PIL import Image, ImageDraw
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'icons')
os.makedirs(OUT, exist_ok=True)
NAVY, RED, WHITE = (20, 26, 62), (210, 63, 90), (255, 255, 255)

def draw(size, pad, rounded):
    S = size * 4                                   # draw large, then shrink for smooth edges
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if rounded: d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 8 / 34), fill=NAVY)
    else: d.rectangle([0, 0, S - 1, S - 1], fill=NAVY)
    k = (S * (1 - 2 * pad)) / 34; o = S * pad      # logo drawn on a 34-unit grid
    P = lambda v: o + v * k
    r = 10.5 * k; d.ellipse([P(14) - r, P(14) - r, P(14) + r, P(14) + r], outline=WHITE, width=int(2.6 * k))
    r = 5.2 * k; d.ellipse([P(14) - r, P(14) - r, P(14) + r, P(14) + r], fill=RED)
    w = int(3.4 * k); d.line([P(21.8), P(21.8), P(30), P(30)], fill=WHITE, width=w)
    c = w / 2; d.ellipse([P(30) - c, P(30) - c, P(30) + c, P(30) + c], fill=WHITE)
    return im.resize((size, size), Image.LANCZOS)

draw(192, .08, True).save(os.path.join(OUT, 'icon-192.png'))
draw(512, .08, True).save(os.path.join(OUT, 'icon-512.png'))
draw(512, .2, False).save(os.path.join(OUT, 'maskable-512.png'))     # Android crops maskable icons to a circle: keep the logo in the middle
draw(180, .1, False).convert('RGB').save(os.path.join(OUT, 'apple-touch-icon.png'))
print('icons written to', os.path.abspath(OUT))
