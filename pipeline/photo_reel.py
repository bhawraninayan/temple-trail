"""Dynamic temple reel: fast cuts, whip transitions, impact hook, animated carving, SFX + beat.
usage: python3 make_reel3.py <workdir> <title> <photo_dir> [stills]
"""
import sys, os, json, subprocess, math
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
HI = FD + 'noto-sans-devanagari-devanagari-700-normal.ttf'
EN = FD + 'noto-sans-devanagari-latin-700-normal.ttf'
ENS = FD + 'noto-serif-devanagari-latin-700-normal.ttf'
work, title, photos = sys.argv[1], sys.argv[2], sys.argv[3]
MODE = sys.argv[4] if len(sys.argv) > 4 else ''
lines = json.load(open(f'{work}/lines.json'))
os.makedirs(f'{work}/scenes', exist_ok=True)
GAP = 0.12; SR = 24000
rng = np.random.default_rng(7)

_f = {}
def font(p, s):
    if (p, s) not in _f: _f[(p, s)] = ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)
    return _f[(p, s)]
def clean(c):
    for ch in ',…।.!?"': c = c.replace(ch, '')
    return c.strip()

def text_rgba(items, box=None):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if box: d.rounded_rectangle(box[0], 28, fill=box[1])
    for t, fp, sz, fill, y, lang, st in items:
        f = font(fp, sz); kw = {'language': lang} if lang else {}
        bb = d.textbbox((0, 0), t, font=f, stroke_width=st, **kw)
        x = (W - (bb[2] - bb[0])) / 2 - bb[0]
        d.text((x, y), t, font=f, fill=fill, stroke_width=st, stroke_fill=(0, 0, 0, 255), **kw)
    a = np.array(im).astype(np.uint16); a[:, :, :3] = a[:, :, :3] * a[:, :, 3:4] // 255
    return a.astype(np.uint8)

def over(base, o, alpha=1.0):
    a = o[:, :, 3:4].astype(np.uint16); c = o[:, :, :3].astype(np.uint16)
    if alpha < 1: a = (a * alpha).astype(np.uint16); c = (c * alpha).astype(np.uint16)
    return ((base.astype(np.uint16) * (255 - a)) // 255 + c).astype(np.uint8)

def scaled(layer, s, cy):
    """scale an RGBA layer about (W/2, cy)"""
    if abs(s - 1) < 1e-3: return layer
    M = cv2.getRotationMatrix2D((W / 2, cy), 0, s)
    return cv2.warpAffine(layer, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))

yy = np.linspace(0, 1, H)[:, None]
SH = (1 - 0.7 * np.clip((yy - 0.5) / 0.5, 0, 1) - 0.5 * np.clip((0.16 - yy) / 0.16, 0, 1))
SHADE = cv2.merge([(np.repeat(SH, W, 1) * 255).astype(np.uint8)] * 3)

_ph = {}
def photo(i):
    if i not in _ph:
        im = cv2.cvtColor(cv2.imread(f'{photos}/{i:02d}.jpg'), cv2.COLOR_BGR2RGB)
        h, w = im.shape[:2]; s = max(H * 1.05 / h, W * 1.05 / w)
        im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
        lut = np.clip((np.arange(256) - 128) * 1.18 + 128 + 6, 0, 255).astype(np.uint8)
        _ph[i] = cv2.LUT(im, lut)
    return _ph[i]

def photo_frame(i, p, k, impact=False):
    im = photo(i); h, w = im.shape[:2]
    z = 1.04 + 0.22 * p if k % 2 == 0 else 1.26 - 0.22 * p
    if impact: z = 1.06 + 0.5 * max(0, 1 - p * 6) ** 2 + 0.12 * p
    pan = (w - W / z) / 2 - 4
    cx = w / 2 + pan * (p - 0.5) * (1 if k % 4 < 2 else -1) * (1 if w / h > 0.7 else 0)
    M = np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * h / 2]])
    if impact and p < 0.15:
        M[0, 2] += rng.normal(0, 14 * (1 - p / 0.15)); M[1, 2] += rng.normal(0, 14 * (1 - p / 0.15))
    f = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return cv2.multiply(f, SHADE, scale=1 / 255)

