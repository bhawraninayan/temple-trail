"""R2 Lepakshi — POV / INVESTIGATION. Dark detective HUD, cyan scan lines, cloth under hanging pillar."""
import sys, math; sys.path.insert(0, '/home/claude/today')
from engine import *
WORK = '/home/claude/today/r2'; PH = '/home/claude/dl/lepakshi/'
BG1, BG2 = hx('060b1a'), hx('12233f'); CY = hx('35e0ff'); RED = hx('ff3b3b'); STONE = hx('b9a58a'); STONE_D = hx('6e5c47'); GOLD = hx('ffd166'); WHITE = (1, 1, 1)
FLOOR = 1330

def hud(c, t):
    vgrad(c, BG1, BG2)
    c.set_source_rgba(*CY, .07); c.set_line_width(2)
    for x in range(0, W, 60): c.move_to(x, 0); c.line_to(x, H); c.stroke()
    for y in range(0, H, 60): c.move_to(0, y); c.line_to(W, y); c.stroke()
    sy = (t * 520) % H
    g = cairo.LinearGradient(0, sy - 120, 0, sy); g.add_color_stop_rgba(0, *CY, 0); g.add_color_stop_rgba(1, *CY, .25)
    c.set_source(g); c.rectangle(0, sy - 120, W, 120); c.fill()
    c.set_source_rgba(*CY, .8); c.set_line_width(5)
    for (x, y, dx, dy) in ((40, 40, 1, 1), (W - 40, 40, -1, 1), (40, H - 40, 1, -1), (W - 40, H - 40, -1, -1)):
        c.move_to(x, y + 70 * dy); c.line_to(x, y); c.line_to(x + 70 * dx, y); c.stroke()

def floor(c):
    c.set_source_rgb(*hx('2a2f3a')); c.rectangle(0, FLOOR, W, H - FLOOR); c.fill()
    c.set_source_rgba(*CY, .4); c.set_line_width(3); c.move_to(0, FLOOR); c.line_to(W, FLOOR); c.stroke()

def pillar(c, x, base, h=900, w=130, gap=0, tilt=0, glowc=None):
    c.save(); c.translate(x, base - gap); c.rotate(tilt)
    if glowc: glow(c, 0, -h / 2, h * .6, glowc, .35)
    c.set_source_rgb(*STONE); c.rectangle(-w / 2, -h, w, h); c.fill()
    c.set_source_rgb(*STONE_D)
    for k in range(6): c.rectangle(-w / 2, -h + 40 + k * h / 6, w, 14); c.fill()
    c.rectangle(-w / 2 - 25, -h - 40, w + 50, 40); c.rectangle(-w / 2 - 20, -30, w + 40, 30); c.fill()
    for k in range(3):
        c.arc(0, -h + 120 + k * h / 3, 26, 0, 2 * math.pi); c.fill()
    c.restore()

def ceiling(c):
    c.set_source_rgb(*hx('3a3f4a')); c.rectangle(0, 330, W, 70); c.fill()

def cloth(c, x, y, p):
    c.save(); c.set_source_rgb(*RED)
    c.move_to(x - 140, y)
    for k in range(8): c.line_to(x - 140 + k * 40, y + 8 * math.sin(k + p * 12))
    c.line_to(x + 140, y + 26)
    for k in range(8, -1, -1): c.line_to(x - 140 + k * 40, y + 26 + 8 * math.sin(k + p * 12))
    c.close_path(); c.fill(); c.restore()

def magnifier(c, x, y, r=120):
    c.save(); c.set_source_rgba(*CY, .15); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*WHITE); c.set_line_width(14); c.arc(x, y, r, 0, 2 * math.pi); c.stroke()
    c.set_line_width(26); c.move_to(x + r * .7, y + r * .7); c.line_to(x + r * 1.5, y + r * 1.5); c.stroke(); c.restore()

def s0(t, d):
    s, c = surf(); hud(c, t); ceiling(c); floor(c)
    z = 1.0 + .5 * ease(seg(t, .3, 1.2)); c.save(); c.translate(W / 2, FLOOR); c.scale(z, z); c.translate(-W / 2, -FLOOR)
    pillar(c, W / 2, FLOOR, gap=34, glowc=CY)
    p = seg(t, .6, d - .2); cloth(c, -200 + (W + 400) * ease(p), FLOOR - 30, t)
    c.restore()
    magnifier(c, W / 2 + 250, FLOOR - 250 + 6 * math.sin(t * 4), 100 + 8 * math.sin(t * 3))
    img = to_rgb(s)
    img = over(img, pop(en('CASE FILE #001', 60, CY, 170, st=0), seg(t, 0, .25), 200))
    img = over(img, pop(en('?!', 220, RED, 470, st=12), seg(t, .9, 1.2), 580, kind='elastic'), seg(t, .9, 1.0))
    return img

