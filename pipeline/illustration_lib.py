import math, os, subprocess, sys
import numpy as np, cv2, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
F = '/home/claude/fonts/'
HI_B = F + 'noto-sans-devanagari-devanagari-700-normal.ttf'
HI_SB = F + 'noto-serif-devanagari-devanagari-700-normal.ttf'
EN_B = F + 'noto-sans-devanagari-latin-700-normal.ttf'
EN_R = F + 'noto-sans-devanagari-latin-400-normal.ttf'
EN_SB = F + 'noto-serif-devanagari-latin-700-normal.ttf'
OUT = '/home/claude/reel/scenes'
os.makedirs(OUT, exist_ok=True)

SAFFRON = (255, 153, 51); GOLD = (244, 196, 98); CREAM = (255, 243, 224)
INK = (26, 16, 12)

def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)

# ---------- backgrounds ----------
def gradient(top, bot):
    y = np.linspace(0, 1, H)[:, None, None]
    g = (np.array(top)[None, None] * (1 - y) + np.array(bot)[None, None] * y)
    return np.repeat(g, W, axis=1).astype(np.uint8)  # RGB

def surf_to_rgba(s):
    a = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4).copy()
    return a[:, :, [2, 1, 0, 3]]  # BGRA premult -> RGBA premult

def over(base, rgba_premul, alpha=1.0):
    """base RGB uint8, overlay premultiplied RGBA uint8"""
    a = rgba_premul[:, :, 3:4].astype(np.uint16)
    if alpha < 1:
        a = (a * alpha).astype(np.uint16)
        col = (rgba_premul[:, :, :3].astype(np.uint16) * alpha).astype(np.uint16)
    else:
        col = rgba_premul[:, :, :3].astype(np.uint16)
    return ((base.astype(np.uint16) * (255 - a)) // 255 + col).clip(0, 255).astype(np.uint8)

# ---------- temple illustration (cairo) ----------
def temple_layer(rock=False, carved=True):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    base_y = 1500
    # cliff / rock mass
    def cliff():
        c.move_to(0, 760); c.line_to(140, 720); c.line_to(300, 745); c.line_to(540, 700)
        c.line_to(780, 740); c.line_to(940, 715); c.line_to(W, 750); c.line_to(W, H); c.line_to(0, H); c.close_path()
    cliff(); c.set_source_rgb(0.33, 0.26, 0.22); c.fill()
    # strata
    c.set_line_width(3); c.set_source_rgba(0.2, 0.15, 0.12, 0.6)
    for y in range(800, H, 70):
        c.move_to(0, y);
        for x in range(0, W + 60, 60): c.line_to(x, y + 10 * math.sin(x / 90 + y))
        c.stroke()
    if not carved:
        c.move_to(110, H); c.line_to(110, 520); c.curve_to(200, 330, 420, 300, 540, 300); c.curve_to(680, 300, 880, 330, W - 110, 520); c.line_to(W - 110, H); c.close_path()
        c.set_source_rgb(0.38, 0.30, 0.25); c.fill_preserve(); c.set_source_rgba(0.2, 0.15, 0.12, 0.8); c.set_line_width(5); c.stroke()
        c.set_line_width(3)
        for y in range(380, H, 80):
            c.move_to(110, y)
            for x in range(110, W - 100, 60): c.line_to(x, y + 12 * math.sin(x / 70 + y))
            c.stroke()
        return surf_to_rgba(s)
    # pit
    c.rectangle(110, 760, W - 220, base_y - 760 + 60); c.set_source_rgb(0.13, 0.09, 0.08); c.fill()
    g = cairo.LinearGradient(0, 760, 0, base_y + 60); g.add_color_stop_rgba(0, 1, .75, .45, .25); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.rectangle(110, 760, W - 220, base_y - 760 + 60); c.set_source(g); c.fill()
    stone = (0.62, 0.49, 0.40); dark = (0.42, 0.31, 0.25)
    # plinth with elephants frieze
    c.rectangle(170, base_y - 170, W - 340, 170); c.set_source_rgb(*dark); c.fill()
    for i in range(9):
        x = 200 + i * 78
        c.set_source_rgb(*stone)
        c.arc(x + 28, base_y - 95, 26, math.pi, 2 * math.pi); c.line_to(x + 54, base_y - 50); c.line_to(x + 2, base_y - 50); c.close_path(); c.fill()
        c.rectangle(x + 2, base_y - 52, 8, 30); c.rectangle(x + 44, base_y - 52, 8, 30); c.fill()
    # mandapa with pillars
    c.rectangle(230, base_y - 420, W - 460, 250); c.set_source_rgb(*stone); c.fill()
    c.set_source_rgb(*dark)
    for i in range(7):
        x = 262 + i * 88
        c.rectangle(x, base_y - 390, 30, 200); c.fill()
    c.rectangle(210, base_y - 440, W - 420, 26); c.fill()
    # vimana tiers
    cx = W / 2; top = base_y - 440
    widths = [520, 440, 360, 280, 200]
    for k, w in enumerate(widths):
        h = 95; y = top - (k + 1) * h
        c.move_to(cx - w / 2, y + h); c.line_to(cx - w / 2 + 25, y); c.line_to(cx + w / 2 - 25, y); c.line_to(cx + w / 2, y + h); c.close_path()
        c.set_source_rgb(*(stone if k % 2 == 0 else (0.56, 0.44, 0.36))); c.fill()
        c.set_source_rgb(*dark)
        n = max(3, w // 70)
        for j in range(n):
            xx = cx - w / 2 + 40 + j * (w - 80) / (n - 1)
            c.arc(xx, y + 50, 16, math.pi, 2 * math.pi); c.line_to(xx + 16, y + 80); c.line_to(xx - 16, y + 80); c.close_path(); c.fill()
    y = top - len(widths) * 95
    # dome + kalash
    c.arc(cx, y, 95, math.pi, 2 * math.pi); c.close_path(); c.set_source_rgb(*stone); c.fill()
    c.rectangle(cx - 14, y - 150, 28, 60); c.arc(cx, y - 105, 26, 0, 2 * math.pi); c.set_source_rgb(*GOLD_f); c.fill()
    # side flagpole pillars (dhwaja stambha)
    for x in (165, W - 195):
        c.rectangle(x, base_y - 760, 30, 760); c.set_source_rgb(*stone); c.fill()
        c.rectangle(x - 12, base_y - 790, 54, 34); c.fill()
    return surf_to_rgba(s)

GOLD_f = tuple(v / 255 for v in GOLD)
SKY = gradient((44, 22, 58), (233, 120, 60))
SKY_NIGHT = gradient((16, 12, 30), (70, 36, 50))
T_CARVED = temple_layer(carved=True)
T_ROCK = temple_layer(carved=False)

def sun_layer():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.RadialGradient(W * 0.72, 520, 10, W * 0.72, 520, 420)
    g.add_color_stop_rgba(0, 1, .85, .5, .95); g.add_color_stop_rgba(.25, 1, .7, .35, .5); g.add_color_stop_rgba(1, 1, .5, .2, 0)
    c.set_source(g); c.paint()
    return surf_to_rgba(s)
SUN = sun_layer()
BG_DAY = over(SKY, SUN)

# ---------- text ----------
_fc = {}
def font(p, sz):
    k = (p, sz)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, sz, layout_engine=ImageFont.Layout.RAQM)
    return _fc[k]

def text_layer(lines, plate=None):
    """lines: list of (text, fontpath, size, color, y, lang). returns premult RGBA"""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if plate:
        x0, y0, x1, y1 = plate
        d.rounded_rectangle(plate, 36, fill=(20, 10, 8, 170))
    for t, fp, sz, col, y, lang in lines:
        f = font(fp, sz)
        kw = {'language': lang} if lang else {}
        bb = d.textbbox((0, 0), t, font=f, **kw)
        x = (W - (bb[2] - bb[0])) / 2 - bb[0]
        d.text((x + 3, y + 4), t, font=f, fill=(0, 0, 0, 160), **kw)
        d.text((x, y), t, font=f, fill=col + (255,), **kw)
    a = np.array(im).astype(np.uint16)
    a[:, :, :3] = a[:, :, :3] * a[:, :, 3:4] // 255
    return a.astype(np.uint8)

def H_(t, y, sz=86, col=CREAM, serif=False): return (t, HI_SB if serif else HI_B, sz, col, y, 'hi')
def E_(t, y, sz=56, col=GOLD, bold=True, serif=False): return (t, EN_SB if serif else (EN_B if bold else EN_R), sz, col, y, None)

def fade_alpha(fr, n, fin=8, fout=8, delay=0):
    i = fr - delay
    if i < 0: return 0.0
    return min(ease(i / fin), ease((n - fr) / fout))

# ---------- scene writer ----------
def write_scene(name, n, draw):
    tmp = f'{OUT}/{name}.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for fr in range(n):
        p.stdin.write(np.ascontiguousarray(draw(fr, n)).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f'{OUT}/{name}.mp4')
    else: sys.exit('ffmpeg failed ' + name)

def zoom(img, s, cy=0.5):
    M = cv2.getRotationMatrix2D((W / 2, H * cy), 0, s)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def vignette():
    y, x = np.ogrid[:H, :W]
    d = np.sqrt(((x - W / 2) / (W * .75)) ** 2 + ((y - H / 2) / (H * .7)) ** 2)
    return np.clip(1.05 - d * .55, 0.45, 1)[:, :, None]
VIG = vignette()
def finish(img): return (img * VIG).astype(np.uint8)

TEMPLE_DAY = over(BG_DAY, T_CARVED)
ROCK_DAY = over(BG_DAY, T_ROCK)

# Scene 1: hook (4s)
L1 = text_layer([H_('एक ही चट्टान से', 230, 104), H_('बना पूरा मंदिर', 360, 104, GOLD), E_('A whole temple carved from ONE rock', 520, 50, CREAM, bold=False)], plate=(60, 200, W - 60, 610))
def s1(fr, n):
    img = zoom(TEMPLE_DAY, 1.18 - 0.12 * ease(fr / n), 0.65)
    a = fade_alpha(fr, n + 20, 10, 1)
    return finish(over(img, L1, a))

# Scene 2: where (5s)
L2 = text_layer([E_('KAILASA TEMPLE', 210, 92, GOLD, serif=True), H_('कैलास मंदिर', 330, 80),
                 E_('Cave 16 · Ellora, Maharashtra', 470, 50, CREAM, bold=False),
                 E_('near Chhatrapati Sambhajinagar', 540, 44, CREAM, bold=False)], plate=(90, 170, W - 90, 630))
def pin_layer():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    x, y = W / 2, 820
    c.move_to(x, y + 70); c.curve_to(x - 60, y, x - 50, y - 60, x, y - 60); c.curve_to(x + 50, y - 60, x + 60, y, x, y + 70)
    c.set_source_rgb(1, .6, .2); c.fill(); c.arc(x, y - 10, 20, 0, 7); c.set_source_rgb(.15, .08, .05); c.fill()
    return surf_to_rgba(s)
PIN = pin_layer()
def s2(fr, n):
    img = zoom(TEMPLE_DAY, 1.06 + 0.04 * ease(fr / n), 0.6)
    img = over(img, L2, fade_alpha(fr, n, 10, 8))
    bob = int(10 * math.sin(fr / 6))
    pin = np.roll(PIN, bob, axis=0)
    return finish(over(img, pin, fade_alpha(fr, n, 10, 8, delay=8)))

# Scene 3: who/when (5s)
L3 = text_layer([E_('8th century CE', 200, 64, GOLD), H_('राष्ट्रकूट राजा कृष्ण प्रथम', 300, 74),
                 E_('Rashtrakuta King Krishna I', 430, 52, CREAM), E_('(c. 756–773 CE)', 500, 42, CREAM, bold=False),
                 H_('शिव के धाम कैलाश पर्वत की प्रतिकृति', 600, 52, GOLD)], plate=(70, 160, W - 70, 700))
def s3(fr, n):
    img = zoom(TEMPLE_DAY, 1.10 - 0.04 * ease(fr / n), 0.55)
    return finish(over(img, L3, fade_alpha(fr, n, 10, 8)))

# Scene 4: carving top-down (7s)
L4a = text_layer([H_('ऊपर से नीचे की ओर तराशा गया', 190, 70, CREAM), E_('Carved from the TOP, DOWN', 300, 62, GOLD)], plate=(70, 150, W - 70, 400))
L4b = text_layer([E_('~2 lakh tonnes of rock removed', 1600, 50, CREAM), H_('सिर्फ़ छेनी और हथौड़ी से', 1680, 62, GOLD)], plate=(60, 1570, W - 60, 1800))
def chisel_layer(y):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.set_source_rgba(1, .8, .4, .9); c.set_line_width(6); c.move_to(110, y); c.line_to(W - 110, y); c.stroke()
    g = cairo.LinearGradient(0, y - 40, 0, y + 10); g.add_color_stop_rgba(0, 1, .7, .3, 0); g.add_color_stop_rgba(1, 1, .7, .3, .45)
    c.rectangle(110, y - 40, W - 220, 50); c.set_source(g); c.fill()
    return surf_to_rgba(s)
def s4(fr, n):
    p = ease((fr - 12) / (n - 50))
    cut = int(300 + p * (1560 - 300))
    img = ROCK_DAY.copy(); img[:cut] = TEMPLE_DAY[:cut]
    if 0 < p < 1:
        img = over(img, chisel_layer(cut))
        dust = np.random.default_rng(fr).integers(0, W - 220, 40)
        for x in dust: cv2.circle(img, (int(x) + 110, cut - int(np.random.default_rng(x + fr).integers(0, 60))), 3, (235, 200, 150), -1, cv2.LINE_AA)
    img = over(img, L4a, fade_alpha(fr, n, 10, 8))
    return finish(over(img, L4b, fade_alpha(fr, n, 10, 8, delay=60)))

# Scene 5: legend (6s)
BG_LEG = over(SKY_NIGHT, temple_layer(carved=True), 0.35)
L5 = text_layer([E_('THE LEGEND', 330, 60, SAFFRON), H_('एक रानी ने व्रत लिया', 450, 72),
                 H_('जब तक शिखर न देखूँ', 570, 70, GOLD), H_('अन्न नहीं खाऊँगी', 670, 70, GOLD),
                 E_('So the sculptors began at the TOP,', 820, 48, CREAM, bold=False),
                 E_('carving the shikhara first.', 885, 48, CREAM, bold=False),
                 E_('(local legend)', 990, 38, (200, 180, 160), bold=False)])
def s5(fr, n):
    img = zoom(BG_LEG, 1.0 + 0.05 * ease(fr / n), 0.5)
    return finish(over(img, L5, fade_alpha(fr, n, 12, 8)))

# Scene 6: why unique + CTA (6s)
L6 = text_layer([E_('WHY IS IT UNIQUE?', 170, 70, GOLD, serif=True),
                 E_('• No bricks, no joints. One rock.', 320, 48, CREAM),
                 E_('• Life-size stone elephants', 400, 48, CREAM),
                 E_('• Part of a UNESCO World Heritage Site', 480, 48, CREAM)], plate=(60, 130, W - 60, 570))
L6b = text_layer([H_('रोज़ एक मंदिर की कहानी', 1590, 68, CREAM), E_('FOLLOW  •  SAVE  •  SHARE', 1700, 54, SAFFRON)], plate=(80, 1560, W - 80, 1800))
def s6(fr, n):
    img = zoom(TEMPLE_DAY, 1.0 + 0.06 * ease(fr / n), 0.6)
    img = over(img, L6, fade_alpha(fr, n, 10, 1))
    return finish(over(img, L6b, fade_alpha(fr, n, 10, 1, delay=45)))

SCENES = [('s1', 4.0, s1), ('s2', 5.0, s2), ('s3', 5.0, s3), ('s4', 7.0, s4), ('s5', 6.5, s5), ('s6', 6.0, s6)]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for name, d, fn in SCENES:
            n = int(d * FPS); fr = int(n * 0.6)
            cv2.imwrite(f'/home/claude/reel/still_{name}.jpg', cv2.cvtColor(fn(fr, n), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
    else:
        for name, d, fn in SCENES:
            write_scene(name, int(d * FPS), fn); print('done', name)