# ---- animation (from v1 illustration) ----
sys.path.insert(0, '/home/claude/reel'); sys.argv_backup = sys.argv; sys.argv = ['x']
import render as R
sys.argv = sys.argv_backup
def anim_frame(p):
    cut = int(300 + min(1, p * 1.15) * (1560 - 300))
    img = R.ROCK_DAY.copy(); img[:cut] = R.TEMPLE_DAY[:cut]
    if p * 1.15 < 1:
        img = R.over(img, R.chisel_layer(cut))
        for x in rng.integers(110, W - 110, 50):
            cv2.circle(img, (int(x), cut - int(rng.integers(0, 70))), 3, (235, 200, 150), -1, cv2.LINE_AA)
    z = 1.0 + 0.1 * p
    img = cv2.warpAffine(img, cv2.getRotationMatrix2D((W / 2, H * .55), 0, z), (W, H), borderMode=cv2.BORDER_REPLICATE)
    return cv2.multiply(img, SHADE, scale=1 / 255)

def chunks(t):
    ws = t.split(' '); out = []; cur = []
    for w in ws:
        cur.append(w)
        if len(cur) >= 3 or w[-1] in ',।…?!.': out.append(' '.join(cur)); cur = []
    if cur: out.append(' '.join(cur))
    return out

YEL = (255, 216, 64, 255); WHT = (255, 255, 255, 255)
TOP = text_rgba([(title.upper(), ENS, 44, (255, 214, 120, 255), 150, None, 3)])
HANDLE = text_rgba([('@the.temple.trail', EN, 34, (255, 255, 255, 210), 1790, None, 2)])
ANIM_TAG = text_rgba([('ILLUSTRATION', EN, 30, (255, 255, 255, 200), 225, None, 2)])
CAP_Y = 1160

durs = [len(sf.read(f'{work}/vo_{i}.wav')[0]) / SR + GAP for i in range(len(lines))]
starts = np.cumsum([0] + durs[:-1]); TOTAL = sum(durs)
cut_times = []

def progress(img, t):
    x = int(W * t / TOTAL); img[0:12, :x] = (255, 200, 60); img[0:12, x:] = (img[0:12, x:] * 0.4).astype(np.uint8)
    return img

def build_frame(i, l, fr, n, caps, bounds, hook):
    t = fr / FPS; shots = l['shots']; seg = n / len(shots)
    k = min(int(fr / seg), len(shots) - 1); p = (fr - k * seg) / seg
    s = shots[k]
    img = anim_frame(fr / n) if s == 'anim' else photo_frame(s, p, i + k, impact=l.get('impact') and k == 0)
    # whip transition: first 4 frames of a shot (not the very first shot of the video)
    lf = fr - k * seg
    if lf < 4 and not (i == 0 and k == 0):
        dx = int((4 - lf) / 4 * 260) * (1 if (i + k) % 2 else -1)
        img = np.roll(img, dx, axis=1)
        ks = int(9 + (4 - lf) * 14) | 1
        img = cv2.blur(img, (ks, 1))
    img = over(img, TOP); img = over(img, HANDLE)
    if s == 'anim': img = over(img, ANIM_TAG)
    if hook is not None:
        hp = min(1, t / 0.25); img = over(img, scaled(hook, 1.6 - 0.6 * hp, 640), hp)
    ci = max(j for j, b in enumerate(bounds) if b <= t + 1e-6)
    pp = min(1, (t - bounds[ci]) / 0.13)
    img = over(img, scaled(caps[ci], 1.25 - 0.25 * pp, CAP_Y + 60), 0.4 + 0.6 * pp)
    return progress(img, starts[i] + t)

def render(i, l, stills=False):
    n = int(round(durs[i] * FPS))
    cks = chunks(l['t']); tot = sum(len(c) for c in cks); bounds = []; acc = 0
    for c in cks: bounds.append(acc / tot * (durs[i] - GAP)); acc += len(c)
    col = YEL if not l.get('cta') else WHT
    caps = [text_rgba([(clean(c), HI, 104, col, CAP_Y, 'hi', 8)]) for c in cks]
    hook = None
    if l.get('hook'):
        a, b = l['hook'].split('|')
        hook = text_rgba([(a, HI, 92, WHT, 470, 'hi', 8), (b, HI, 150, YEL, 590, 'hi', 10)], box=((70, 450, W - 70, 820), (200, 20, 20, 200)))
    seg = n / len(l['shots'])
    for k in range(len(l['shots'])): cut_times.append(starts[i] + k * seg / FPS)
    if stills:
        return [build_frame(i, l, int(seg * k + seg * 0.5), n, caps, bounds, hook) for k in range(len(l['shots']))]
    tmp = f'{work}/scenes/{i}.tmp.mp4'
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '21', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for fr in range(n): pr.stdin.write(build_frame(i, l, fr, n, caps, bounds, hook).tobytes())
    pr.stdin.close()
    if pr.wait() == 0: os.replace(tmp, f'{work}/scenes/{i}.mp4')
    else: sys.exit('ffmpeg failed')

