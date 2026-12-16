#!/usr/bin/env python3
"""Compose Mall covers: plain base photo + text. Usage: make_covers.py [folder ...]
Reads ../<folder>/cover-polos.jpg + covers.json, writes ../<folder>/cover-mall.jpg (1080x1080)."""
import json, os, sys
import numpy as np
from scipy.ndimage import binary_opening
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

def fgmask(im):
    a = np.asarray(im.convert('RGB')).astype(int)
    l = np.median(a[:, :12], axis=1); r = np.median(a[:, -12:], axis=1)
    t = np.linspace(0, 1, a.shape[1])[None, :, None]
    bg = l[:, None, :] * (1 - t) + r[:, None, :] * t
    m = np.abs(a - bg).sum(2) > 40
    return binary_opening(m, iterations=2)

def shifted(im, s):
    """s>0: move photo right by s px, s<0: left; vacated strip = edge replicate."""
    if s == 0: return im
    a = np.asarray(im.convert('RGB'))
    if s > 0: a = np.concatenate([np.repeat(a[:, :1], s, 1), a[:, :-s]], 1)
    else: a = np.concatenate([a[:, -s:], np.repeat(a[:, -1:], -s, 1)], 1)
    return Image.fromarray(a)

RY0, RY1, PAD = 95, 320, 26
def clear(mask, x0, x1):
    return mask[RY0:RY1, max(0, int(x0) - PAD):int(x1) + PAD].sum()

def compose(name):
    global NAME
    base = Image.open(f'{R}/{name}/cover-polos.jpg').convert('RGB').resize((1080, 1080), Image.LANCZOS)
    ser, l1, l2 = D[name]; d0 = ImageDraw.Draw(base)
    mask0 = fgmask(base); best = None
    for sh in (0, 30, 60, 90, 120, 150):
        for k in (1.0, 0.9, 0.8):
            NAME = F('playfair400.ttf', int(62 * k)); w = block_w(d0, ser, l1, l2)
            for side in ('L', 'R'):
                x = 72 if side == 'L' else 1080 - 72 - w
                s = sh if side == 'L' else -sh          # move photo away from the text
                m = np.roll(mask0, s, 1)
                if s > 0: m[:, :s] = False
                elif s < 0: m[:, s:] = False
                if np.roll(mask0, s, 1)[:, -6:].any() and s > 0 or (s < 0 and np.roll(mask0, s, 1)[:, :6].any()): continue
                c = clear(m, x, x + w)
                if c == 0: best = (x, k, s); break
                if best is None or c < best[3] if len(best or ()) > 3 else False: pass
            if best and len(best) == 3: break
        if best and len(best) == 3: break
    if best is None or len(best) != 3:
        best = (72, 0.8, 0)
    x, k, s = best
    im = shifted(base, s); d = ImageDraw.Draw(im)
    NAME = F('playfair400.ttf', int(62 * k)); w = block_w(d, ser, l1, l2)
    spaced(d, (x, 100), ser, SER, C_SER, 1.5)
    for i, t in enumerate((l1, l2)):
        d.text((x - 2, 136 + i * 66), t, font=NAME, fill=C_NAME)
    spaced(d, (x, 136 + 2 * 66 + 18), 'by ', BY, C_BY, 1.2)
    spaced(d, (x + tw(d, 'by ', BY, 1.2) + 1.2, 136 + 2 * 66 + 18), 'Delova Wardrobe', BYB, C_BY, 1.2)
    im.save(f'{R}/{name}/cover-mall.jpg', quality=93)
    return x, k, s

if __name__ == '__main__':
    for n in (sys.argv[1:] or D): print(n, compose(n))
