"""UTJ voted to repeal the AG split -> 9:16 reel.
A 0-4    plenum footage + headline, jingle
B        roll call: footage + the secretary's voice per MK, ballot slip lands, red 'בעד' stamp on his answer
C 14-23.3 the chair reads the result (his footage + voice), counters 59 red / 40 green
D 17-end parody closer 'הזכות לשמור על היועמ״שית!!' on the client's single (src/single.wav)
Photos: src/mk/<key>.jpg (placeholder silhouette when missing)."""
import os, sys, subprocess, math, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import closer as C
FD = HERE + '/../../fonts/'
W, H, FPS = 1080, 1920, 30
def FRL(s, wght):  # Frank Ruhl Libre (variable) - the serif of UTJ's real ballot slip
    f = ImageFont.truetype(FD + 'FrankRuhlLibre-VF.ttf', s, layout_engine=ImageFont.Layout.RAQM); f.set_variation_by_axes([wght]); return f
def GF(s): return FRL(s, 900)
MAIN = os.environ.get('MAINFONT', 'HaimClassicv2FM-Bold.ttf')  # display font; switchable for font tests
def F(s, f=None):
    f = f or MAIN; p = f if f.startswith('/') else FD + f
    fo = ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)
    if 'FrankRuhl' in p: fo.set_variation_by_axes([900])
    return fo
RED = (226, 30, 36); INK = (190, 22, 30); PAPER = (246, 243, 234); PALE = (173, 213, 217); GREEN = (40, 190, 90)

# roll call (הצבעה שמית) in src/vote.mp4: (key, name, party, clip start, clip end, the 'בעד' moment) - seconds in the source
MKS = [('weisfish', 'יהודה וייספיש', 'דגל התורה', 229.7, 232.8, 232.1),
       ('tessler', 'יעקב טסלר', 'אגודת ישראל', 293.0, 296.3, 295.1),
       ('pindrus', 'יצחק פינדרוס', 'דגל התורה', 598.5, 602.0, 601.5),
       ('rosenthal', 'משה רוזנטל', 'דגל התורה', 647.3, 649.95, 649.3)]
ANN_SS, ANN_DUR = 868.4, 9.3  # the chair reading out the result
T_B, HOLD = 4.0, 0.5
BSTART = []; _t = T_B
for _m in MKS: BSTART.append(_t); _t += _m[4] - _m[3] + HOLD
T_C = _t
STAMP_AT = [BSTART[i] + m[5] - m[3] for i, m in enumerate(MKS)]
T_D = T_C + ANN_DUR
SINGLE = HERE + '/src/single.wav'
DUR = T_D + float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', SINGLE], capture_output=True, text=True).stdout)
VOTE_SS = 826.0  # wide plenum during/after the final vote

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def back(x, s=1.7):
    x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2

def text_rtl(d, xy, t, f, fill, anchor='mm'): d.text(xy, t, font=f, fill=fill, anchor=anchor, direction='rtl')

def shadow_text(im, xy, t, f, fill='white', anchor='mm', blur=10, off=(5, 8), a=150):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    text_rtl(ImageDraw.Draw(sh), (xy[0] + off[0], xy[1] + off[1]), t, f, (0, 0, 0, a), anchor)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); text_rtl(ImageDraw.Draw(im), xy, t, f, fill, anchor)

def layer_text(t, f, fill='white', pad=40, shadow=True):
    """Text rendered on its own transparent layer (for scale/slide animation)."""
    bb = f.getbbox(t, direction='rtl'); w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if shadow: shadow_text(im, (w / 2, h / 2), t, f, fill)
    else: text_rtl(ImageDraw.Draw(im), (w / 2, h / 2), t, f, fill)
    return im

def slant_layer(t, size, pad=46, skew=30, fill=RED):
    f = F(size); bb = f.getbbox(t, direction='rtl'); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w, h = tw + 2 * pad, th + 64; m = 40
    im = Image.new('RGBA', (w + 2 * skew + 2 * m, h + 2 * m), (0, 0, 0, 0))
    x0, y0 = m + skew, m
    poly = lambda dx, dy: [(x0 + skew + dx, y0 + dy), (x0 + w + skew + dx, y0 + dy), (x0 + w - skew + dx, y0 + h + dy), (x0 - skew + dx, y0 + h + dy)]
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon(poly(12, 14), fill=(0, 0, 0, 130))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im); d.polygon(poly(0, 0), fill=fill)
    text_rtl(d, (im.width / 2, im.height / 2 + 4), t, f, 'white')
    return im

