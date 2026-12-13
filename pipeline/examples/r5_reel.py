"""R5 Ramappa — SCIENCE EXPERIMENT. Lab look: water tank, sinking vs floating brick, cutaway, sand foundation."""
import sys, math; sys.path.insert(0, '/home/claude/today')
from engine import *
WORK = '/home/claude/today/r5'; PH = '/home/claude/dl/ramappa/'
B1, B2 = hx('0b3d3a'), hx('0f6e66'); WATER = hx('4fc3f7'); BRICK = hx('c1502e'); LIGHTB = hx('f2a65a'); SAND = hx('e8c88d'); STONE = hx('8d8478'); WHITE = (1, 1, 1); YEL = hx('ffe066'); INK = hx('0b1f1e'); RED = hx('ff5252')

def lab(c, t):
    vgrad(c, B1, B2)
    c.set_source_rgba(1, 1, 1, .05)
    for k in range(-H, W, 80): c.move_to(k, 0); c.line_to(k + H, H); c.set_line_width(30); c.stroke()

def tank(c, x, y, w, h, level, t):
    c.set_source_rgba(1, 1, 1, .12); rrect(c, x, y, w, h, 20); c.fill()
    wy = y + h * (1 - level)
    c.set_source_rgba(*WATER, .55); c.move_to(x, wy)
    for k in range(0, int(w) + 20, 20): c.line_to(x + k, wy + 8 * math.sin(k / 40 + t * 4))
    c.line_to(x + w, y + h); c.line_to(x, y + h); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, .6); c.set_line_width(8); rrect(c, x, y, w, h, 20); c.stroke()
    return wy

