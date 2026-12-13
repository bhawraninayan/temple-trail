"""R3 Konark — COUNTDOWN LISTICLE (3 facts). Sunrise kinetic typography, slamming numbers, spinning wheels."""
import sys, math; sys.path.insert(0, '/home/claude/today')
from engine import *
WORK = '/home/claude/today/r3'; PH = '/home/claude/dl/konark/'
O1, O2 = hx('ff5f2e'), hx('ffc93c'); DEEP = hx('3d0c11'); STONE = hx('6d4c3d'); STONE_L = hx('a47e6a'); CREAM = hx('fff4e0'); WHITE = (1, 1, 1); NAVY = hx('1b1b3a')

def bg(c, t, alt=False):
    vgrad(c, O1 if not alt else hx('2b1055'), O2 if not alt else hx('ff7b54'))
    c.save(); c.translate(W / 2, 1100); c.rotate(t * .25)
    for k in range(16):
        c.set_source_rgba(1, 1, 1, .07 if k % 2 else .0); c.move_to(0, 0); c.arc(0, 0, 1600, k * math.pi / 8, (k + 1) * math.pi / 8); c.close_path(); c.fill()
    c.restore()

def wheel(c, x, y, r, ang=0, spokes=8, col=STONE, light=STONE_L):
    c.save(); c.translate(x, y); c.rotate(ang)
    c.set_source_rgb(*col); c.set_line_width(r * .14); c.arc(0, 0, r * .92, 0, 2 * math.pi); c.stroke()
    c.set_line_width(r * .06); c.set_source_rgb(*light); c.arc(0, 0, r * .78, 0, 2 * math.pi); c.stroke()
    c.set_source_rgb(*col); c.set_line_width(r * .08)
    for k in range(spokes):
        a = k * 2 * math.pi / spokes; c.move_to(0, 0); c.line_to(math.cos(a) * r * .85, math.sin(a) * r * .85); c.stroke()
    c.arc(0, 0, r * .18, 0, 2 * math.pi); c.fill(); c.restore()

def horse(c, x, y, s, ph):
    c.save(); c.translate(x, y + 8 * math.sin(ph)); c.scale(S(s), S(s)); c.set_source_rgb(*CREAM)
    c.save(); c.scale(1, .55); c.arc(0, -150 / .55 * .55 / .55 * .55, 90, 0, 2 * math.pi); c.restore(); c.fill()
    c.move_to(60, -170); c.line_to(130, -260); c.line_to(170, -240); c.line_to(110, -150); c.close_path(); c.fill()
    for k, lx in enumerate((-60, -30, 40, 70)):
        a = .35 * math.sin(ph + k * 1.6); c.save(); c.translate(lx, -120); c.rotate(a); c.rectangle(-9, 0, 18, 120); c.fill(); c.restore()
    c.restore()

def bignum(n, p):
    return pop(en(f'#{n}', 360, CREAM, 120, st=16), p, 330, kind='elastic')

def s0(t, d):
    s, c = surf(); bg(c, t)
    r = 360 * back(seg(t, 0, .6)); wheel(c, W / 2, 980, max(r, 1), t * 2.5)
    img = to_rgb(s)
    img = over(img, pop(en('3 FACTS', 190, WHITE, 230, st=14), seg(t, .2, .5), 330, kind='elastic'), seg(t, .2, .3))
    img = over(img, slide(en('KONARK SUN TEMPLE', 70, NAVY, 450, st=0, box=((1, 1, 1, .9), 20)), seg(t, .4, .8), dx=-W))
    return img