def paste_c(dst, src, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    if scale != 1.0: src = src.resize((max(1, int(src.width * scale)), max(1, int(src.height * scale))), Image.BICUBIC)
    if rot: src = src.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1.0:
        src = src.copy(); a = src.getchannel('A').point(lambda v: int(v * alpha)); src.putalpha(a)
    dst.alpha_composite(src, (int(cx - src.width / 2), int(cy - src.height / 2)))

# ---------- ballot slip ----------
BW, BH = 740, 1080
def placeholder(w, h):
    yy, xx = np.mgrid[0:h, 0:w]; g = (200 - 40 * yy / h).astype(np.uint8)
    im = Image.fromarray(np.dstack([g, g, g + 4])).convert('RGBA'); d = ImageDraw.Draw(im)
    d.ellipse((w / 2 - 120, h * .2, w / 2 + 120, h * .2 + 270), fill=(150, 150, 156))
    d.rounded_rectangle((w / 2 - 250, h * .62, w / 2 + 250, h + 200), 180, fill=(150, 150, 156))
    text_rtl(d, (w / 2, 60), 'תמונה', F(44), (110, 110, 116))
    return im

CROP = {'tessler': (0.17, 0.06, 1.0, 0.62), 'weisfish': (0.12, 0.0, 0.68, 0.86), 'pindrus': (0.0, 0.0, 1.0, 0.68), 'rosenthal': (0.0, 0.05, 1.0, 0.7)}  # face-centred crop boxes (fractions of the source photo)
def photo(key, w, h):
    p = HERE + f'/src/mk/{key}.jpg'
    if not os.path.exists(p): return placeholder(w, h)
    im = Image.open(p).convert('RGB')
    if key in CROP: fx0, fy0, fx1, fy1 = CROP[key]; im = im.crop((int(fx0 * im.width), int(fy0 * im.height), int(fx1 * im.width), int(fy1 * im.height)))
    s = max(w / im.width, h / im.height)
    im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    x = (im.width - w) // 2; y = int((im.height - h) * .08)  # keep the head, crop from the top third
    return ImageOps.grayscale(im.crop((x, y, x + w, y + h))).convert('RGBA')  # b&w, like a ballot print

def ballot(key, name, party):
    rng = np.random.default_rng(abs(hash(key)) % 1000)
    base = np.array(PAPER, np.float32) + rng.normal(0, 3, (BH, BW, 1))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
    d.rectangle((22, 22, BW - 23, BH - 23), outline=(30, 30, 30), width=4)
    text_rtl(d, (BW * .7, 165), 'ג', GF(230), (15, 15, 15))
    text_rtl(d, (BW * .7, 300), party, F(54), (15, 15, 15))
    pw, ph, py = 500, 490, 350
    im.paste(photo(key, pw, ph), ((BW - pw) // 2, py)); d.rectangle(((BW - pw) // 2 - 3, py - 3, (BW + pw) // 2 + 2, py + ph + 2), outline=(15, 15, 15), width=4)
    text_rtl(d, (BW / 2, 935), name, F(78), (15, 15, 15))
    text_rtl(d, (BW / 2, 1025), 'ביטול פיצול היועמ״שית · 15.12.26', F(32), (90, 90, 90))
    # soft drop shadow around the slip
    m = 50; out = Image.new('RGBA', (BW + 2 * m, BH + 2 * m), (0, 0, 0, 0))
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((m + 10, m + 18, m + BW + 10, m + BH + 18), fill=(0, 0, 0, 150))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18))); out.alpha_composite(im, (m, m))
    return out