def brick(c, x, y, ang, col, porous=False, s=1.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(S(s), S(s)); c.set_source_rgb(*col); rrect(c, -90, -45, 180, 90, 10); c.fill()
    if porous:
        c.set_source_rgba(0, 0, 0, .25)
        for k in range(14): c.arc(-70 + (k * 37) % 140, -25 + (k * 23) % 50, 6, 0, 2 * math.pi); c.fill()
    c.restore()

def bubbles(c, x0, x1, ybot, t):
    c.set_source_rgba(1, 1, 1, .5)
    for k in range(18):
        x = x0 + (k * 53) % (x1 - x0); y = ybot - ((t * 140 + k * 97) % 500)
        c.arc(x, y, 5 + k % 4, 0, 2 * math.pi); c.fill()

def s0(t, d):
    s, c = surf(); lab(c, t)
    wy = tank(c, 90, 700, 900, 700, .7, t); bubbles(c, 120, 960, 1380, t)
    p = ease(seg(t, .3, 1.6))
    brick(c, 330, 600 + (1340 - 600) * p, .2 * p, BRICK)                       # sinks
    fy = 600 + (wy - 600) * bounce(seg(t, .3, 1.4)) + 10 * math.sin(t * 3)   # floats
    brick(c, 750, fy, .05 * math.sin(t * 2), LIGHTB, porous=True)
    img = to_rgb(s)
    img = over(img, en('NORMAL', 54, WHITE, 620, st=5, x=330), seg(t, 1.2, 1.5))
    img = over(img, en('RAMAPPA', 54, YEL, 620, st=5, x=750), seg(t, 1.2, 1.5))
    img = over(img, pop(en('EXPERIMENT', 110, YEL, 220, st=10, box=((0, 0, 0, .35), 22)), seg(t, 0, .3), 280))
    return img

def s1(t, d):
    s, c = surf(); lab(c, t)
    # chisel + hammer icon
    p = back(seg(t, 0, .4)); c.save(); c.translate(W / 2, 760); c.scale(S(p), S(p)); c.rotate(-.5)
    c.set_source_rgb(*hx('cfd8dc')); c.rectangle(-14, -160, 28, 200); c.fill(); c.set_source_rgb(*hx('8d5a2b')); c.rectangle(-20, -240, 40, 90); c.fill(); c.restore()
    img = to_rgb(s)
    name = 'RAMAPPA'
    for k, ch in enumerate(name):
        pk = seg(t, .4 + k * .07, .65 + k * .07)
        img = over(img, pop(en(ch, 150, YEL, 970, serif=True, st=8, x=W / 2 + (k - 3) * 112), pk, 1060), pk)
    img = over(img, en('NAMED AFTER ITS ARCHITECT', 56, WHITE, 1170, st=4), seg(t, d * .5, d * .6))
    img = over(img, pop(en('BY TRADITION', 64, INK, 260, st=0, box=((1, .88, .4, 1), 20)), seg(t, d * .55, d * .75), 300))
    return img

def s2(t, d):
    s, c = surf(); lab(c, t)
    # crown + sword
    p = back(seg(t, .2, .6)); c.save(); c.translate(W / 2 - 170, 820); c.scale(S(p), S(p)); c.set_source_rgb(*YEL)
    c.move_to(-110, 40); c.line_to(-110, -40); c.line_to(-55, 0); c.line_to(0, -70); c.line_to(55, 0); c.line_to(110, -40); c.line_to(110, 40); c.close_path(); c.fill(); c.restore()
    q = back(seg(t, .6, 1.0)); c.save(); c.translate(W / 2 + 190, 840); c.rotate(.6); c.scale(S(q), S(q)); c.set_source_rgb(*hx('cfd8dc'))
    c.move_to(-12, -200); c.line_to(12, -200); c.line_to(12, 60); c.line_to(0, 90); c.line_to(-12, 60); c.close_path(); c.fill()
    c.set_source_rgb(*hx('8d5a2b')); c.rectangle(-50, -220, 100, 20); c.rectangle(-10, -280, 20, 60); c.fill(); c.restore()
    img = to_rgb(s)
    img = over(img, pop(en('1213 CE', 190, WHITE, 300, st=12), seg(t, 0, .35), 400, kind='elastic'))
    img = over(img, en('KAKATIYA KING GANAPATI DEVA', 50, YEL, 1040, st=4), seg(t, .5, .8))
    img = over(img, en('GENERAL RECHARLA RUDRA', 56, WHITE, 1110, st=5), seg(t, 1.0, 1.3))
    img = over(img, pop(en('40 YEARS TO BUILD', 90, YEL, 1230, st=8), seg(t, d * .75, d * .85), 1280))
    return img

def s3(t, d):
    s, c = surf(); lab(c, t)
    # scale comparison: heavy vs light
    tilt = -.22 * ease(seg(t, .5, 1.4))
    c.save(); c.translate(W / 2, 980); c.set_source_rgb(*WHITE); c.rectangle(-10, 0, 20, 360); c.fill()
    c.rotate(tilt); c.rectangle(-380, -10, 760, 20); c.fill()
    brick(c, -300, -70, 0, BRICK, s=.9); brick(c, -300, -150, 0, BRICK, s=.9)
    brick(c, 300, -70, 0, LIGHTB, True, .9); brick(c, 300, -150, 0, LIGHTB, True, .9)
    c.restore()
    img = to_rgb(s)
    img = over(img, en('HEAVY', 64, RED, 1250, st=5, x=W / 2 - 300), seg(t, .6, .9))
    img = over(img, en('LIGHT · POROUS', 64, YEL, 1250, st=5, x=W / 2 + 270), seg(t, .6, .9))
    img = over(img, pop(en('LESS WEIGHT ON TOP', 80, WHITE, 280, st=8), seg(t, d * .5, d * .7), 330))
    return img

def s4(t, d):
    s, c = surf(); lab(c, t)
    quake = math.sin(t * 30) * 10 * seg(t, d * .45, d * .55) * (1 - seg(t, d * .8, d))
    c.set_source_rgb(*SAND); c.rectangle(0, 1250, W, 400); c.fill()
    c.set_source_rgba(0, 0, 0, .15)
    for k in range(60): c.arc((k * 71) % W, 1270 + (k * 37) % 360, 6, 0, 2 * math.pi); c.fill()
    c.save(); c.translate(quake * .3, 0)
    c.set_source_rgb(*STONE); c.rectangle(260, 900, 560, 350); c.fill()
    for k in range(5):
        w = 460 - k * 80; c.set_source_rgb(*(LIGHTB if k % 2 == 0 else hx('e0954c'))); c.rectangle(W / 2 - w / 2, 900 - (k + 1) * 80, w, 80); c.fill()
    c.restore()
    c.set_source_rgba(*RED, .8 * abs(quake) / 10); c.set_line_width(6)
    for k in range(4): c.move_to(80 + k * 20, 1150); c.line_to(80 + k * 20 + 30 * math.sin(t * 25 + k), 1250); c.stroke()
    img = to_rgb(s)
    img = over(img, pop(en('SAND-BOX FOUNDATION', 74, YEL, 1680, st=6), seg(t, .2, .5), 1720))
    img = over(img, pop(en('BUILT TO ABSORB QUAKES', 74, WHITE, 260, st=8), seg(t, d * .6, d * .8), 320))
    return img

def s5(t, d):
    s, c = surf(); lab(c, t)
    # generic heritage badge (laurels), no logos
    p = back(seg(t, 0, .5)); c.save(); c.translate(W / 2, 700); c.scale(S(p), S(p))
    c.set_source_rgb(*YEL); c.arc(0, 0, 220, 0, 2 * math.pi); c.set_line_width(16); c.stroke()
    for side in (-1, 1):
        for k in range(7):
            a = math.pi / 2 + side * (0.4 + k * .3); x = math.cos(a) * 270; y = math.sin(a) * 270
            c.save(); c.translate(x, y); c.rotate(a + side * 1.2); c.scale(1, .45); c.arc(0, 0, 40, 0, 2 * math.pi); c.restore(); c.fill()
    c.restore()
    img = to_rgb(s)
    img = over(img, pop(en('2021', 150, WHITE, 610, st=10), seg(t, .2, .5), 690))
    img = over(img, en('WORLD HERITAGE', 64, YEL, 1060, st=6), seg(t, .5, .8))
    img = place_card(img, PH + '00.jpg', seg(t, d * .55, d * .55 + .4), cy=760, ang0=5) if t > d * .55 else img
    return img

THEME = dict(transitions=['pushup', 'iris', 'wipe', 'pushup', 'zoom'], bpm=96, perc_hz=350, drone_hz=61.7, cap_col=(1, 1, 1), hl=YEL, hl_last=True, cap_y=1500, cap_sz=88, boom_at=1.1, pops=[1.3], words=3)
if __name__ == '__main__':
    build(WORK, [s0, s1, s2, s3, s4, s5], 'R5_ramappa_experiment.mp4', THEME, stills=len(sys.argv) > 1)
