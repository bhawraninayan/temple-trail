"""R1 Brihadeeswarar — MYTH-BUSTER. Bright day palette, tiers stacking, sun/shadow demo, BUSTED stamp."""
import sys, math; sys.path.insert(0, '/home/claude/today')
from engine import *
WORK = '/home/claude/today/r1'; PH = '/home/claude/dl/brihadeeswarar/'
SKY1, SKY2 = hx('2a9df4'), hx('bfe9ff'); SAND = hx('e9c58f'); SAND_D = hx('c89b5c')
STONE = hx('d9a66b'); STONE_D = hx('9c6a3a'); GOLD = hx('ffcc33'); RED = hx('e53935'); GREEN = hx('2e7d32'); WHITE = (1, 1, 1); INK = hx('1d2b36')

def ground(c, y=1350):
    c.set_source_rgb(*SAND); c.rectangle(0, y, W, H - y); c.fill()
    c.set_source_rgb(*SAND_D); c.rectangle(0, y, W, 14); c.fill()

def vimana(c, cx, base, s=1.0, tiers=13, col=STONE, dark=STONE_D):
    c.save(); c.translate(cx, base); c.scale(S(s), S(s))
    c.set_source_rgb(*dark); c.rectangle(-300, -60, 600, 60); c.fill()
    c.set_source_rgb(*col); c.rectangle(-270, -330, 540, 270); c.fill()
    c.set_source_rgb(*dark)
    for k in range(6): c.rectangle(-240 + k * 90, -300, 40, 220); c.fill()
    y = -330; w = 500
    for k in range(tiers):
        h = 52; w2 = w - 30
        c.move_to(-w / 2, y); c.line_to(-w2 / 2, y - h); c.line_to(w2 / 2, y - h); c.line_to(w / 2, y); c.close_path()
        c.set_source_rgb(*(col if k % 2 == 0 else (col[0] * .93, col[1] * .93, col[2] * .93))); c.fill()
        c.set_source_rgb(*dark)
        for j in range(max(2, int(w2 // 70))):
            xx = -w2 / 2 + 30 + j * 70
            if xx < w2 / 2 - 20: c.rectangle(xx, y - h + 14, 22, 26); c.fill()
        y -= h; w = w2
    if tiers >= 13:
        c.set_source_rgb(*col); c.arc(0, y - 40, 70, math.pi, 2 * math.pi); c.rectangle(-70, y - 40, 140, 40); c.fill()
        c.set_source_rgb(*GOLD); c.rectangle(-10, y - 175, 20, 70); c.fill(); c.arc(0, y - 130, 18, 0, 2 * math.pi); c.fill()
    c.restore()
    return y  # top y (local)

def sun(c, x, y, r=80):
    glow(c, x, y, r * 3, (1, .95, .6), .7); c.set_source_rgb(1, .93, .45); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def shadow(c, cx, base, ang, length):
    c.save(); c.translate(cx, base + 5)
    dx = math.cos(ang) * length; dy = math.sin(ang) * length * .25
    c.move_to(-260, 0); c.line_to(260, 0); c.line_to(260 + dx, dy); c.line_to(-260 + dx * .2 + dx * .5, dy); c.close_path()
    c.set_source_rgba(0, 0, 0, .5); c.fill(); c.restore()

def stamp(c, txt_layer_img, p): pass

def s0(t, d):
    s, c = surf(); vgrad(c, SKY1, SKY2); dust(c, t, (1, 1, 1), .25)
    sun(c, 540 + 30 * math.sin(t), 380); ground(c)
    vimana(c, W / 2, 1350, 0.9)
    img = to_rgb(s)
    img = over(img, pop(en('MYTH?', 170, RED, 470, st=12), seg(t, .2, .5), 560, kind='elastic'), seg(t, .2, .3))
    img = over(img, pop(hi('परछाईं नहीं गिरती', 90, WHITE, 300, st=9), seg(t, 0, .25), 360))
    return img

def s1(t, d):
    s, c = surf(); vgrad(c, SKY1, SKY2); sun(c, 860, 300, 60); ground(c, 1450)
    z = 1.15 - .15 * ease(t / d)
    c.save(); c.translate(W / 2, 1450); c.scale(z, z); c.translate(-W / 2, -1450)
    vimana(c, W / 2, 1450, 1.0); c.restore()
    img = to_rgb(s)
    img = over(img, slide(en('BRIHADEESWARAR', 84, INK, 190, serif=True, st=0), seg(t, 0, .3), dx=-W))
    img = over(img, slide(en('THANJAVUR · TAMIL NADU', 44, INK, 300, st=0), seg(t, .15, .45), dx=W))
    yrs = int(1000 * ease(seg(t, .6, d - .4)))
    img = over(img, pop(en(f'{yrs}+ YEARS', 110, GOLD, 1580 - 200, st=10), seg(t, .6, .8), 1440))
    return img

def s2(t, d):
    s, c = surf(); vgrad(c, hx('ffb347'), hx('ffe0a8')); ground(c, 1450)
    tiers = int(13 * ease(seg(t, .2, d - .6)))
    vimana(c, W / 2, 1450, .95, tiers=tiers)
    # crown
    p = back(seg(t, 0, .4)); c.save(); c.translate(W / 2, 330); c.scale(S(p), S(p)); c.set_source_rgb(*GOLD)
    c.move_to(-110, 40); c.line_to(-110, -40); c.line_to(-55, 0); c.line_to(0, -70); c.line_to(55, 0); c.line_to(110, -40); c.line_to(110, 40); c.close_path(); c.fill(); c.restore()
    img = to_rgb(s)
    img = over(img, en('RAJARAJA CHOLA I', 60, INK, 420, st=0), seg(t, .2, .4))
    if tiers > 0: img = over(img, en(f'{tiers} STOREYS', 90, WHITE, 1560 - 170, st=8), seg(t, .6, .8))
    img = over(img, pop(en('1010 CE', 150, RED, 520, st=10), seg(t, .5, .8), 610, kind='elastic'), seg(t, .5, .6))
    return img

def s3(t, d):
    s, c = surf(); vgrad(c, SKY1, SKY2); ground(c, 1500)
    imp = .9; sh = max(0, 1 - (t - imp) / .3) if t > imp else 0
    c.translate(rng.normal(0, 12 * sh), rng.normal(0, 12 * sh))
    top = 1500 + vimana(c, W / 2, 1500, .75, tiers=13) * .75
    p = bounce(seg(t, .1, imp + .2)); by = -300 + (top - 40 - -300) * p
    c.set_source_rgb(*hx('7d7d7d')); rrect(c, W / 2 - 75, by - 70, 150, 110, 14); c.fill()
    c.set_source_rgba(0, 0, 0, .25); c.rectangle(W / 2 - 75, by + 20, 150, 20); c.fill()
    img = to_rgb(s)
    img = over(img, pop(en('80 TONNES', 140, RED, 230, st=12), seg(t, imp, imp + .3), 320, kind='elastic'), seg(t, imp, imp + .1))
    img = over(img, en('ONE GRANITE BLOCK ON TOP', 52, INK, 400, st=0), seg(t, imp + .4, imp + .7))
    return img

def s4(t, d):
    s, c = surf(); vgrad(c, SKY1, SKY2)
    ang = math.pi * (0.15 + .7 * ease(t / d)); sx = W / 2 - math.cos(ang) * 420; sy = 650 - math.sin(ang) * 380
    sun(c, sx, sy, 60); ground(c, 1380)
    shadow(c, W / 2, 1380, -ang + math.pi * 2, 520 * (1.2 - .7 * math.sin(ang)))
    vimana(c, W / 2, 1380, .75)
    img = to_rgb(s)
    if t > d * .45:
        img = place_card(img, PH + '00.jpg', seg(t, d * .45, d * .45 + .4), cy=700, ang0=5)
    img = over(img, pop(en('BUSTED', 170, GREEN, 1080, st=12), seg(t, .5, .75), 1170, kind='elastic'), seg(t, .5, .6))
    img = over(img, hi('परछाईं गिरती है', 84, WHITE, 1270, st=9), seg(t, .8, 1.0))
    return img

def s5(t, d):
    s, c = surf(); vgrad(c, hx('1d3557'), hx('457b9d')); dust(c, t, (1, 1, 1), .3)
    vimana(c, W / 2, 1700, .55, col=hx('e0b07a'))
    # paper plane flying
    p = t / d; x = -100 + (W + 200) * p; y = 900 - 300 * math.sin(p * math.pi)
    c.save(); c.translate(x, y); c.rotate(-.35); c.set_source_rgb(1, 1, 1)
    c.move_to(-90, 0); c.line_to(90, -40); c.line_to(-20, 50); c.close_path(); c.fill(); c.restore()
    img = to_rgb(s)
    img = over(img, pop(hi('दोस्त को भेजो', 120, GOLD, 330, st=10), seg(t, .2, .5), 420))
    return img

THEME = dict(transitions=['wipe', 'push', 'zoom', 'flash', 'iris'], bpm=104, perc_hz=420, drone_hz=73.4, cap_box=((0, 0, 0, .55), 22), cap_sz=86, boom_at=0.3, pops=[0.4, 0.8])
if __name__ == '__main__':
    build(WORK, [s0, s1, s2, s3, s4, s5], 'R1_brihadeeswarar_mythbuster.mp4', THEME, stills=len(sys.argv) > 1)