def s1(t, d):
    s, c = surf(); bg(c, t)
    shift = -200 + 300 * ease(t / d)
    c.save(); c.translate(shift, 0)
    c.set_source_rgb(*STONE); c.rectangle(400, 980, 560, 200); c.fill()
    for k in range(6):
        w = 520 - k * 70; c.set_source_rgb(*(STONE_L if k % 2 else STONE)); c.rectangle(680 - w / 2, 980 - (k + 1) * 62, w, 62); c.fill()
    c.set_source_rgb(*STONE_L); c.arc(680, 980 - 6 * 62, 70, math.pi, 2 * math.pi); c.fill()
    wheel(c, 520, 1200, 120, t * 4); wheel(c, 840, 1200, 120, t * 4)
    for k in range(7): horse(c, 20 + k * 52, 1290 - (k % 2) * 40, .75, t * 10 + k)
    c.restore()
    img = to_rgb(s)
    img = over(img, bignum(3, seg(t, 0, .35)))
    img = over(img, en('A TEMPLE BUILT AS A STONE CHARIOT', 52, NAVY, 560, st=0), seg(t, .6, .9))
    return img

def s2(t, d):
    s, c = surf(); bg(c, t, alt=True)
    n = int(24 * ease(seg(t, .5, d - .3)))
    for k in range(n):
        r_, col = divmod(k, 6); x = 165 + col * 150; y = 680 + r_ * 170
        p = back(seg(t, .5 + k * .06, .8 + k * .06)); wheel(c, x, y, max(66 * p, 1), t * 3 + k, col=CREAM, light=O2)
    img = to_rgb(s)
    img = over(img, bignum(2, seg(t, 0, .35)))
    img = over(img, en(f'{n} WHEELS', 110, WHITE, 1560 - 160, st=10), seg(t, .5, .6))
    return img

def s3(t, d):
    s, c = surf(); bg(c, t)
    ang = -math.pi * .9 + math.pi * .8 * ease(seg(t, d * .35, d))
    sx = W / 2 + math.cos(ang) * 440; sy = 1000 + math.sin(ang) * 440
    glow(c, sx, sy, 200, (1, .95, .5), .8); c.set_source_rgb(1, .95, .55); c.arc(sx, sy, 60, 0, 2 * math.pi); c.fill()
    wheel(c, W / 2, 1000, 300, 0, col=STONE, light=STONE_L)
    # shadow "hand"
    c.save(); c.translate(W / 2, 1000); c.rotate(ang + math.pi); c.set_source_rgba(0, 0, 0, .55); c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(0, 0); c.line_to(250, 0); c.stroke(); c.restore()
    img = to_rgb(s)
    img = over(img, bignum(1, seg(t, 0, .35)))
    hrs = 6 + int(12 * ease(seg(t, d * .35, d)))
    img = over(img, pop(en(f'{hrs:02d}:00', 120, WHITE, 560, st=10), seg(t, d * .35, d * .35 + .3), 620), seg(t, d * .35, d * .4))
    img = over(img, en('SUNDIAL', 70, NAVY, 700, st=0, box=((1, 1, 1, .9), 18)), seg(t, d * .5, d * .6))
    return img

def s4(t, d):
    s, c = surf(); bg(c, t, alt=True)
    img = to_rgb(s)
    img = place_card(img, PH + PHOTO, seg(t, 0, .4), cy=780, ang0=4)
    img = over(img, en('13th CENTURY · NARASIMHADEVA I', 50, WHITE, 300, st=5), seg(t, .2, .5))
    p = seg(t, d * .5, d * .5 + .4)
    if p > 0:
        s2_, c2 = surf(); c2.set_operator(cairo.OPERATOR_CLEAR); c2.paint()
    img = over(img, pop(en('SAVE IT', 130, O2, 1160, st=12), p, 1230, kind='elastic'), seg(t, d * .5, d * .55))
    return img

import json as _j
_m = _j.load(open(PH + 'meta.json')); PHOTO = next((f'{i:02d}.jpg' for i, m in enumerate(_m) if 'wheel' in m['title'].lower()), '00.jpg')
THEME = dict(transitions=['flash', 'pushup', 'flash', 'zoom'], bpm=120, perc_hz=520, drone_hz=82.4, cap_col=(1, 1, 1), cap_box=((.24, .05, .07, .8), 22), cap_sz=86, boom_at=0.2, words=3)
if __name__ == '__main__':
    build(WORK, [s0, s1, s2, s3, s4], 'R3_konark_countdown.mp4', THEME, stills=len(sys.argv) > 1)
