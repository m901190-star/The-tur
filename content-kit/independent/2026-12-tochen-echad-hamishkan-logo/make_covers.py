"""Swap the old 'בחירות' logo for 'המשכן' in the client's three files (src/ → out/).
The old logo is removed by inpainting (cv2) on the photo backgrounds; on the reels cover it sits over a transparent
window, so it is simply cleared."""
import os, numpy as np, cv2
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); S, O = HERE + '/src/', HERE + '/out/'
WHITE = Image.open(HERE + '/hamishkan-logo-white.png'); NAVY = Image.open(HERE + '/hamishkan-logo-navy.png')

def fit(logo, w):
    return logo.resize((w, round(logo.height * w / logo.width)), Image.LANCZOS)

def erase(im, box, grow=25, mode='diff'):
    """inpaint the old logo inside box: by colour (navy/blue/white envelope) or by difference from the soft background"""
    rgb = np.array(im.convert('RGB')); l, t, r, b = box
    reg = rgb[t:b, l:r].astype(np.int16)
    if mode == 'colour':
        R, G, Bc = reg[..., 0], reg[..., 1], reg[..., 2]
        m = ((R < 95) & (Bc - R > 40)) | (reg.min(axis=2) > 205)
        m = m.astype(np.uint8) * 255
    else:
        bgest = cv2.medianBlur(rgb[t:b, l:r], 151 if min(b - t, r - l) > 160 else 31).astype(np.int16)
        m = (np.abs(reg - bgest).max(axis=2) > 38).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((grow, grow), np.uint8))
    full = np.zeros(rgb.shape[:2], np.uint8); full[t:b, l:r] = m
    out = cv2.inpaint(rgb, full, 25, cv2.INPAINT_TELEA)
    # soften the patch so inpaint streaks don't show
    blur = cv2.GaussianBlur(out, (0, 0), 18); mm = cv2.GaussianBlur(full, (0, 0), 12)[..., None] / 255.0
    out = (out * (1 - mm) + blur * mm).astype(np.uint8)
    res = Image.fromarray(out)
    if im.mode == 'RGBA': res.putalpha(im.split()[3])
    return res

def main():
    # 1. reels cover: old combined logo over the transparent video window → clear it, keep the Tochen Echad half
    rc = Image.open(S + 'reels-cover-template.png').convert('RGBA')
    L, T, R, B = 1028, 3722, 2278, 4055
    te = rc.crop((L, T, L + 500, B))                      # Tochen Echad mark + its shadow
    clear = Image.new('RGBA', (R - L, B - T), (0, 0, 0, 0)); rc.paste(clear, (L, T))
    rc.alpha_composite(te, (L, T))
    lg = fit(WHITE, 720); rc.alpha_composite(lg, (L + 545, B - 20 - lg.height))
    rc.save(O + 'hamishkan-reels-cover.png')

    # 2. YouTube template (file is delivered sideways: work upright, rotate back)
    yt = Image.open(S + 'yt-template.png').convert('RGBA').rotate(90, expand=True)
    box = (1120, 1640, 2760, 2250)
    yt = erase(yt, box, grow=19, mode='colour')
    lg = fit(NAVY, 1560); yt.alpha_composite(lg, (2742 - lg.width, 2236 - lg.height))
    yt.rotate(-90, expand=True).save(O + 'hamishkan-youtube-template.png')
    yt.convert('RGB').resize((yt.width // 4, yt.height // 4)).save(O + 'preview-youtube-template-upright.jpg', quality=88)

    # 3. episode 12 thumbnail (finished jpg): white logo over the ballot photo
    ep = Image.open(S + 'yt-episode12-thumb.jpg').convert('RGB')
    ep = erase(ep, (1590, 235, 2470, 530))
    lg = fit(WHITE, 800); epa = ep.convert('RGBA'); epa.alpha_composite(lg, (2440 - lg.width, 515 - lg.height))
    epa.convert('RGB').save(O + 'hamishkan-episode12-thumb.jpg', quality=93)
    print('ok')


if __name__ == '__main__':
    main()
