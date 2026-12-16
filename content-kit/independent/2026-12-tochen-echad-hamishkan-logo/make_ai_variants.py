"""Variants of the 'המשכן' logo with an AI-designed ש (Higgsfield, gpt_image_2_6 + background removal; ai/c0-3.png)
dropped into the Haim word in place of the drawn ש. Mocks each one on the episode-12 thumbnail."""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from make_logo import letters_mask, FS, KEY
HERE = os.path.dirname(os.path.abspath(__file__))

def word_with(shin, letter_col=(255, 255, 255), shadow=True, scale=1.55):
    size, ms = letters_mask(); kb = ms[KEY].getbbox(); im = Image.new('RGBA', size)
    sh = shin.crop(shin.getbbox()); w = int((kb[2] - kb[0]) * scale); sh = sh.resize((w, round(sh.height * w / sh.width)), Image.LANCZOS)
    x = (kb[0] + kb[2]) // 2 - w // 2; y = kb[3] + int(FS * .06) - sh.height
    big = Image.new('RGBA', (size[0], size[1] + max(0, -y)))
    allm = Image.new('L', size)
    for i, m in enumerate(ms):
        if i != KEY: allm = ImageChops.lighter(allm, m)
    off = max(0, -y)
    if shadow:
        a = Image.new('L', big.size); a.paste(allm, (0, off))
        sl = Image.new('RGBA', big.size, (0, 0, 0, 0)); sl.putalpha(a.filter(ImageFilter.GaussianBlur(FS * .03)).point(lambda v: v * 150 // 255))
        big.alpha_composite(sl, (int(FS * .035), int(FS * .045)))
    lay = Image.new('RGBA', size, letter_col + (255,)); lay.putalpha(allm); big.alpha_composite(lay, (0, off))
    big.alpha_composite(sh, (x, y + off))
    return big.crop(big.getbbox())

if __name__ == '__main__':

    import make_covers  # noqa: re-run would overwrite; use its erase on the original
    base = make_covers.erase(Image.open(HERE + '/src/yt-episode12-thumb.jpg').convert('RGB'), (1590, 235, 2470, 530)).convert('RGBA')
    tiles = []
    for k in range(4):
        lg = word_with(Image.open(HERE + f'/ai/c{k}.png').convert('RGBA'))
        lg.resize((2400, round(lg.height * 2400 / lg.width)), Image.LANCZOS).save(HERE + f'/ai/hamishkan-logo-white-{"ABCD"[k]}.png')
        t = base.copy(); w = 820; l2 = lg.resize((w, round(lg.height * w / lg.width)), Image.LANCZOS)
        t.alpha_composite(l2, (2450 - w, 520 - l2.height)); tiles.append(t.convert('RGB').crop((1300, 0, 2576, 900)))
    sheet = Image.new('RGB', (1276 * 2 + 20, 900 * 2 + 20), 'white')
    for k, t in enumerate(tiles):
        d = ImageDraw.Draw(t); d.rectangle((20, 20, 110, 110), fill=(20, 24, 29)); d.text((52, 40), 'ABCD'[k], fill='white', font_size=60)
        sheet.paste(t, ((k % 2) * 1296, (k // 2) * 920))
    sheet.resize((sheet.width // 2, sheet.height // 2)).save(HERE + '/ai-variants-on-thumb.jpg', quality=90)
    print('ok')
