"""Shared motion-graphics engine for Temple Trail reels.
A reel script defines `scenes` (one function per voice line: f(c, t, d) draws with cairo and
returns optional list of text overlays) and calls build(...).
"""
import sys, os, math, json, subprocess
import numpy as np, cv2, cairocffi as cairo, soundfile as sf
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SR = 1080, 1920, 30, 24000
FD = '/home/claude/fonts/'
HI = FD + 'noto-sans-devanagari-devanagari-700-normal.ttf'
HIS = FD + 'noto-serif-devanagari-devanagari-700-normal.ttf'
EN = FD + 'noto-sans-devanagari-latin-700-normal.ttf'
ENS = FD + 'noto-serif-devanagari-latin-700-normal.ttf'
GAP = 0.10
rng = np.random.default_rng(3)

# ---------- easing ----------
def cl(x): return max(0.0, min(1.0, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def back(x, s=1.9): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def elastic(x):
    x = cl(x)
    if x in (0, 1): return x
    return 2 ** (-10 * x) * math.sin((x * 10 - 0.75) * (2 * math.pi) / 3) + 1
def bounce(x):
    x = cl(x)
    if x < 1 / 2.75: return 7.5625 * x * x
    if x < 2 / 2.75: x -= 1.5 / 2.75; return 7.5625 * x * x + .75
    if x < 2.5 / 2.75: x -= 2.25 / 2.75; return 7.5625 * x * x + .9375
    x -= 2.625 / 2.75; return 7.5625 * x * x + .984375
def seg(t, a, b): return cl((t - a) / (b - a))
def hx(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def S(v): return max(v, 1e-3)

# ---------- cairo helpers ----------
def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); c.close_path()
def vgrad(c, top, bot, y0=0, y1=H):
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot); c.set_source(g); c.paint()
def glow(c, x, y, r, col, a=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
def dust(c, t, col=(1, .9, .7), a=.3, n=40):
    c.set_source_rgba(*col, a)
    for k in range(n):
        x = (k * 97.3 + t * 18 * (1 + k % 3)) % W; y = (k * 211.7 + t * 9 * (k % 5)) % H
        c.arc(x, y, 1.5 + k % 3, 0, 2 * math.pi); c.fill()
def surf():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); return s, cairo.Context(s)
def to_rgb(s): return np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)[:, :, [2, 1, 0]].copy()

# ---------- text ----------
_f = {}
def font(p, s):
    if (p, s) not in _f: _f[(p, s)] = ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)
    return _f[(p, s)]
_tl = {}
def text(t, fp, sz, col, y, lang=None, st=8, x=None, box=None):
    """premultiplied RGBA layer; col is 0-1 rgb; box=(rgba 0-1, pad) draws a pill behind"""
    k = (t, fp, sz, col, y, x, lang, st, box)
    if k in _tl: return _tl[k]
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font(fp, sz)
    kw = {'language': lang} if lang else {}
    bb = d.textbbox((0, 0), t, font=f, stroke_width=st, **kw)
    tw = bb[2] - bb[0]
    xx = (W - tw) / 2 - bb[0] if x is None else x - tw / 2 - bb[0]
    if box:
        col_b, pad = box
        d.rounded_rectangle((xx + bb[0] - pad, y + bb[1] - pad * .6, xx + bb[2] + pad, y + bb[3] + pad * .6), 26, fill=tuple(int(v * 255) for v in col_b))
    d.text((xx, y), t, font=f, fill=tuple(int(v * 255) for v in col) + (255,), stroke_width=st, stroke_fill=(0, 0, 0, 255), **kw)
    a = np.array(im).astype(np.uint16); a[:, :, :3] = a[:, :, :3] * a[:, :, 3:4] // 255
    _tl[k] = a.astype(np.uint8); return _tl[k]
