"""Instagram post 1080x1350 for Smotrich's personal account. Client photo (identified by client as Mojtaba Khamenei).
Text (client): the verse without quote marks and without the source line; also clean versions with no text (_clean). No factual claim on the graphic. No logo/name.
A = grayscale photo + verse; B = same + red X over the photo."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
NIGHT, RED, PALE = (10, 26, 30), (200, 32, 40), (173, 213, 217)
def F(s, f='HaimClassicv2FM-Bold.ttf'): return ImageFont.truetype(FD + f, s, layout_engine=ImageFont.Layout.RAQM)
W, H = 1080, 1350
ph = Image.open(HERE + '/src/photo.jpg').convert('RGB'); ph = ph.resize((W, round(ph.height * W / ph.width)), Image.LANCZOS).crop((0, 40, W, 40 + H))
g = ImageOps.autocontrast(ImageOps.grayscale(ph), cutoff=1).convert('RGB')
a = np.asarray(g).astype(np.float32) * .88; yy = np.arange(H)[:, None, None]
t = np.clip((yy - 880) / 260, 0, 1) ** 1.1 * .96; a = a * (1 - t) + np.array(NIGHT, np.float32) * t
base = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
plain = Image.fromarray(np.clip(np.asarray(g).astype(np.float32) * .92, 0, 255).astype(np.uint8))   # clean versions: no bottom fade
for V in 'AB':
    for src, clean in ((plain, True), (base, False)):
        im = src.copy(); d = ImageDraw.Draw(im)
        if V == 'B':
            for (p, q) in (((120, 120), (960, 1000)), ((960, 120), (120, 1000))): d.line([p, q], fill=RED, width=34)
        if clean: im.save(HERE + f'/insta_{V}_clean.jpg', quality=95)
    d.text((W / 2, 1120), 'כן יאבדו כל אויביך ה׳', font=F(100), fill='white', anchor='ma', direction='rtl')
    im.save(HERE + f'/insta_{V}.jpg', quality=95)
print('ok')
