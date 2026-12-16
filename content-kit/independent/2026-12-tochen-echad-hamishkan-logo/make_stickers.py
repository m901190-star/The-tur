"""Studio-screen option: the two hosts as stickers at the bottom of the YouTube/screen template.
Cutouts come from the episode-12 thumbnail (src/yt-episode12-thumb.jpg) via Higgsfield background removal
(stickers/cut-a.png, stickers/cut-b.png). A = die-cut stickers with a thick white border; B = round stickers."""
import os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import make_final_covers as fc
HERE = os.path.dirname(os.path.abspath(__file__)); F = HERE + '/final/'
SKY = (99, 171, 233)

def load(name):
    im = np.array(Image.open(HERE + '/stickers/' + name).convert('RGBA'))
    if name == 'cut-b.png':
        r = im[:120, 380:, :3]; m = ((r.min(axis=2) > 170) | ((r[..., 0] > 180) & (r[..., 2] < 120))).astype(np.uint8) * 255
        m = cv2.dilate(m, np.ones((9, 9), np.uint8))                       # the תוכן אחד bug sitting on the hair
        ys, xs = np.nonzero(m); src = im[:120 + 40, 380 - 90:, :3].copy()          # clone real hair from just left of it
        for dx, dy in ((-70, 18),):
            patch = im[:, :, :3].copy(); sh = np.roll(np.roll(patch, -dy, 0), -dx, 1)
            mm = np.zeros(im.shape[:2], np.uint8); mm[:120, 380:] = m
            mf = cv2.GaussianBlur(mm, (0, 0), 3).astype(np.float32)[..., None] / 255
            im[..., :3] = (im[..., :3] * (1 - mf) + sh * mf).astype(np.uint8)
        im[560:, :150, 3] = 0            # the microphone
    c = im[..., :3].astype(int); teal = (c[..., 1] > c[..., 0] + 35) & (c[..., 2] > c[..., 0] + 35)
    im[teal, 3] = 0                                                         # studio aquarium light left on the edges
    a = im[..., 3]; a[a < 40] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0).astype(np.uint8))
    keep = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); im[lab != keep, 3] = 0
    out = Image.fromarray(im); return out.crop(out.getbbox())

def diecut(im, border=34):
    pad = border * 2; W, H = im.width + pad * 2, im.height + pad
    base = Image.new('RGBA', (W, H)); base.alpha_composite(im, (pad, pad))
    a = np.array(base.split()[3]); m = (a > 60).astype(np.uint8) * 255
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (border * 2 + 1, border * 2 + 1))
    m = cv2.dilate(m, k); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61)))
    m[-border:, :] = 0                                        # straight white foot under the cut-off shoulders
    m[-border - 1:, :] = np.maximum(m[-border - 1:, :], 0)
    wm = Image.fromarray(m).filter(ImageFilter.GaussianBlur(1.5))
    st = Image.new('RGBA', (W, H), (255, 255, 255, 0)); st.putalpha(wm)
    body = Image.new('RGBA', (W, H)); body.alpha_composite(im, (pad, pad))
    ba = np.array(body.split()[3]); ba[-border:, :] = 0; body.putalpha(Image.fromarray(ba))
    st.alpha_composite(body); return st

def roundst(im, d=900, ring=34):
    s = d / max(im.width, im.height) * 1.15; p = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    disc = Image.new('RGBA', (d, d), SKY + (255,)); disc.alpha_composite(p, ((d - p.width) // 2, d - p.height + 40))
    m = Image.new('L', (d * 2, d * 2)); ImageDraw.Draw(m).ellipse((0, 0, d * 2 - 1, d * 2 - 1), fill=255); m = m.resize((d, d), Image.LANCZOS)
    disc.putalpha(m); D = d + ring * 2; out = Image.new('RGBA', (D, D))
    r = Image.new('L', (D * 2, D * 2)); ImageDraw.Draw(r).ellipse((0, 0, D * 2 - 1, D * 2 - 1), fill=255); r = r.resize((D, D), Image.LANCZOS)
    w = Image.new('RGBA', (D, D), (255, 255, 255, 0)); w.putalpha(r); out.alpha_composite(w); out.alpha_composite(disc, (ring, ring)); return out

def place(t, st, cx, by, width, angle):
    st = st.resize((width, round(st.height * width / st.width)), Image.LANCZOS).rotate(angle, Image.BICUBIC, expand=True)
    sh = Image.new('RGBA', st.size, (0, 0, 0, 0)); sh.putalpha(st.split()[3].point(lambda v: v * 110 // 255).filter(ImageFilter.GaussianBlur(22)))
    x, y = cx - st.width // 2, by - st.height
    t.alpha_composite(sh, (x + 18, y + 26)); t.alpha_composite(st, (x, y))

if __name__ == '__main__':
    a, b = load('cut-a.png'), load('cut-b.png')
    base = fc.yt(); cx = fc.VCX                                     # centre of the visible screen window
    va = base.copy(); H = fc.VIS[3]; place(va, diecut(a), cx - 480, H + 90, 1080, 3); place(va, diecut(b), cx + 480, H + 90, 1080, -3)   # rising from the bottom of the visible screen, so the flat cut is off-screen   # facing each other, as in the studio
    vb = base.copy(); place(vb, roundst(a), cx - 430, 4560, 880, 4); place(vb, roundst(b), cx + 430, 4520, 880, -4)
    for v, n in ((va, 'A-diecut'), (vb, 'B-round')):
        v.rotate(-90, expand=True).save(F + f'option-stickers-{n}-youtube-template.png')
        v.convert('RGB').resize((v.width // 4, v.height // 4)).save(F + f'preview-stickers-{n}-upright.jpg', quality=88)
    print('ok')