def hi(t, sz, col, y, **kw): return text(t, HI, sz, col, y, 'hi', **kw)
def en(t, sz, col, y, serif=False, **kw): return text(t, ENS if serif else EN, sz, col, y, None, **kw)
def over(base, o, alpha=1.0):
    if alpha <= 0.001: return base
    a = o[:, :, 3:4].astype(np.uint16); cc = o[:, :, :3].astype(np.uint16)
    if alpha < 1: a = (a * alpha).astype(np.uint16); cc = (cc * alpha).astype(np.uint16)
    return ((base.astype(np.uint16) * (255 - a)) // 255 + cc).astype(np.uint8)
def pop(layer, p, cy, cx=W / 2, kind='back'):
    s = {'back': 0.4 + 0.6 * back(p), 'elastic': 0.3 + 0.7 * elastic(p), 'drop': 1.0}[kind]
    if abs(s - 1) < 1e-3: return layer
    return cv2.warpAffine(layer, cv2.getRotationMatrix2D((cx, cy), 0, s), (W, H), borderValue=(0, 0, 0, 0))
def slide(layer, p, dx=0, dy=0):
    e = 1 - ease(p)
    if e < 1e-3: return layer
    return cv2.warpAffine(layer, np.float32([[1, 0, dx * e], [0, 1, dy * e]]), (W, H), borderValue=(0, 0, 0, 0))

# ---------- real photo card ----------
_cards = {}
def photo_card(path, cw=760, ratio=0.72):
    if path in _cards: return _cards[path]
    im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
    h, w = im.shape[:2]; ch = int(cw * ratio); s = max(cw / w, ch / h)
    im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    y0 = (im.shape[0] - ch) // 2; x0 = (im.shape[1] - cw) // 2; im = im[y0:y0 + ch, x0:x0 + cw]
    card = np.full((ch + 60, cw + 40, 3), 250, np.uint8); card[20:20 + ch, 20:20 + cw] = im
    _cards[path] = card; return card
def place_card(img, path, p, cy=760, ang0=-6):
    if p <= 0: return img
    card = photo_card(path); ch, cw = card.shape[:2]
    ang = ang0 + 4 * (1 - back(p)); s = S(0.3 + 0.7 * back(p))
    M = cv2.getRotationMatrix2D((cw / 2, ch / 2), ang, s); M[0, 2] += W / 2 - cw / 2; M[1, 2] += cy - ch / 2
    mask = cv2.warpAffine(np.full((ch, cw), 255, np.uint8), M, (W, H))[:, :, None].astype(np.uint16)
    warped = cv2.warpAffine(card, M, (W, H))
    return ((img.astype(np.uint16) * (255 - mask) + warped.astype(np.uint16) * mask) // 255).astype(np.uint8)

# ---------- transitions ----------
def transition(prev, cur, p, kind):
    if prev is None or p >= 1: return cur
    e = ease(p)
    if kind == 'iris':
        m = np.zeros((H, W), np.uint8); cv2.circle(m, (W // 2, H // 2), int(1150 * e), 255, -1, cv2.LINE_AA)
    elif kind == 'push':
        dx = int(W * e); out = np.empty_like(cur); out[:, :W - dx] = prev[:, dx:]; out[:, W - dx:] = cur[:, :dx]
        return cv2.blur(out, (int(1 + 40 * math.sin(math.pi * p)) | 1, 1))
    elif kind == 'pushup':
        dy = int(H * e); out = np.empty_like(cur); out[:H - dy] = prev[dy:]; out[H - dy:] = cur[:dy]
        return cv2.blur(out, (1, int(1 + 40 * math.sin(math.pi * p)) | 1))
    elif kind == 'zoom':
        z = 1 + 2.5 * e; pz = cv2.warpAffine(prev, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H))
        out = cv2.addWeighted(pz, 1 - e, cur, e, 0); return cv2.add(out, np.full_like(out, int(160 * math.sin(math.pi * p))))
    elif kind == 'flash':
        out = prev if p < .5 else cur; return cv2.add(out, np.full_like(out, int(255 * math.sin(math.pi * p))))
    elif kind == 'glitch':
        out = cur.copy() if p > .5 else prev.copy(); k = int(60 * math.sin(math.pi * p))
        out[:, :, 0] = np.roll(out[:, :, 0], k, 1); out[:, :, 2] = np.roll(out[:, :, 2], -k, 1)
        for _ in range(6):
            y = int(rng.integers(0, H - 80)); hh = int(rng.integers(10, 80)); out[y:y + hh] = np.roll(out[y:y + hh], int(rng.integers(-120, 120)), 1)
        return out
    else:  # wipe (diagonal)
        m = np.zeros((H, W), np.uint8); x = int(-H + (W + 2 * H) * e)
        cv2.fillPoly(m, [np.array([[0, 0], [x, 0], [x - H, H], [0, H]])], 255)
    m = cv2.GaussianBlur(m, (31, 31), 0)[:, :, None].astype(np.uint16)
    return ((cur.astype(np.uint16) * m + prev.astype(np.uint16) * (255 - m)) // 255).astype(np.uint8)

# ---------- captions ----------
def chunks(t, n=3):
    ws = t.split(' '); out = []; cur = []
    for w in ws:
        cur.append(w)
        if len(cur) >= n or w[-1] in ',।…?!.': out.append(' '.join(cur)); cur = []
    if cur: out.append(' '.join(cur))
    return out
def clean(x):
    for ch in ',…।.!?"\'': x = x.replace(ch, '')
    x = x.replace('-', ' ')
    x = ''.join(chr(0x966 + int(ch)) if ch.isdigit() and ch.isascii() else ch for ch in x)
    return x.strip()


# ---------- word-synced captions (faster-whisper) ----------
def word_starts(work, i):
    """Start time of each spoken word in vo_i.wav; cached in words_i.json. None if unavailable."""
    p = f'{work}/words_{i}.json'
    if os.path.exists(p): return json.load(open(p))
    try:
        from faster_whisper import WhisperModel
        import scipy.signal as ss
        global _WM
        if '_WM' not in globals(): _WM = WhisperModel('small', device='cpu', compute_type='int8')
        a, sr = sf.read(f'{work}/vo_{i}.wav'); a = a.mean(1) if a.ndim > 1 else a
        a = ss.resample_poly(a, 16000, sr).astype(np.float32)
        segs, _ = _WM.transcribe(a, language='hi', word_timestamps=True)
        st = [round(w.start, 3) for s in segs for w in s.words]
    except Exception as e:
        print('word timing skipped:', e); return None
    json.dump(st, open(p, 'w')); return st

def synced_bounds(work, i, cks, d):
    st = word_starts(work, i)
    if not st: return None
    nw = sum(len(c.split(' ')) for c in cks); out = []; k = 0
    for c in cks:
        j = min(len(st) - 1, int(round(k * len(st) / nw)))  # map script word index -> spoken word index
        out.append(0.0 if not out else max(out[-1] + .05, st[j])); k += len(c.split(' '))
    return out

# ---------- audio ----------
def make_audio(work, n_lines, cut_times, theme):
    vo = np.concatenate([np.concatenate([sf.read(f'{work}/vo_{i}.wav')[0], np.zeros(int(GAP * SR))]) for i in range(n_lines)])
    N = len(vo); t = np.arange(N) / SR; T = N / SR; r = np.random.default_rng(1)
    def add(buf, at, sig, g=1.0):
        i0 = int(at * SR)
        if 0 <= i0 < N: buf[i0:i0 + len(sig)] += g * sig[:N - i0]
    beat = np.zeros(N); spb = 60 / theme.get('bpm', 100)
    tt = np.arange(int(.5 * SR)) / SR
    kick = np.sin(2 * np.pi * (55 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9)
    snap = r.normal(0, 1, len(tt)) * np.exp(-tt * 40) * .35
    tone = theme.get('perc_hz', 380)
    perc = np.sin(2 * np.pi * tone * tt * (1 + .15 * np.exp(-tt * 20))) * np.exp(-tt * 14) * .5
    b = theme.get('beat_start', 0.6); k = 0
    while b < T:
        if k % 4 in (0, 2): add(beat, b, kick)
        if k % 4 == 3: add(beat, b, snap)
        add(beat, b + spb / 2, perc, .6 if k % 2 else .9); b += spb; k += 1
    f0 = theme.get('drone_hz', 69.3)
    drone = sum(a * np.sin(2 * np.pi * f0 * h * t) for h, a in [(1, 1), (2, .5), (3, .3)])
    sfx = np.zeros(N)
    nz = r.normal(0, 1, int(.4 * SR)); ln = np.arange(len(nz)) / SR
    whoosh = cv2.GaussianBlur(nz.reshape(1, -1), (1, 31), 0).ravel() * np.sin(np.pi * ln / ln[-1]) ** 2
    for s in cut_times[1:]: add(sfx, s - .15, whoosh, .6)
    tb = np.arange(int(1.5 * SR)) / SR
    boom = np.sin(2 * np.pi * (40 + 60 * np.exp(-tb * 8)) * tb) * np.exp(-tb * 2.5) + r.normal(0, 1, len(tb)) * np.exp(-tb * 25) * .3
    add(sfx, theme.get('boom_at', 0.4), boom, 1.0)
    pp = np.sin(2 * np.pi * 900 * tt[:2400]) * np.exp(-tt[:2400] * 60)
    for at in theme.get('pops', []): add(sfx, at, pp, .5)
    tick = r.normal(0, 1, 600) * np.exp(-np.arange(600) / 60)
    for at in theme.get('ticks', []): add(sfx, at, tick, .5)
    n = lambda x: x / max(1e-6, np.abs(x).max())
    duck = 1 - .6 * np.clip(cv2.GaussianBlur(np.abs(vo).reshape(1, -1), (1, 4001), 0).ravel() * 25, 0, 1)
    mix = n(vo) * .85 + (n(beat) * .18 + n(drone) * .05) * duck + n(sfx) * .22
    mix *= np.minimum(1, (T - t) / .6)
    mix = mix / max(1e-6, np.abs(mix).max()) * 0.95
    sf.write(f'{work}/mix.wav', mix, SR)

# ---------- build ----------
def build(work, scenes, out_name, theme, stills=False):
    lines = json.load(open(f'{work}/lines.json'))
    durs = [len(sf.read(f'{work}/vo_{i}.wav')[0]) / SR + GAP for i in range(len(lines))]
    starts = np.cumsum([0] + durs[:-1]); TOTAL = sum(durs)
    os.makedirs(f'{work}/scenes', exist_ok=True)
    trans = theme.get('transitions', ['iris', 'push', 'zoom', 'wipe'])
    cap_y = theme.get('cap_y', 1560); cap_col = theme.get('cap_col', (1, 1, 1)); cap_box = theme.get('cap_box')
    cap_sz = theme.get('cap_sz', 90); hl = theme.get('hl', (1, .85, .25))
    handle = en('@the.temple.trail', 34, (1, 1, 1), 1825, st=2)
    prev_last = None; sheet = []
    for i, l in enumerate(lines):
        d = durs[i]; n = int(round(d * FPS)); fn = scenes[i]
        cks = chunks(l['t'], theme.get('words', 3)); tot = sum(len(x) for x in cks); bounds = []; acc = 0
        for x in cks: bounds.append(acc / tot * (d - GAP)); acc += len(x)
        if theme.get('sync_words', True) and not stills: bounds = synced_bounds(work, i, cks, d) or bounds
        caps = [hi(clean(x), cap_sz, hl if (j == len(cks) - 1 and theme.get('hl_last')) else cap_col, cap_y, st=8, box=cap_box) for j, x in enumerate(cks)]
        frames = range(n) if not stills else [int(n * q) for q in (0.2, 0.55, 0.9)]
        if not stills:
            tmp = f'{work}/scenes/{i}.tmp.mp4'
            pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                   '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for fr in frames:
            t = fr / FPS; img = fn(t, d)
            if i > 0: img = transition(prev_last, img, fr / 9, trans[(i - 1) % len(trans)])
            ci = max(j for j, b in enumerate(bounds) if b <= t + 1e-6); pp = cl((t - bounds[ci]) / .12)
            img = over(img, pop(caps[ci], 0.7 + 0.3 * pp, cap_y + 60), 0.5 + 0.5 * pp)
            img = over(img, handle)
            x = int(W * (starts[i] + t) / TOTAL); img[0:12, :x] = theme.get('bar', (255, 200, 60))
            if stills: sheet.append(cv2.resize(img, (270, 480)))
            else: pr.stdin.write(img.tobytes())
        if not stills:
            pr.stdin.close()
            if pr.wait() != 0: sys.exit('ffmpeg failed')
            os.replace(tmp, f'{work}/scenes/{i}.mp4')
        prev_last = fn(d - 1 / FPS, d)
    if stills:
        cols = 6
        while len(sheet) % cols: sheet.append(np.zeros_like(sheet[0]))
        cv2.imwrite(f'{work}/sheet.jpg', cv2.cvtColor(np.vstack([np.hstack(sheet[j:j + cols]) for j in range(0, len(sheet), cols)]), cv2.COLOR_RGB2BGR))
        return
    make_audio(work, len(lines), list(starts), theme)
    with open(f'{work}/list.txt', 'w') as f:
        for i in range(len(lines)): f.write(f"file 'scenes/{i}.mp4'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{work}/list.txt', '-c', 'copy', f'{work}/v.mp4'], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{work}/v.mp4', '-i', f'{work}/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264',
                    '-preset', 'veryfast', '-crf', '24', '-maxrate', '5M', '-bufsize', '10M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                    '-shortest', '-movflags', '+faststart', f'{work}/{out_name}'], check=True)
    print('done', out_name, round(TOTAL, 1))