def audio():
    vo = np.concatenate([np.concatenate([sf.read(f'{work}/vo_{i}.wav')[0], np.zeros(int(GAP * SR))]) for i in range(len(lines))])
    N = len(vo); t = np.arange(N) / SR; T = N / SR
    beat = np.zeros(N); bpm = 96; spb = 60 / bpm
    def add(at, sig):
        i0 = int(at * SR)
        if i0 < N: beat[i0:i0 + len(sig)] += sig[:N - i0]
    tt = np.arange(int(0.5 * SR)) / SR
    kick = np.sin(2 * np.pi * (55 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9)
    snap = rng.normal(0, 1, len(tt)) * np.exp(-tt * 40) * 0.35
    tabla = np.sin(2 * np.pi * 380 * tt * (1 + 0.15 * np.exp(-tt * 20))) * np.exp(-tt * 14) * 0.5
    b = 0.0; k = 0
    while b < T:
        if k % 4 in (0, 2): add(b, kick)
        if k % 4 == 3: add(b, snap)
        add(b + spb / 2, tabla * (0.6 if k % 2 else 0.9))
        b += spb; k += 1
    drone = sum(a * np.sin(2 * np.pi * 69.3 * h * t) for h, a in [(1, 1), (2, .5), (3, .3), (4, .15)])
    sfx = np.zeros(N)
    nz = rng.normal(0, 1, int(0.35 * SR)); ln = np.arange(len(nz)) / SR
    whoosh = cv2.GaussianBlur(nz.reshape(1, -1), (1, 31), 0).ravel() * np.sin(np.pi * ln / ln[-1]) ** 2
    for c in cut_times[1:]:
        i0 = int(max(0, c - 0.12) * SR)
        if i0 < N: sfx[i0:i0 + len(whoosh)] += whoosh[:N - i0] * 0.5
    tb = np.arange(int(1.5 * SR)) / SR
    boom = np.sin(2 * np.pi * (40 + 60 * np.exp(-tb * 8)) * tb) * np.exp(-tb * 2.5) + rng.normal(0, 1, len(tb)) * np.exp(-tb * 25) * 0.3
    sfx[:len(boom)] += boom * 0.9
    norm = lambda x: x / max(1e-6, np.abs(x).max())
    duck = 1 - 0.55 * np.clip(cv2.GaussianBlur(np.abs(vo).reshape(1, -1), (1, 4001), 0).ravel() * 25, 0, 1)
    mix = norm(vo) * 0.92 + (norm(beat) * 0.26 + norm(drone) * 0.07) * duck + norm(sfx) * 0.32
    mix *= np.minimum(1, (T - t) / 0.6)
    sf.write(f'{work}/mix.wav', np.clip(mix, -1, 1), SR)

if __name__ == '__main__':
    if MODE == 'stills':
        fr = []
        for i, l in enumerate(lines): fr += render(i, l, stills=True)
        fr = [cv2.resize(f, (270, 480)) for f in fr]
        while len(fr) % 6: fr.append(np.zeros_like(fr[0]))
        cv2.imwrite(f'{work}/sheet.jpg', cv2.cvtColor(np.vstack([np.hstack(fr[j:j + 6]) for j in range(0, len(fr), 6)]), cv2.COLOR_RGB2BGR))
        sys.exit()
    for i, l in enumerate(lines): render(i, l); print('scene', i, flush=True)
    audio()
    with open(f'{work}/list.txt', 'w') as f:
        for i in range(len(lines)): f.write(f"file 'scenes/{i}.mp4'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{work}/list.txt', '-c', 'copy', f'{work}/v.mp4'], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{work}/v.mp4', '-i', f'{work}/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', f'{work}/final.mp4'], check=True)
    print('done', round(TOTAL, 1))