def stamp():
    w, h = 470, 236; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, w - 9, h - 9), 34, outline=INK, width=16)
    d.rounded_rectangle((34, 34, w - 35, h - 35), 20, outline=INK, width=5)
    text_rtl(d, (w / 2, h / 2 + 6), 'בעד', F(160), INK)
    rng = np.random.default_rng(7)  # rubber-stamp grain: knock holes in the ink
    n = Image.fromarray((rng.random((h // 3, w // 3)) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.2))
    keep = np.array(n) > 70
    a = np.array(im.getchannel('A')).astype(np.float32) * keep * 0.93
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im.rotate(14, Image.BICUBIC, expand=True)

SLIP_T = 2.9  # seconds into the single: the ג slip pops up under the text
def gimel_slip():
    w, h = 700, 880; m = 50; im = Image.new('RGBA', (w + 2 * m, h + 2 * m), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((m + 12, m + 20, m + w + 12, m + h + 20), fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im); d.rectangle((m, m, m + w, m + h), fill=(252, 252, 250))
    gf = FRL(600, 900); tf = ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeSans.ttf', 50, layout_engine=ImageFont.Layout.RAQM)
    d.text((m + w / 2, m + 340), 'ג', font=gf, fill=(24, 24, 24), anchor='mm', direction='rtl')
    text_rtl(d, (m + w / 2, m + 700), 'יהדות התורה והשבת', tf, (24, 24, 24))
    text_rtl(d, (m + w / 2, m + 770), 'אגודת ישראל - דגל התורה', tf, (24, 24, 24))
    return im

# ---------- static assets ----------
BALLOTS = [ballot(*m[:3]) for m in MKS]
ROT = [-4, 3.5, -2, 4]
STAMP = stamp()
SLIP = gimel_slip()
CLOSER_BG = C.bg()
HEAD1 = layer_text('ההצבעה על ביטול', F(96)); HEAD2 = layer_text('פיצול תפקיד היועמ״שית', F(96))
WHO = slant_layer('ומי הצביע בעד?', 92)
BTOP = layer_text('הצביעו בעד ביטול הפיצול', F(74)); BTOP2 = layer_text('חברי הכנסת של דגל התורה', F(48), PALE)
RES = layer_text('ביטול הפיצול אושר', F(70)); RES_BOX = slant_layer('59 בעד  ·  40 נגד', 96)
CL_BOX = slant_layer('הזכות', 190, pad=56, skew=34); CL1 = layer_text('לשמור על', F(170)); CL2 = layer_text('היועמ״שית!!', F(170))
CREDIT = layer_text('צילום: ערוץ הכנסת', F(30), (220, 220, 220), pad=12, shadow=False)
PANEL = (40, 700, 1040, 1122)
PANEL_C = (40, 380, 1040, 802)
PANEL_B = (40, 270, 1040, 692)  # roll-call footage window in part B
RES_BOX2 = slant_layer('ביטול הפיצול אושר', 92)  # footage window in part A (drawn by ffmpeg)

def frame(t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if t < T_B:  # ---- A
        d = ImageDraw.Draw(im); x0, y0, x1, y1 = PANEL
        d.rectangle((x0 - 6, y0 - 6, x1 + 5, y1 + 5), outline='white', width=6)
        text_rtl(d, (W / 2, 260), 'מליאת הכנסת · 15.12.26', F(46), PALE)
        for i, L in enumerate((HEAD1, HEAD2)):
            k = ease((t - .1 - .15 * i) / .5); paste_c(im, L, W / 2 + 80 * (1 - k), 390 + 120 * i, alpha=k)
        if t > 1.6:
            k = back((t - 1.6) / .3); paste_c(im, WHO, W / 2, 1330, scale=.6 + .4 * k, alpha=min(1, (t - 1.6) / .12))
        paste_c(im, CREDIT, W - 140, 1150)
        return im
    if t < T_C:  # ---- B: roll-call footage on top, ballot pile below, stamp lands on the 'בעד'
        d = ImageDraw.Draw(im); x0, y0, x1, y1 = PANEL_B
        k = ease((t - T_B) / .4); paste_c(im, BTOP, W / 2, 150 - 40 * (1 - k), alpha=k)
        d.rectangle((x0 - 6, y0 - 6, x1 + 5, y1 + 5), outline='white', width=6)
        paste_c(im, CREDIT, W - 140, y1 + 36)
        shake = (0, 0)
        for i, b in enumerate(BALLOTS):
            ti = BSTART[i]
            if t < ti: break
            f = ease((t - ti) / .4); cy = -700 + (1300 + 700) * f; rot = ROT[i] + (1 - f) * 18 * (1 if i % 2 else -1)
            layer = b.copy(); ts = STAMP_AT[i]
            if t >= ts:
                s = (t - ts) / .12; sc = 1.0 if s >= 1 else 2.3 - 1.3 * ease(s)
                st = STAMP if sc == 1.0 else STAMP.resize((int(STAMP.width * sc), int(STAMP.height * sc)), Image.BICUBIC)
                if sc != 1.0:
                    st = st.copy(); st.putalpha(st.getchannel('A').point(lambda v: int(v * min(1, s * 1.3 + .2))))
                layer.alpha_composite(st, (int(50 + 190 - st.width / 2), int(50 + 190 - st.height / 2)))
                if 0 <= t - ts < .2:
                    a = 14 * (1 - (t - ts) / .2); shake = (a * math.sin((t - ts) * 90), a * math.cos((t - ts) * 70))
            if i + 1 < len(BALLOTS) and t >= BSTART[i + 1]:  # older slips sink back into the pile
                dim = min(1, (t - BSTART[i + 1]) / .3)
                veil = Image.new('RGBA', layer.size, (14, 24, 40, 0)); veil.putalpha(layer.getchannel('A').point(lambda v: int(v * .38 * dim)))
                layer.alpha_composite(veil)
            paste_c(im, layer, W / 2, cy, scale=.78, rot=rot)
        if shake != (0, 0):
            out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); out.paste(im, (int(shake[0]), int(shake[1]))); im = out
        return im
    if t < T_D:  # ---- C: the chair reads the result (footage + his voice), counters underneath
        k = ease((t - T_C) / .35)
        im.alpha_composite(Image.new('RGBA', (W, H), (6, 18, 40, int(215 * k))))
        d = ImageDraw.Draw(im); x0, y0, x1, y1 = PANEL_C
        im.paste((0, 0, 0, 0), (x0, y0, x1, y1))  # keep the footage window clear of the veil
        d.rectangle((x0 - 6, y0 - 6, x1 + 5, y1 + 5), outline=(255, 255, 255, int(255 * k)), width=6)
        text_rtl(d, (W / 2, 290), 'תוצאות ההצבעה', F(64), PALE)
        paste_c(im, CREDIT, W - 140, y1 + 40)
        tc = T_C + 0.6  # "בעד 59, נגד 40" starts ~0.6s into the read-out
        if t > tc:
            n_for = int(round(59 * ease((t - tc) / 1.0))); n_ag = int(round(40 * ease((t - tc) / 1.0))); fn = F(230, 'Heebo-Black.ttf')
            d.text((W * .70, 1040), str(n_for), font=fn, fill=RED, anchor='mm'); text_rtl(d, (W * .70, 1210), 'בעד', F(80), RED)
            d.text((W * .30, 1040), str(n_ag), font=fn, fill=GREEN, anchor='mm'); text_rtl(d, (W * .30, 1210), 'נגד', F(80), GREEN)
            d.line((W / 2, 930, W / 2, 1250), fill=(255, 255, 255, 120), width=4)
        tb = T_C + 3.0
        if t > tb:
            kk = back((t - tb) / .3); paste_c(im, RES_BOX2, W / 2, 1460, scale=.6 + .4 * kk, alpha=min(1, (t - tb) / .12))
        return im
    # ---- D closer (opaque)
    u = t - T_D; im = CLOSER_BG.copy()
    beats = [3.65, 6.05, 7.6]
    pulse = 1 + max([.035 * max(0, 1 - (u - b) / .25) for b in beats if u >= b] + [0])
    if u > .1:
        k = back((u - .1) / .28); paste_c(im, CL_BOX, W / 2, 560, scale=(1.5 - .5 * k) * pulse, alpha=min(1, (u - .1) / .1))
    if u > 1.25:
        k = ease((u - 1.25) / .35); paste_c(im, CL1, W / 2, 770 + 60 * (1 - k), alpha=k, scale=pulse)
    if u > 2.0:
        k = back((u - 2.0) / .3); paste_c(im, CL2, W / 2, 980, scale=(.7 + .3 * k) * pulse, alpha=min(1, (u - 2.0) / .1))
    if u > SLIP_T:  # like their closer: the ג ballot slip pops up underneath
        k = back((u - SLIP_T) / .35); paste_c(im, SLIP, W / 2, 1530 + 120 * (1 - min(1, (u - SLIP_T) / .35)), scale=(.3 + .2 * k) * pulse, alpha=min(1, (u - SLIP_T) / .12), rot=4)
    if u > DUR - T_D - .7:  # fade out
        im.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * min(1, (u - (DUR - T_D - .7)) / .6)))))
    return im

def thumps(path):
    sr = 48000; n = int(DUR * sr); x = np.zeros(n)
    rng = np.random.default_rng(1)
    for i in range(len(MKS)):
        t0 = int(STAMP_AT[i] * sr); L = int(.35 * sr); tt = np.arange(L) / sr
        hit = .9 * np.sin(2 * np.pi * (55 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 11) + .35 * rng.normal(0, 1, L) * np.exp(-tt * 70)
        x[t0:t0 + L] += hit[:max(0, min(L, n - t0))]
    for t_ in BSTART:  # paper landing swish
        t0 = int((t_ + .3) * sr); L = int(.18 * sr); tt = np.arange(L) / sr
        x[t0:t0 + L] += .12 * rng.normal(0, 1, L) * np.exp(-tt * 25)
    y = (np.clip(x, -1, 1) * 32000).astype(np.int16)
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes())

def render(out, preview_only=False):
    if preview_only:
        for t in (2.5, STAMP_AT[1] + .5, T_C - .3, T_C + 4.0, T_D + 5.0):
            frame(t).save(HERE + f'/preview_{t:.1f}.png')
        return
    sfx = HERE + '/sfx.wav'; thumps(sfx)
    x0, y0, x1, y1 = PANEL
    fc = (f"[0:v]fps={FPS},crop=1280:540:0:0,split[a][b];"
          f"[a]scale=-2:1920,crop={W}:{H},gblur=sigma=28,eq=brightness=-0.22:saturation=0.7,colorbalance=bs=0.18:bm=0.08[bg];"
          f"[b]scale={x1 - x0}:{y1 - y0}[pn];"
          f"[bg][pn]overlay={x0}:{y0}:enable='lt(t,{T_B})'[v0];"
          f"[5:v]fps={FPS},crop=1280:540:0:0,scale={PANEL_C[2] - PANEL_C[0]}:{PANEL_C[3] - PANEL_C[1]},setpts=PTS-STARTPTS+{T_C}/TB[an];"
          f"[v0][an]overlay={PANEL_C[0]}:{PANEL_C[1]}:eof_action=pass:enable='between(t,{T_C},{T_D})'[w];")
    prev = 'w'
    for i, m in enumerate(MKS):  # roll-call clips: footage in the top window + the secretary's voice
        L = m[4] - m[3]
        fc += (f"[{6 + i}:v]fps={FPS},crop=1280:540:0:0,scale={PANEL_B[2] - PANEL_B[0]}:{PANEL_B[3] - PANEL_B[1]},setpts=PTS-STARTPTS+{BSTART[i]}/TB[r{i}];"
               f"[{prev}][r{i}]overlay={PANEL_B[0]}:{PANEL_B[1]}:eof_action=pass:enable='between(t,{BSTART[i]},{BSTART[i] + L + HOLD})'[w{i}];"
               f"[{6 + i}:a]atrim=0:{L},asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st={L - .15}:d=0.15,volume=1.6,aformat=channel_layouts=stereo,adelay={int(BSTART[i] * 1000)}|{int(BSTART[i] * 1000)}[q{i}];")
        prev = f'w{i}'
    fc += (f"[{prev}][1:v]overlay=0:0:format=auto,format=yuv420p[v];"
           f"[2:a]atrim=0.4:{0.4 + T_D + .3},asetpts=PTS-STARTPTS,volume='0.8-0.68*clip((t-{T_B - .3})/0.3,0,1)':eval=frame,afade=t=out:st={T_D - .3}:d=0.6[j];"
           f"[5:a]atrim=0:{ANN_DUR},asetpts=PTS-STARTPTS,afade=t=in:d=0.1,afade=t=out:st={ANN_DUR - .3}:d=0.3,volume=1.6,aformat=channel_layouts=stereo,adelay={int(T_C * 1000)}|{int(T_C * 1000)}[k];"
           f"[3:a]adelay={int(T_D * 1000)}|{int(T_D * 1000)},volume=1.0[s];"
           f"[4:a]volume=0.9,aformat=channel_layouts=stereo[x];"
           + ''.join(f'[q{i}]' for i in range(len(MKS))) +
           f"[j][s][x][k]amix=inputs={4 + len(MKS)}:normalize=0:duration=longest,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5[aout]")
    cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(VOTE_SS), '-t', str(DUR), '-i', HERE + '/src/vote.mp4',
           '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', HERE + '/src/jingle.mp4', '-i', SINGLE, '-i', sfx,
           '-ss', str(ANN_SS), '-t', str(ANN_DUR), '-i', HERE + '/src/vote.mp4',
           *sum((['-ss', str(m[3]), '-t', str(m[4] - m[3] + HOLD), '-i', HERE + '/src/vote.mp4'] for m in MKS), []),
           '-filter_complex', fc, '-map', '[v]', '-map', '[aout]', '-t', str(DUR),
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    render(HERE + '/utj-ag-reel-9x16.mp4', preview_only='--preview' in sys.argv)
