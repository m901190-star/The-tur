"""Title text set in the ORIGINAL cover typeface, rebuilt letter by letter from the old בחירות cover (title glyphs,
src/yt-episode12-thumb.jpg) plus ד/ן from the guests line of the screen template (same family). No font file needed.
Only letters that exist in those sources are available."""
import os
import numpy as np
from PIL import Image
import make_covers as mc
HERE = os.path.dirname(os.path.abspath(__file__))
BASE, ASC, DESC = 126, 23, 30          # baseline / x-height top inside a 156px-tall line strip (+ room for ן)

def _strip(box):
    r = np.array(Image.open(HERE + '/src/yt-episode12-thumb.jpg').convert('RGB')).astype(float)[box[1]:box[3], box[0]:box[2]]
    return np.clip((250 - r[..., 0]) / (250 - 112), 0, 1)

def _sub():
    t = Image.open(HERE + '/src/yt-template.png').convert('RGBA').rotate(90, expand=True)
    t = mc.erase(t, (1120, 1640, 2760, 2250), grow=19, mode='colour'); box = (1100, 2250, 2800, 2560)
    a = np.array(t.convert('RGB'))[box[1]:box[3], box[0]:box[2]].min(axis=2).astype(float)
    return np.clip((a - 150) / (240 - 150), 0, 1)

def library():
    L1, L2, S = _strip((400, 985, 1085, 1120)), _strip((358, 1162, 1127, 1298)), _sub()
    g = {}
    def cut(a, x0, x1, base, y0=0, y1=None):        # keep columns x0..x1, rows of the whole strip; baseline -> BASE
        col = a[:, x0:x1 + 1]; out = np.zeros((BASE + DESC, x1 - x0 + 1)); off = BASE - base
        ys0, ys1 = max(0, -off), min(col.shape[0], out.shape[0] - off); out[ys0 + off:ys1 + off] = col[ys0:ys1]; return out
    g['ה'] = cut(L1, 603, 659, 126); g['ר'] = cut(L1, 549, 594, 126); g['כ'] = cut(L1, 500, 546, 126)
    g['ב'] = cut(L1, 447, 499, 126); g['ת'] = cut(L1, 375, 441, 126); g['מ'] = cut(L1, 288, 348, 126)
    g['ש'] = cut(L1, 139, 216, 126); g['ל'] = cut(L1, 87, 137, 126)
    g['א'] = cut(L2, 683, 746, 125); g['ו'] = cut(L2, 657, 675, 125); g['ח'] = cut(L2, 513, 570, 125)
    g['י'] = cut(L2, 484, 502, 125); g['ז'] = cut(L2, 168, 210, 125)
    k = 103 / 129                                     # guests line is larger: scale its letters to the title size
    def sub(x0, x1, top=66, h=129, below=0):
        c = S[top:top + h + below, x0:x1 + 1]; im = Image.fromarray((c * 255).astype(np.uint8))
        im = np.array(im.resize((max(1, round(im.width * k)), round(im.height * k)), Image.LANCZOS)) / 255
        out = np.zeros((BASE + DESC, im.shape[1])); out[ASC:ASC + im.shape[0]] = im[:BASE + DESC - ASC]; return out
    g['ד'] = sub(110, 170); g['ן'] = sub(44, 64, below=27)
    return g

def render(text, g=None, track=5, space=28):
    g = g or library(); parts = []
    for ch in text[::-1]:                               # draw left to right = text reversed (RTL)
        if ch == ' ': parts.append(np.zeros((BASE + DESC, space)))
        else: parts += [g[ch], np.zeros((BASE + DESC, track))]
    a = np.concatenate(parts, axis=1); cols = np.nonzero(a.max(axis=0) > .05)[0]; rows = np.nonzero(a.max(axis=1) > .05)[0]
    return Image.fromarray((a[:, cols[0]:cols[-1] + 1] * 255).astype(np.uint8)), rows
