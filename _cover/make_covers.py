#!/usr/bin/env python3
"""Compose Mall covers: plain base photo + text. Usage: make_covers.py [folder ...]
Reads ../<folder>/cover-polos.jpg + covers.json, writes ../<folder>/cover-mall.jpg (1080x1080)."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H)
D = json.load(open(H + '/covers.json'))
F = lambda f, s: ImageFont.truetype(f'{H}/{f}', s)
SER, NAME, BY = F('mont400.ttf', 25), F('playfair400.ttf', 62), F('mont400.ttf', 18)
BYB = F('mont700.ttf', 18)
C_SER, C_NAME, C_BY = (77, 29, 24), (59, 12, 1), (62, 41, 33)

def tw(d, t, f, sp=0): return sum(d.textlength(c, font=f) + sp for c in t) - sp if sp else d.textlength(t, font=f)
def spaced(d, xy, t, f, fill, sp):
    x, y = xy
    for c in t: d.text((x, y), c, font=f, fill=fill); x += d.textlength(c, font=f) + sp

def block_w(d, ser, l1, l2):
    return max(tw(d, ser, SER, 1.5), tw(d, l1, NAME), tw(d, l2, NAME), tw(d, 'by Delova Wardrobe', BYB, 1.2))

def collides(im, x0, x1, y0=90, y1=330):
    a = np.asarray(im.convert('RGB')).astype(int)
    bg = np.median(a[y0:y1, :20].reshape(-1, 3), axis=0)  # left edge = backdrop
    reg = a[y0:y1, int(x0):int(x1)]
    return (np.abs(reg - bg).sum(2) > 60).mean()

def compose(name):
    global NAME
    NAME = F('playfair400.ttf', 62)
    im = Image.open(f'{R}/{name}/cover-polos.jpg').convert('RGB').resize((1080, 1080), Image.LANCZOS)
    ser, l1, l2 = D[name]; d = ImageDraw.Draw(im)
    best = None
    for k in [1 - 0.05 * i for i in range(8)]:
        NAME = F('playfair400.ttf', int(62 * k)); w = block_w(d, ser, l1, l2)
        if w > 330 and k > 0.8: continue
        for x in (72, 1080 - 72 - w):
            c = collides(im, x - 30, x + w + 30)
            if best is None or c < best[0] - 1e-9: best = (c, k, x)
            if c < 0.002: break
        else: continue
        break
    c, k, x = best
    NAME = F('playfair400.ttf', int(62 * k)); w = block_w(d, ser, l1, l2)
    spaced(d, (x, 100), ser, SER, C_SER, 1.5)
    for i, t in enumerate((l1, l2)):
        d.text((x - 2, 136 + i * 66), t, font=NAME, fill=C_NAME, stroke_width=0)
    spaced(d, (x, 136 + 2 * 66 + 18), 'by ', BY, C_BY, 1.2)
    spaced(d, (x + tw(d, 'by ', BY, 1.2) + 1.2, 136 + 2 * 66 + 18), 'Delova Wardrobe', BYB, C_BY, 1.2)
    im.save(f'{R}/{name}/cover-mall.jpg', quality=93)
    return x

if __name__ == '__main__':
    for n in (sys.argv[1:] or D): print(n, compose(n))
