"""Animation-first temple reel (Kailasa). Motion graphics with cairo + Pillow text.
usage: python3 anim.py [stills]
Uses voice lines from /home/claude/reel3 (vo_*.wav, lines.json).
"""
import sys, os, math, json, subprocess
import numpy as np, cv2, cairocffi as cairo, soundfile as sf
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
VO = '/home/claude/reel3'; OUT = '/home/claude/reel4'
FD = '/home/claude/fonts/'
HI = FD + 'noto-sans-devanagari-devanagari-700-normal.ttf'
EN = FD + 'noto-sans-devanagari-latin-700-normal.ttf'
ENS = FD + 'noto-serif-devanagari-latin-700-normal.ttf'
os.makedirs(f'{OUT}/scenes', exist_ok=True)
lines = json.load(open(f'{VO}/lines.json'))
GAP = 0.12; SR = 24000
durs = [len(sf.read(f'{VO}/vo_{i}.wav')[0]) / SR + GAP for i in range(len(lines))]
starts = np.cumsum([0] + durs[:-1]); TOTAL = sum(durs)
rng = np.random.default_rng(3)

# ---------- easing ----------
def cl(x): return max(0.0, min(1.0, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def back(x, s=1.9): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def bounce(x):
    x = cl(x)
    if x < 1 / 2.75: return 7.5625 * x * x
    if x < 2 / 2.75: x -= 1.5 / 2.75; return 7.5625 * x * x + .75
    if x < 2.5 / 2.75: x -= 2.25 / 2.75; return 7.5625 * x * x + .9375
    x -= 2.625 / 2.75; return 7.5625 * x * x + .984375
def seg(t, a, b): return cl((t - a) / (b - a))

# ---------- colours ----------
def hx(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
NIGHT = hx('1b1035'); DUSK = hx('e8743b'); GOLD = hx('f4c462'); SAFF = hx('ff9933')
ROCK = hx('6b5446'); ROCK_D = hx('3f2f27'); ROCK_L = hx('9c7e69'); CREAM = hx('fff3e0'); RED = hx('e53935')
SNOW = hx('eef4ff')

def bg(c, top=NIGHT, bot=DUSK, sun=True, t=0):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    c.set_source(g); c.paint()
    if sun:
        r = cairo.RadialGradient(W * .7, 620, 10, W * .7, 620, 460)
        r.add_color_stop_rgba(0, 1, .85, .5, .9); r.add_color_stop_rgba(.25, 1, .65, .3, .35); r.add_color_stop_rgba(1, 1, .5, .2, 0)
        c.set_source(r); c.paint()
    # drifting dust particles
    c.set_source_rgba(1, .9, .7, .35)
    for k in range(40):
        x = (k * 97.3 + t * 18 * (1 + k % 3)) % W; y = (k * 211.7 + t * 9 * (k % 5)) % H
        c.arc(x, y, 1.5 + k % 3, 0, 2 * math.pi); c.fill()

def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); c.close_path()

def rock_block(c, x, y, w, h, cracks=0.0):
    c.save(); rrect(c, x, y, w, h, 40)
    g = cairo.LinearGradient(x, y, x + w, y + h); g.add_color_stop_rgb(0, *ROCK_L); g.add_color_stop_rgb(1, *ROCK_D)
    c.set_source(g); c.fill_preserve(); c.set_source_rgb(*ROCK_D); c.set_line_width(6); c.stroke()
    c.set_source_rgba(*ROCK_D, .7); c.set_line_width(4)
    for k in range(6):
        yy = y + h * (k + 1) / 7
        c.move_to(x + 20, yy)
        for xx in range(int(x + 20), int(x + w - 20), 40): c.line_to(xx, yy + 8 * math.sin(xx / 30 + k))
        c.stroke()
    if cracks > 0:
        c.set_source_rgba(1, .8, .4, cracks); c.set_line_width(5)
        for k in range(5):
            sx = x + w * (.2 + .15 * k); c.move_to(sx, y)
            for j in range(1, 6): c.line_to(sx + 25 * math.sin(j * 2.3 + k), y + h * .18 * j * cracks)
            c.stroke()
    c.restore()

def temple(c, cx, base, s=1.0, col=ROCK_L, dark=ROCK_D, glow=0.0):
    c.save(); c.translate(cx, base); c.scale(max(s, 1e-3), max(s, 1e-3))
    if glow > 0:
        r = cairo.RadialGradient(0, -500, 20, 0, -500, 700); r.add_color_stop_rgba(0, 1, .8, .4, .5 * glow); r.add_color_stop_rgba(1, 1, .6, .2, 0)
        c.set_source(r); c.rectangle(-700, -1300, 1400, 1400); c.fill()
    c.set_source_rgb(*dark); c.rectangle(-340, -160, 680, 160); c.fill()
    for i in range(8):  # elephant frieze
        x = -310 + i * 80; c.set_source_rgb(*col)
        c.arc(x + 30, -90, 26, math.pi, 2 * math.pi); c.line_to(x + 56, -45); c.line_to(x + 4, -45); c.close_path(); c.fill()
    c.set_source_rgb(*col); c.rectangle(-290, -400, 580, 240); c.fill()
    c.set_source_rgb(*dark)
    for i in range(7): c.rectangle(-262 + i * 82, -372, 28, 190); c.fill()
    c.rectangle(-310, -425, 620, 26); c.fill()
    widths = [500, 420, 340, 260, 180]
    for k, w in enumerate(widths):
        y = -425 - (k + 1) * 90
        c.move_to(-w / 2, y + 90); c.line_to(-w / 2 + 24, y); c.line_to(w / 2 - 24, y); c.line_to(w / 2, y + 90); c.close_path()
        c.set_source_rgb(*col); c.fill()
        c.set_source_rgb(*dark); n = max(3, w // 70)
        for j in range(n):
            xx = -w / 2 + 40 + j * (w - 80) / (n - 1)
            c.arc(xx, y + 48, 15, math.pi, 2 * math.pi); c.line_to(xx + 15, y + 76); c.line_to(xx - 15, y + 76); c.close_path(); c.fill()
    y = -425 - 5 * 90
    c.set_source_rgb(*col); c.arc(0, y, 90, math.pi, 2 * math.pi); c.close_path(); c.fill()
    c.set_source_rgb(*GOLD); c.rectangle(-13, y - 140, 26, 56); c.fill(); c.arc(0, y - 100, 24, 0, 2 * math.pi); c.fill()
    c.restore()

def hammer(c, x, y, ang, s=1.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(max(s, 1e-3), max(s, 1e-3))
    c.set_source_rgb(*hx('8d5a2b')); c.rectangle(-8, 0, 16, 170); c.fill()
    c.set_source_rgb(*hx('9aa0a6')); rrect(c, -55, -30, 110, 50, 10); c.fill()
    c.restore()

def chisel(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.rotate(-0.35); c.scale(max(s, 1e-3), max(s, 1e-3))
    c.set_source_rgb(*hx('b0b6bc')); c.move_to(-10, 0); c.line_to(10, 0); c.line_to(14, -140); c.line_to(-14, -140); c.close_path(); c.fill()
    c.set_source_rgb(*hx('8d5a2b')); c.rectangle(-16, -200, 32, 62); c.fill()
    c.restore()

def sparks(c, x, y, p, n=18, seed=0):
    r = np.random.default_rng(seed)
    for k in range(n):
        a = r.uniform(-math.pi, 0); v = r.uniform(120, 340)
        px = x + math.cos(a) * v * p; py = y + math.sin(a) * v * p + 400 * p * p
        c.set_source_rgba(1, .85 - .4 * p, .3, 1 - p); c.arc(px, py, 6 * (1 - p) + 1, 0, 2 * math.pi); c.fill()

def xmark(c, x, y, p, size=110):
    c.save(); c.set_source_rgb(*RED); c.set_line_width(22); c.set_line_cap(cairo.LINE_CAP_ROUND)
    p1, p2 = cl(p * 2), cl(p * 2 - 1)
    c.move_to(x - size, y - size); c.line_to(x - size + 2 * size * p1, y - size + 2 * size * p1); c.stroke()
    if p2 > 0: c.move_to(x + size, y - size); c.line_to(x + size - 2 * size * p2, y - size + 2 * size * p2); c.stroke()
    c.restore()

def brick_icon(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(max(s, 1e-3), max(s, 1e-3)); c.set_source_rgb(*hx('c0583c'))
    for r in range(3):
        for k in range(3):
            c.rectangle(-120 + k * 82 + (r % 2) * 40, -75 + r * 52, 74, 44)
    c.fill(); c.restore()

def bag_icon(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(max(s, 1e-3), max(s, 1e-3)); c.set_source_rgb(*hx('b8b8b8'))
    rrect(c, -90, -100, 180, 200, 30); c.fill(); c.set_source_rgb(*hx('777777')); c.rectangle(-60, -20, 120, 40); c.fill(); c.restore()

def joint_icon(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(max(s, 1e-3), max(s, 1e-3)); c.set_source_rgb(*ROCK_L)
    c.rectangle(-120, -60, 115, 120); c.rectangle(5, -60, 115, 120); c.fill()
    c.set_source_rgb(*hx('d9d9d9')); c.rectangle(-5, -70, 10, 140); c.fill(); c.restore()

def elephant(c, x, y, s, col):
    c.save(); c.translate(x, y); c.scale(max(s, 1e-3), max(s, 1e-3)); c.set_source_rgb(*col)
    c.save(); c.scale(1, .7); c.arc(0, -140, 120, 0, 2 * math.pi); c.restore(); c.fill()
    c.arc(-115, -125, 62, 0, 2 * math.pi); c.fill()
    c.move_to(-165, -110); c.curve_to(-200, -40, -190, 20, -160, 40); c.line_to(-140, 30); c.curve_to(-160, 0, -165, -50, -130, -90); c.fill()
    for lx in (-70, -20, 40, 85): c.rectangle(lx, -90, 36, 90); c.fill()
    c.restore()

def pillar(c, x, y, s, col):
    c.save(); c.translate(x, y); c.scale(max(s, 1e-3), max(s, 1e-3)); c.set_source_rgb(*col)
    c.rectangle(-45, -420, 90, 420); c.rectangle(-70, -450, 140, 40); c.rectangle(-70, -40, 140, 40); c.fill()
    c.set_source_rgba(0, 0, 0, .25)
    for k in range(5): c.rectangle(-45, -380 + k * 75, 90, 10)
    c.fill(); c.restore()

def statue(c, x, y, s, col):
    c.save(); c.translate(x, y); c.scale(max(s, 1e-3), max(s, 1e-3)); c.set_source_rgb(*col)
    c.arc(0, -330, 48, 0, 2 * math.pi); c.fill()
    c.move_to(-70, -270); c.line_to(70, -270); c.line_to(95, -60); c.line_to(-95, -60); c.close_path(); c.fill()
    c.save(); c.scale(1, .45); c.arc(0, -60 / .45, 120, 0, 2 * math.pi); c.restore(); c.fill()
    c.rectangle(-130, -40, 260, 40); c.fill(); c.restore()

def mountain(c, cx, base, s, p_snow=1.0):
    c.save(); c.translate(cx, base); c.scale(max(s, 1e-3), max(s, 1e-3))
    c.move_to(-520, 0); c.line_to(-140, -520); c.line_to(0, -700); c.line_to(160, -500); c.line_to(540, 0); c.close_path()
    g = cairo.LinearGradient(0, -700, 0, 0); g.add_color_stop_rgb(0, .55, .6, .75); g.add_color_stop_rgb(1, .22, .2, .35)
    c.set_source(g); c.fill()
    c.move_to(-140, -520); c.line_to(0, -700); c.line_to(160, -500); c.line_to(90, -470); c.line_to(30, -520); c.line_to(-40, -460); c.close_path()
    c.set_source_rgba(*SNOW, p_snow); c.fill(); c.restore()

def crown(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(max(s, 1e-3), max(s, 1e-3)); c.set_source_rgb(*GOLD)
    c.move_to(-110, 40); c.line_to(-110, -40); c.line_to(-55, 0); c.line_to(0, -70); c.line_to(55, 0); c.line_to(110, -40); c.line_to(110, 40); c.close_path(); c.fill()
    c.set_source_rgb(*RED)
    for xx, yy in ((-110, -48), (0, -80), (110, -48)): c.arc(xx, yy, 14, 0, 2 * math.pi); c.fill()
    c.restore()

def pin(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(max(s, 1e-3), max(s, 1e-3))
    c.move_to(0, 70); c.curve_to(-62, 0, -52, -64, 0, -64); c.curve_to(52, -64, 62, 0, 0, 70)
    c.set_source_rgb(*SAFF); c.fill(); c.arc(0, -12, 22, 0, 2 * math.pi); c.set_source_rgb(*NIGHT); c.fill(); c.restore()

def bubble(c, x, y, s, col):
    c.save(); c.translate(x, y); c.scale(max(s, 1e-3), max(s, 1e-3)); c.set_source_rgb(*col)
    rrect(c, -110, -80, 220, 140, 40); c.fill(); c.move_to(-40, 55); c.line_to(-70, 110); c.line_to(10, 58); c.fill()
    c.set_source_rgb(*NIGHT)
    for k in (-50, 0, 50): c.arc(k, -10, 14, 0, 2 * math.pi); c.fill()
    c.restore()

# ---------- text layers ----------
_f = {}
def font(p, s):
    if (p, s) not in _f: _f[(p, s)] = ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)
    return _f[(p, s)]
_tl = {}
def text(t, fp, sz, col, y, lang=None, st=8, x=None):
    k = (t, fp, sz, col, y, x)
    if k in _tl: return _tl[k]
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font(fp, sz)
    kw = {'language': lang} if lang else {}
    bb = d.textbbox((0, 0), t, font=f, stroke_width=st, **kw)
    xx = (W - (bb[2] - bb[0])) / 2 - bb[0] if x is None else x - (bb[2] - bb[0]) / 2 - bb[0]
    d.text((xx, y), t, font=f, fill=tuple(int(v * 255) for v in col) + (255,), stroke_width=st, stroke_fill=(0, 0, 0, 255), **kw)
    a = np.array(im).astype(np.uint16); a[:, :, :3] = a[:, :, :3] * a[:, :, 3:4] // 255
    _tl[k] = a.astype(np.uint8); return _tl[k]
def over(base, o, alpha=1.0):
    if alpha <= 0: return base
    a = o[:, :, 3:4].astype(np.uint16); cc = o[:, :, :3].astype(np.uint16)
    if alpha < 1: a = (a * alpha).astype(np.uint16); cc = (cc * alpha).astype(np.uint16)
    return ((base.astype(np.uint16) * (255 - a)) // 255 + cc).astype(np.uint8)
def pop(layer, p, cy):
    s = 0.4 + 0.6 * back(p)
    if abs(s - 1) < 1e-3: return layer
    return cv2.warpAffine(layer, cv2.getRotationMatrix2D((W / 2, cy), 0, s), (W, H), borderValue=(0, 0, 0, 0))

def surf():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); return s, cairo.Context(s)
def to_rgb(s):
    return np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)[:, :, [2, 1, 0]].copy()

# real photo card ("proof" moment)
def photo_card(path):
    im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
    h, w = im.shape[:2]; cw = 760; ch = int(cw * 0.72)
    s = max(cw / w, ch / h); im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    y0 = (im.shape[0] - ch) // 2; x0 = (im.shape[1] - cw) // 2; im = im[y0:y0 + ch, x0:x0 + cw]
    card = np.full((ch + 60, cw + 40, 3), 250, np.uint8); card[20:20 + ch, 20:20 + cw] = im
    return card
CARD = photo_card('/home/claude/dl/kailasa/09.jpg')
def place_card(img, p, label_layer):
    if p <= 0: return img
    ang = -6 + 4 * (1 - back(p)); s = 0.3 + 0.7 * back(p)
    ch, cw = CARD.shape[:2]
    M = cv2.getRotationMatrix2D((cw / 2, ch / 2), ang, s); M[0, 2] += W / 2 - cw / 2; M[1, 2] += 760 - ch / 2
    mask = cv2.warpAffine(np.full((ch, cw), 255, np.uint8), M, (W, H))
    warped = cv2.warpAffine(CARD, M, (W, H))
    m = (mask[:, :, None].astype(np.uint16))
    img = ((img.astype(np.uint16) * (255 - m) + warped.astype(np.uint16) * m) // 255).astype(np.uint8)
    return over(img, label_layer, cl(p * 2 - 0.5))

# ---------- scenes: f(t, d) -> rgb ----------
def s_hook(t, d):
    s, c = surf(); bg(c, t=t)
    # camera shake on impact
    imp = 0.55; sh = max(0, 1 - (t - imp) / 0.35) if t > imp else 0
    c.translate(rng.normal(0, 18 * sh), rng.normal(0, 18 * sh))
    drop = bounce(seg(t, 0, imp + 0.25)); y = -900 + (980 + 900) * drop
    cr = seg(t, 1.0, 2.2)
    rock_block(c, 140, y - 330, 800, 760, cracks=cr)
    # chunks flying off rock after 2.2s
    if t > 2.0:
        p = seg(t, 2.0, d)
        rr = np.random.default_rng(11)
        for k in range(26):
            a = rr.uniform(0, 2 * math.pi); v = rr.uniform(300, 900)
            px = W / 2 + math.cos(a) * v * p; py = 900 + math.sin(a) * v * p * .7 + 600 * p * p
            c.save(); c.translate(px, py); c.rotate(p * 6 + k); c.set_source_rgb(*(ROCK_L if k % 2 else ROCK))
            c.rectangle(-30, -22, 60, 44); c.fill(); c.restore()
    img = to_rgb(s)
    # counter
    if t > 0.8:
        val = int(200000 * ease(seg(t, 0.8, 2.0)))
        v=str(val); v=(v[:-3] and (','.join([v[:-3][::-1][i:i+2] for i in range(0,len(v[:-3]),2)])[::-1]+',') or '')+v[-3:]
        img = over(img, text(v, EN, 150, GOLD, 300, st=10))
        img = over(img, text('टन पत्थर', HI, 90, CREAM, 480, 'hi'))
    if t > 2.6:
        img = over(img, pop(text('?', EN, 420, RED, 1020, st=14), seg(t, 2.6, 2.9), 1260))
    return img

def s_where(t, d):
    s, c = surf(); bg(c, top=hx('120a26'), bot=hx('7a3a2c'), t=t)
    p1 = seg(t, 0, 1.6)
    img = None
    if t < 1.9:  # location card: India -> Maharashtra -> Ellora with pins
        labels = [('INDIA', 360), ('MAHARASHTRA', 560), ('ELLORA', 760)]
        c.set_source_rgba(1, 1, 1, .12); c.set_line_width(6); c.set_dash([18, 16])
        c.move_to(W / 2, 430); c.line_to(W / 2, 430 + 400 * ease(p1)); c.stroke(); c.set_dash([])
        for k, (lb, yy) in enumerate(labels):
            pk = seg(t, k * 0.45, k * 0.45 + 0.35)
            if pk > 0: pin(c, 110, yy + 50, back(pk))
        img = to_rgb(s)
        for k, (lb, yy) in enumerate(labels):
            pk = seg(t, k * 0.45, k * 0.45 + 0.35)
            img = over(img, text(lb, ENS, 96 if k == 2 else 70, GOLD if k == 2 else CREAM, yy, st=6), pk)
        return img
    # temple reveal with iris
    t2 = t - 1.9; z = 1.25 - 0.2 * ease(seg(t2, 0, d - 1.9))
    c.save(); c.translate(W / 2, 1300); c.scale(z, z); c.translate(-W / 2, -1300)
    c.set_source_rgb(*ROCK_D); c.rectangle(-200, 900, W + 400, 1400); c.fill()
    temple(c, W / 2, 1500, 1.0, glow=ease(seg(t2, 0.3, 1.2)))
    c.restore()
    img = to_rgb(s)
    title = 'KAILASA'
    for k, ch in enumerate(title):
        pk = seg(t2, 0.2 + k * 0.08, 0.45 + k * 0.08)
        img = over(img, pop(text(ch, ENS, 150, GOLD, 230, x=W / 2 + (k - 3) * 112), pk, 320), pk)
    img = over(img, text('कैलाश मंदिर एलोरा', HI, 72, CREAM, 420, 'hi'), seg(t2, 0.9, 1.2))
    return img

def s_carve(t, d):
    s, c = surf(); bg(c, t=t)
    split = t < 2.0
    if split:  # comparison: normal temples bottom-up vs Kailasa top-down
        p = seg(t, 0.1, 1.9)
        c.set_source_rgba(1, 1, 1, .15); c.rectangle(W / 2 - 3, 300, 6, 1150); c.fill()
        # left: bricks stacking up
        n = int(12 * p)
        for k in range(n):
            r, col = divmod(k, 3); c.set_source_rgb(*hx('c0583c'))
            c.rectangle(80 + col * 120 + (r % 2) * 30, 1300 - r * 90, 110, 80); c.fill()
        # right: block being cut from top
        rock_block(c, 600, 700, 400, 700)
        cut = 700 + 650 * p
        c.set_source_rgb(*NIGHT); c.rectangle(600, 690, 400, cut - 690); c.fill()
        c.save(); c.rectangle(600, 690, 400, cut - 690); c.clip(); temple(c, 800, 1400, 0.55, col=ROCK_L); c.restore()
        # arrows
        c.set_source_rgb(*GOLD); c.set_line_width(14)
        c.move_to(270, 1450); c.line_to(270, 560); c.stroke(); c.move_to(230, 610); c.line_to(270, 550); c.line_to(310, 610); c.stroke()
        c.move_to(800, 470); c.line_to(800, 640); c.stroke(); c.move_to(760, 600); c.line_to(800, 660); c.line_to(840, 600); c.stroke()
        img = to_rgb(s)
        img = over(img, text('आम मंदिर', HI, 64, CREAM, 300, 'hi', x=270))
        img = over(img, text('कैलाश', HI, 64, GOLD, 300, 'hi', x=800))
        return img
    t2 = t - 2.0; dd = d - 2.0; p = seg(t2, 0, dd - 0.3)
    c.save(); z = 1.0 + 0.08 * p; c.translate(W / 2, 1100); c.scale(z, z); c.translate(-W / 2, -1100)
    c.set_source_rgb(*ROCK_D); c.rectangle(-100, 700, W + 200, 1300); c.fill()
    cut = 380 + 1150 * p
    c.save(); c.rectangle(0, 0, W, cut); c.clip()
    c.set_source_rgb(*hx('201410')); c.rectangle(100, 700, W - 200, 900); c.fill()
    temple(c, W / 2, 1500, 1.0); c.restore()
    c.save(); c.rectangle(0, cut, W, H); c.clip(); rock_block(c, 100, 360, W - 200, 1250); c.restore()
    c.set_source_rgba(1, .8, .4, .9); c.set_line_width(6); c.move_to(100, cut); c.line_to(W - 100, cut); c.stroke()
    # hammer strikes
    ph = (t2 * 2.6) % 1; hx_ = 300 + 480 * ((int(t2 * 2.6) * 0.37) % 1)
    chisel(c, hx_, cut + 4, 0.9)
    hammer(c, hx_ + 120, cut - 230, -0.9 + 1.0 * (1 - abs(math.sin(ph * math.pi))), 0.9)
    if ph < 0.35: sparks(c, hx_, cut, ph / 0.35, seed=int(t2 * 2.6))
    c.restore()
    img = to_rgb(s)
    img = over(img, text('ऊपर से नीचे', HI, 96, GOLD, 230, 'hi'))
    return img

def s_noBrick(t, d):
    s, c = surf(); bg(c, top=hx('140c2a'), bot=hx('4a2a3a'), sun=False, t=t)
    items = [(brick_icon, 250), (bag_icon, 540), (joint_icon, 830)]
    if t < 2.0:
        for k, (fn, x) in enumerate(items):
            pk = seg(t, k * 0.35, k * 0.35 + 0.3)
            if pk > 0: fn(c, x, 820, back(pk) * 1.05); xmark(c, x, 820, seg(t, k * 0.35 + 0.3, k * 0.35 + 0.6), 125)
        img = to_rgb(s)
        for k, (lb, x) in enumerate([('ईंट', 250), ('सीमेंट', 540), ('जोड़', 830)]):
            img = over(img, text(lb, HI, 70, CREAM, 1000, 'hi', x=x), seg(t, k * 0.35, k * 0.35 + 0.3))
        return img
    t2 = t - 2.0; p = seg(t2, 0, 1.0); m = seg(t2, 1.6, 2.4)
    col = ROCK_L
    # three objects pop, then slide into one rock
    xs = [250 + (W / 2 - 250) * ease(m), W / 2, 830 - (830 - W / 2) * ease(m)]
    if m < 1:
        elephant(c, xs[0] + 60, 1150, back(seg(t2, 0, .3)) * 1.35 * (1 - .6 * m), col)
        pillar(c, xs[1], 1180, back(seg(t2, .25, .55)) * 1.45 * (1 - .6 * m), col)
        statue(c, xs[2], 1170, back(seg(t2, .5, .8)) * 1.35 * (1 - .6 * m), col)
    if m > 0.6:
        rock_block(c, W / 2 - 320 * back(seg(m, .6, 1)), 520, 640 * back(seg(m, .6, 1)) + 1, 640, 0)
    img = to_rgb(s)
    if m > 0.7: img = over(img, pop(text('एक ही चट्टान', HI, 110, GOLD, 1230, 'hi'), seg(m, .7, 1), 1300))
    return img

def s_king(t, d):
    s, c = surf(); bg(c, top=hx('0f1a3a'), bot=hx('5a4a8a'), sun=False, t=t)
    p = seg(t, 0, 1.6)
    # timeline
    c.set_source_rgba(1, 1, 1, .3); c.set_line_width(8); c.move_to(80, 520); c.line_to(W - 80, 520); c.stroke()
    for k in range(9):
        x = 80 + k * (W - 160) / 8; c.arc(x, 520, 10, 0, 2 * math.pi); c.fill()
    mx = 80 + (W - 160) * (0.1 + 0.25 * ease(p))
    c.set_source_rgb(*GOLD); c.arc(mx, 520, 26, 0, 2 * math.pi); c.fill()
    crown(c, W / 2, 700, back(seg(t, 0.8, 1.2)) * 1.1)
    # Kailash mountain morphs into temple
    m = seg(t, 2.3, 3.6)
    c.push_group()
    mountain(c, W / 2, 1720, 0.85)
    c.pop_group_to_source(); c.paint_with_alpha(1 - m)
    if m > 0: c.push_group(); temple(c, W / 2, 1720, 0.8, glow=m); c.pop_group_to_source(); c.paint_with_alpha(m)
    img = to_rgb(s)
    img = over(img, text('8th CENTURY', EN, 72, GOLD, 380, st=6), 1 - seg(t, 1.8, 2.0))
    img = over(img, text('राजा कृष्ण प्रथम', HI, 84, CREAM, 790, 'hi'), seg(t, 1.0, 1.3))
    if t > 2.0: img = over(img, text('शिव का कैलाश', HI, 76, SNOW, 410, 'hi'), seg(t, 2.0, 2.3))
    return img

def s_mystery(t, d):
    s, c = surf(); bg(c, top=hx('07040f'), bot=hx('201020'), sun=False, t=t)
    # spotlight on rubble pile
    r = cairo.RadialGradient(W / 2, 1250, 20, W / 2, 1250, 600); r.add_color_stop_rgba(0, 1, .9, .7, .35); r.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(r); c.paint()
    rr = np.random.default_rng(5)
    for k in range(40):
        x = W / 2 + rr.normal(0, 170); y = 1450 - abs(rr.normal(0, 120))
        c.set_source_rgb(*(ROCK_L if k % 3 else ROCK)); c.save(); c.translate(x, y); c.rotate(k); c.rectangle(-40, -28, 80, 56); c.fill(); c.restore()
    img = to_rgb(s)
    for k, (x, y) in enumerate([(300, 900), (780, 820), (540, 650)]):
        pk = seg(t, 0.2 + k * 0.25, 0.5 + k * 0.25)
        wob = 1 + 0.06 * math.sin(t * 6 + k)
        img = over(img, pop(text('?', EN, int(220 * wob), GOLD, y, st=10, x=x), pk, y + 120), pk)
    img = place_card(img, seg(t, 1.6, 2.1), text('REAL PHOTO · ELLORA', EN, 40, CREAM, 1100, st=4))
    img = over(img, text('आज तक रहस्य', HI, 100, RED, 300, 'hi', st=9), seg(t, 1.2, 1.5))
    return img

def s_cta(t, d):
    s, c = surf(); bg(c, top=hx('1b1035'), bot=hx('e8743b'), t=t)
    temple(c, W / 2, 1750, 0.6, col=ROCK, dark=ROCK_D, glow=0.6)
    for k, (x, y, col) in enumerate([(260, 900, CREAM), (800, 760, GOLD), (560, 1080, SAFF)]):
        pk = seg(t, k * 0.2, k * 0.2 + 0.3)
        if pk > 0: bubble(c, x, y + 15 * math.sin(t * 5 + k), back(pk) * 0.9, col)
    img = to_rgb(s)
    img = over(img, pop(text('कमेंट करो', HI, 130, GOLD, 330, 'hi', st=10), seg(t, 0.4, 0.7), 420))
    return img

SCENES = [s_hook, s_where, s_carve, s_noBrick, s_king, s_mystery, s_cta]

# ---------- captions, chrome, transitions ----------
def chunks(t):
    ws = t.split(' '); out = []; cur = []
    for w in ws:
        cur.append(w)
        if len(cur) >= 3 or w[-1] in ',।…?!.': out.append(' '.join(cur)); cur = []
    if cur: out.append(' '.join(cur))
    return out
def clean(x):
    for ch in ',…।.!?"': x = x.replace(ch, '')
    return x.strip()
HANDLE = text('@the.temple.trail', EN, 34, (1, 1, 1), 1820, st=2)
CAP_Y = 1560
def transition(prev, cur, p, kind):
    if prev is None or p >= 1: return cur
    e = ease(p)
    if kind == 0:  # iris
        m = np.zeros((H, W), np.uint8); cv2.circle(m, (W // 2, H // 2), int(1150 * e), 255, -1, cv2.LINE_AA)
    elif kind == 1:  # push left
        dx = int(W * e); out = np.empty_like(cur); out[:, :W - dx] = prev[:, dx:]; out[:, W - dx:] = cur[:, :dx]
        return cv2.blur(out, (int(1 + 40 * math.sin(math.pi * p)) | 1, 1))
    elif kind == 2:  # zoom through + flash
        z = 1 + 2.5 * e; pz = cv2.warpAffine(prev, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H))
        out = cv2.addWeighted(pz, 1 - e, cur, e, 0); return cv2.add(out, np.full_like(out, int(160 * math.sin(math.pi * p))))
    else:  # diagonal wipe
        m = np.zeros((H, W), np.uint8); x = int(-H + (W + 2 * H) * e)
        cv2.fillPoly(m, [np.array([[0, 0], [x, 0], [x - H, H], [0, H]])], 255)
    m = cv2.GaussianBlur(m, (31, 31), 0)[:, :, None].astype(np.uint16)
    return ((cur.astype(np.uint16) * m + prev.astype(np.uint16) * (255 - m)) // 255).astype(np.uint8)

def render_all(stills=False):
    prev_last = None; sheet = []
    for i, l in enumerate(lines):
        d = durs[i]; n = int(round(d * FPS)); fn = SCENES[i]
        cks = chunks(l['t']); tot = sum(len(x) for x in cks); bounds = []; acc = 0
        for x in cks: bounds.append(acc / tot * (d - GAP)); acc += len(x)
        caps = [text(clean(x), HI, 92, (1, 1, 1), CAP_Y, 'hi', 8) for x in cks]
        frames = range(n) if not stills else [int(n * q) for q in (0.15, 0.45, 0.8)]
        if not stills:
            tmp = f'{OUT}/scenes/{i}.tmp.mp4'
            pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                   '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for fr in frames:
            t = fr / FPS; img = fn(t, d)
            img = transition(prev_last, img, fr / 9, i % 4) if i > 0 else img
            ci = max(j for j, b in enumerate(bounds) if b <= t + 1e-6); pp = cl((t - bounds[ci]) / .13)
            img = over(img, pop(caps[ci], 0.7 + 0.3 * pp, CAP_Y + 60), 0.5 + 0.5 * pp)
            img = over(img, HANDLE)
            x = int(W * (starts[i] + t) / TOTAL); img[0:12, :x] = (255, 200, 60)
            if stills: sheet.append(cv2.resize(img, (270, 480)))
            else: pr.stdin.write(img.tobytes())
            last = img
        if not stills:
            pr.stdin.close()
            if pr.wait() == 0: os.replace(tmp, f'{OUT}/scenes/{i}.mp4')
            else: sys.exit('ffmpeg failed')
            print('scene', i, flush=True)
        prev_last = fn(d - 1 / FPS, d)
    if stills:
        while len(sheet) % 7: sheet.append(np.zeros_like(sheet[0]))
        rows = [np.hstack(sheet[j:j + 7]) for j in range(0, len(sheet), 7)]
        cv2.imwrite(f'{OUT}/sheet.jpg', cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR))

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills': render_all(True); sys.exit()
    render_all()
    with open(f'{OUT}/list.txt', 'w') as f:
        for i in range(len(lines)): f.write(f"file 'scenes/{i}.mp4'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-c', 'copy', f'{OUT}/v.mp4'], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{OUT}/v.mp4', '-i', f'{VO}/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264',
                    '-preset', 'veryfast', '-crf', '24', '-maxrate', '5M', '-bufsize', '10M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                    '-shortest', '-movflags', '+faststart', f'{OUT}/Kailasa_Reel_v4_animated.mp4'], check=True)
    print('done', round(TOTAL, 1))