def s1(t, d):
    s, c = surf(); hud(c, t); ceiling(c); floor(c)
    n = int(70 * ease(seg(t, .1, d * .6)))
    for k in range(n):
        r, col = divmod(k, 10); x = 80 + col * 102; y = 600 + r * 95
        c.set_source_rgba(*STONE, .9); c.rectangle(x - 14, y, 28, 80); c.fill()
    if t > d * .6:
        q = seg(t, d * .6, d * .6 + .4)
        pillar(c, W / 2, FLOOR, h=560, w=110, gap=14 * q, glowc=RED)
    img = to_rgb(s)
    img = over(img, en(f'{n} PILLARS', 100, WHITE, 230, st=8))
    if t > d * .6: img = over(img, pop(en('1 IS HANGING', 80, RED, 360, st=8), seg(t, d * .6, d * .6 + .3), 400))
    return img

def s2(t, d):
    s, c = surf(); hud(c, t)
    for k, x in enumerate((360, 720)):
        p = back(seg(t, .1 + k * .25, .5 + k * .25)); c.save(); c.translate(x, 1100); c.scale(S(p), S(p)); c.set_source_rgb(*GOLD)
        c.arc(0, -330, 60, 0, 2 * math.pi); c.fill(); c.move_to(-90, -260); c.line_to(90, -260); c.line_to(120, 0); c.line_to(-120, 0); c.close_path(); c.fill()
        c.restore()
    img = to_rgb(s)
    img = over(img, pop(en('c. 1530', 170, CY, 230, st=10), seg(t, 0, .35), 330, kind='elastic'))
    img = over(img, en('VIRUPANNA  &  VIRANNA', 58, WHITE, 1160, st=6), seg(t, .7, 1.0))
    img = over(img, en('VIJAYANAGARA EMPIRE', 48, GOLD, 1240, st=4), seg(t, 1.0, 1.3))
    return img

def s3(t, d):
    s, c = surf(); hud(c, t); ceiling(c); floor(c)
    push = ease(seg(t, d * .45, d * .7))
    sh = max(0, 1 - abs(t - d * .7) / .35) if t > d * .6 else 0
    c.translate(rng.normal(0, 10 * sh), rng.normal(0, 10 * sh))
    pillar(c, W / 2 + 60, FLOOR, gap=14 - 8 * push, tilt=0.05 * push)
    # engineer silhouette with hat + lever
    c.save(); c.translate(260, FLOOR); c.set_source_rgb(*hx('0d0d0d'))
    c.arc(0, -330, 42, 0, 2 * math.pi); c.fill(); c.rectangle(-70, -380, 140, 16); c.rectangle(-40, -420, 80, 50); c.fill()
    c.move_to(-60, -285); c.line_to(60, -285); c.line_to(70, -110); c.line_to(-70, -110); c.close_path(); c.fill()
    c.rectangle(-55, -110, 40, 110); c.rectangle(15, -110, 40, 110); c.fill()
    c.set_source_rgb(*hx('777777')); c.set_line_width(16); c.move_to(40, -200); c.line_to(220 + 30 * push, -20); c.stroke(); c.restore()
    img = to_rgb(s)
    img = over(img, pop(en('LEGEND', 70, GOLD, 200, st=0, box=((.9, .2, .2, .85), 20)), seg(t, 0, .3), 240))
    img = over(img, en('BRITISH ENGINEER · 1900s', 54, WHITE, 330, st=4), seg(t, .2, .5))
    return img

def s4(t, d):
    s, c = surf(); hud(c, t)
    img = to_rgb(s)
    img = place_card(img, PH + '05.jpg', seg(t, .1, .5), cy=720, ang0=-5)
    img = over(img, en('REAL PHOTO · LEPAKSHI', 40, WHITE, 1060, st=3), seg(t, .5, .7))
    if t > d * .55:
        s2_, c2 = surf(); c2.set_source_rgba(0, 0, 0, 0)
        img = over(img, pop(en('WOULD YOU TRY?', 96, CY, 1180, st=8), seg(t, d * .55, d * .55 + .3), 1240))
    return img

THEME = dict(transitions=['glitch', 'iris', 'glitch', 'zoom'], bpm=88, perc_hz=300, drone_hz=55, cap_col=(1, 1, 1), hl=CY, hl_last=True, cap_sz=88, boom_at=1.5, words=3)
if __name__ == '__main__':
    build(WORK, [s0, s1, s2, s3, s4], 'R2_lepakshi_investigation.mp4', THEME, stills=len(sys.argv) > 1)
