"""R4 Ranakpur — QUIZ / CHALLENGE. Game-show UI, timer ring, answer buttons, 1444 counter reveal."""
import sys, math; sys.path.insert(0, '/home/claude/today')
from engine import *
WORK = '/home/claude/today/r4'; PH = '/home/claude/dl/ranakpur/'
P1, P2 = hx('2d0b59'), hx('7b2cbf'); MARBLE = hx('f5f0e6'); MARBLE_D = hx('cfc6b4'); PINK = hx('ff4d8d'); TEAL = hx('00d1b2'); YEL = hx('ffd23f'); WHITE = (1, 1, 1); INK = hx('241a33')

def bg(c, t):
    vgrad(c, P1, P2)
    for k in range(14):  # spotlight beams
        a = -1.2 + k * .17 + .1 * math.sin(t + k)
        c.save(); c.translate(W / 2, -100); c.rotate(a); c.set_source_rgba(1, 1, 1, .04); c.move_to(-30, 0); c.line_to(30, 0); c.line_to(160, 2400); c.line_to(-160, 2400); c.close_path(); c.fill(); c.restore()

def ring(c, x, y, r, p, col):
    c.set_line_width(22); c.set_source_rgba(1, 1, 1, .15); c.arc(x, y, r, 0, 2 * math.pi); c.stroke()
    c.set_source_rgb(*col); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * cl(p)); c.stroke()

def btn(c, x, y, w, h, col, hl=0):
    if hl: glow(c, x + w / 2, y + h / 2, w * .7, col, .5 * hl)
    c.set_source_rgb(*col); rrect(c, x, y, w, h, 40); c.fill()
    c.set_source_rgba(1, 1, 1, .25); rrect(c, x + 10, y + 8, w - 20, h * .4, 30); c.fill()

def mpillar(c, x, y, s, var=0):
    c.save(); c.translate(x, y); c.scale(S(s), S(s)); c.set_source_rgb(*MARBLE)
    c.rectangle(-18, -140, 36, 140); c.rectangle(-28, -152, 56, 14); c.rectangle(-28, -12, 56, 12); c.fill()
    c.set_source_rgb(*MARBLE_D)
    for k in range(3 + var % 3): c.rectangle(-18, -120 + k * (100 / (3 + var % 3)), 36, 6); c.fill()
    if var % 2: c.arc(0, -70, 10, 0, 2 * math.pi); c.fill()
    c.restore()

def s0(t, d):
    s, c = surf(); bg(c, t)
    p = t / d; ring(c, W / 2, 900, 230, 1 - p, YEL if p < .66 else PINK)
    img = to_rgb(s)
    secs = max(1, 3 - int(p * 3))
    img = over(img, pop(en(str(secs), 300, WHITE, 720, st=14), cl((p * 3) % 1 * 4), 900, kind='elastic'))
    img = over(img, pop(en('QUIZ TIME', 120, YEL, 230, st=10), seg(t, 0, .35), 300, kind='elastic'))
    img = over(img, hi('कितने खंभे', 100, WHITE, 1230, st=9), seg(t, .4, .7))
    return img

OPTS = ['100', '500', '1000', '???']
def s1(t, d):
    s, c = surf(); bg(c, t)
    sel = int(t / d * 6) % 4
    for k in range(4):
        p = back(seg(t, k * .15, k * .15 + .3)); x = 110 + (k % 2) * 450; y = 620 + (k // 2) * 300
        c.save(); c.translate(x + 200, y + 110); c.scale(S(p), S(p)); c.translate(-(x + 200), -(y + 110))
        btn(c, x, y, 400, 220, PINK if k == sel else hx('5a189a'), hl=1 if k == sel else 0); c.restore()
    img = to_rgb(s)
    for k in range(4):
        x = 110 + (k % 2) * 450 + 200; y = 620 + (k // 2) * 300 + 50
        img = over(img, en(OPTS[k], 110, WHITE, y, st=6, x=x), seg(t, k * .15 + .1, k * .15 + .3))
    img = over(img, en('A · B · C · D ?', 80, YEL, 300, st=6))
    return img

_bgp = None
def pillar_bg():
    global _bgp
    if _bgp is None:
        im = cv2.cvtColor(cv2.imread(PH + '01.jpg'), cv2.COLOR_BGR2RGB); h, w = im.shape[:2]; sc = max(H / h, W / w) * 1.1
        im = cv2.resize(im, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_AREA); y0 = (im.shape[0] - H) // 2; x0 = (im.shape[1] - W) // 2
        _bgp = im[y0:y0 + H, x0:x0 + W]
    return _bgp

def s2(t, d):
    p = seg(t, .9, 2.4); n = int(1444 * ease(p))
    if t < .9:
        s, c = surf(); bg(c, t); img = to_rgb(s)
        img = over(img, pop(hi('जवाब', 140, YEL, 700, st=10), seg(t, 0, .3), 800))
        return img
    z = 1.15 - .1 * ease(seg(t, .9, d)); bgi = cv2.warpAffine(pillar_bg(), cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
    img = cv2.addWeighted(bgi, .55 + .3 * ease(seg(t, .9, 1.6)), np.zeros_like(bgi), 0, 0)
    img = over(img, pop(en(f'{n:,}', 260, YEL, 300, st=14), seg(t, .9, 1.2), 450, kind='elastic'))
    img = over(img, en('MARBLE PILLARS', 80, WHITE, 590, st=8), seg(t, 1.4, 1.7))
    img = over(img, en('NO TWO ARE THE SAME', 66, YEL, 700, st=7), seg(t, d * .6, d * .7))
    img = over(img, en('REAL PHOTO · RANAKPUR', 36, WHITE, 1760, st=3))
    return img

def s3(t, d):
    s, c = surf(); bg(c, t)
    # dream cloud
    p = back(seg(t, 0, .5)); c.save(); c.translate(W / 2, 640); c.scale(S(p * 1.35), S(p * 1.35)); c.set_source_rgba(1, 1, 1, .9)
    for (x, y, r) in ((-160, 0, 120), (0, -60, 150), (160, 0, 120), (-60, 60, 110), (80, 60, 110)): c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.restore()
    # temple forms (many domes)
    q = ease(seg(t, d * .4, d))
    for k in range(5):
        x = 180 + k * 180; hgt = (160 + 80 * (k % 2 == 0) + 120 * (k == 2)) * q
        c.set_source_rgb(*MARBLE); c.rectangle(x - 70, 1350 - hgt, 140, hgt); c.fill()
        c.arc(x, 1350 - hgt, 70 * q + .1, math.pi, 2 * math.pi); c.fill()
    img = to_rgb(s)
    img = over(img, en('DREAM TO TEMPLE', 70, INK, 610, st=0), seg(t, .3, .5))
    img = over(img, en('RANAKPUR · RAJASTHAN · 15th C', 54, YEL, 230, st=5), seg(t, .2, .5))
    return img

def s4(t, d):
    s, c = surf(); bg(c, t)
    p = back(seg(t, 0, .5)); c.save(); c.translate(W / 2, 760); c.scale(S(p * 1.5), S(p * 1.5)); c.set_source_rgba(1, 1, 1, .92)
    for (x, y, r) in ((-160, 0, 120), (0, -60, 150), (160, 0, 120), (-60, 60, 110), (80, 60, 110)): c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    # celestial vehicle (vimana) floating in the dream
    fy = 10 * math.sin(t * 3); c.set_source_rgb(*YEL)
    c.rectangle(-120, 40 + fy, 240, 40); c.fill()
    for k in range(3): c.arc(-70 + k * 70, 40 + fy, 32, math.pi, 2 * math.pi); c.fill()
    c.move_to(-40, -10 + fy); c.line_to(0, -90 + fy); c.line_to(40, -10 + fy); c.close_path(); c.fill()
    c.restore()
    img = to_rgb(s)
    img = over(img, en('A DREAM OF A CELESTIAL VEHICLE', 54, WHITE, 300, st=6), seg(t, .4, .7))
    if t > d * .55: img = place_card(img, PH + '04.jpg', seg(t, d * .55, d * .55 + .4), cy=800, ang0=4)
    return img

def s5(t, d):
    s, c = surf(); bg(c, t)
    for k in range(6):
        x = 150 + (k * 173) % 800; y = 700 + 60 * math.sin(t * 4 + k) + (k % 3) * 180
        btn(c, x, y, 220, 120, [PINK, TEAL, YEL][k % 3])
    img = to_rgb(s)
    img = over(img, pop(en('YOUR ANSWER?', 120, YEL, 300, st=10), seg(t, 0, .3), 380, kind='elastic'))
    return img

THEME = dict(transitions=['zoom', 'flash', 'iris', 'push', 'zoom'], bpm=128, perc_hz=600, drone_hz=65.4, cap_col=(1, 1, 1), hl=YEL, hl_last=True, cap_box=((.1, .02, .2, .75), 22), cap_sz=88, boom_at=0.15, ticks=[0.1, 1.2, 2.3], words=3)
if __name__ == '__main__':
    build(WORK, [s0, s1, s2, s3, s4, s5], 'R4_ranakpur_quiz.mp4', THEME, stills=len(sys.argv) > 1)
