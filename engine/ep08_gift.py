"""Episode 8: A gift for Hoot - a warm scarf, and the little star lights up the tree."""
import sys, math
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *

TOTAL = 32.0; KIND = "snow"
bg = make_bg(KIND, flowers=False)
TREE = (190, GROUND + 10)
BULBS = [(-60, -190, (0.95, 0.3, 0.3)), (55, -260, (0.3, 0.6, 0.95)), (-35, -360, (1, 0.85, 0.3)), (40, -150, (0.6, 0.4, 0.9)), (0, -440, (0.95, 0.3, 0.3))]

def fir(c, x, y, lit):
    src(c, (0.45, 0.3, 0.2)); c.rectangle(x - 22, y - 70, 44, 70); c.fill()
    for i, (w, top, bot) in enumerate([(170, -330, -60), (135, -450, -220), (95, -560, -360)]):
        src(c, (0.18, 0.52, 0.35)); c.move_to(x - w, y + bot); c.line_to(x, y + top); c.line_to(x + w, y + bot); c.close_path(); c.fill()
        src(c, (1, 1, 1)); c.move_to(x - w * 0.8, y + bot - 6); c.line_to(x, y + top + 25); c.line_to(x + w * 0.8, y + bot - 6)
        c.curve_to(x + w * 0.3, y + bot - 30, x - w * 0.3, y + bot - 30, x - w * 0.8, y + bot - 6); c.fill()
    for bx, by, col in BULBS:
        if lit > 0:
            gl = cairo.RadialGradient(x + bx, y + by, 0, x + bx, y + by, 40); gl.add_color_stop_rgba(0, *col, 0.7 * lit); gl.add_color_stop_rgba(1, *col, 0)
            c.set_source(gl); c.arc(x + bx, y + by, 40, 0, 2 * PI); c.fill()
        circle(c, x + bx, y + by, 14, tuple(v * (0.55 + 0.45 * lit) for v in col))

def draw(c, t):
    snowflakes(c, t, n=50, seed=4, speed=70, alpha=0.6)
    lit = seg(t, 21.5, 23)
    fir(c, *TREE, lit)
    # Maple carries the gift in
    fx = lerp(-180, 430, seg(t, 0, 3.5)) if t < 3.5 else (430 if t < 5 else lerp(430, 500, seg(t, 5, 6)))
    fy = GROUND - hop(t, 0, 3.5, 6, 25) - hop(t, 26, 28, 3, 45)
    # Hoot
    shiver = 5 * math.sin(t * 50) if t < 12.5 else 0
    hm = "sad" if t < 8 else ("surprised" if t < 12.5 else ("happy2" if t < 16 else "happy"))
    if 22 <= t < 24: hm = "surprised"
    if t >= 24: hm = "happy2"
    if t < 16.5 or t >= 21:
        if t < 16.5: hx, hy = 790, GROUND
        else:
            k = seg(t, 21, 24.5)
            if t < 21.6: hx, hy = lerp(TREE[0] + 20, TREE[0] + 20, 0), TREE[1] - 600
            else: hx, hy = lerp(TREE[0] + 160, 790, k), lerp(TREE[1] - 600, GROUND, k) - math.sin(k * PI) * 60
        landing = t >= 21 and t < 24.5
        owl(c, hx + shiver, hy - hop(t, 26, 28, 3, 45) * (t >= 26), 0.85, t, mood=hm, flip=True, scarf=t >= 12.5,
            flap=(0.5 + 0.5 * math.sin(t * 24) if (13 <= t < 15.5 or landing) else (0.6 if 26 <= t < 28 else 0)))
    else:
        k = seg(t, 16.5, 21)
        if k < 0.45:  # fly up and away
            kk = k / 0.45; hx, hy = lerp(790, 1150, kk), lerp(GROUND, 300, kk)
        else:  # come back carrying the little star to the tree top
            kk = (k - 0.45) / 0.55; hx, hy = lerp(1150, TREE[0] + 20, kk), lerp(300, TREE[1] - 600, kk)
            star(c, hx, hy + 30, 34, t, face=True, glow=1.2)
        owl(c, hx, hy, 0.75, t, flap=0.5 + 0.5 * math.sin(t * 26), flip=k < 0.45, scarf=True)
    if t >= 21: star(c, TREE[0], TREE[1] - 600, 44, t, face=True, glow=1.0 + 0.6 * lit)
    fm = "happy2" if t >= 24 else ("surprised" if 22 <= t < 24 else "happy")
    fox(c, fx, fy, 1.0, t, mood=fm, flip=True, look=-0.8)
    # gift
    if t < 6: gift(c, fx + 120, fy - 40, 0.75)
    elif t < 12.5:
        gx = 640 if t >= 7 else lerp(fx + 120, 640, seg(t, 6, 7))
        gift(c, gx, GROUND, 0.8, lid_open=seg(t, 10.2, 10.8))
        if t >= 10.4:  # scarf flies out to Hoot
            k = seg(t, 10.6, 12.4); sx = lerp(640, 790, k); sy = lerp(GROUND - 150, GROUND - 140, k) - math.sin(k * PI) * 260
            src(c, (0.2, 0.55, 0.9)); c.save(); c.translate(sx, sy); c.rotate(t * 6); rrect(c, -70, -14, 140, 28, 12); c.fill(); c.restore()
    if 10.3 <= t < 11.6: sparkle_burst(c, 640, GROUND - 160, t, 10.3, 1.3, 12, 160)
    if 12.4 <= t < 13.6: sparkle_burst(c, 790, GROUND - 160, t, 12.4, 1.2, 10, 120)
    bubble_icon(c, 790, GROUND - 330, pop_scale(t, 7.4, 9.6), "?")
    if 3 <= t < 7.4: tear(c, 815, GROUND - 140, t, 3)
    hearts_rise(c, 790, GROUND - 330, t, 13.2, n=3, every=0.7)
    bubble_icon(c, 790, GROUND - 330, pop_scale(t, 15.0, 16.6), "bulb", t)
    if 21.5 <= t < 23: sparkle_burst(c, TREE[0], TREE[1] - 350, t, 21.5, 1.5, 14, 260)
    hearts_rise(c, 540, 1100, t, 24.5, n=6, every=0.75)
    snowflakes(c, t, n=40, seed=9, speed=120, alpha=0.95)

S = Sound(TOTAL)
jingle = [76, 76, 76, None, 76, 76, 76, None, 76, 79, 72, 74, 76, None, None, None]
S.music([72, 76, 79, 76, 74, 77, 79, None, 72, 76, 79, 84, 81, 79, 77, None], beat=0.45, style="pluck", end=21)
S.crunch(0.2, 9, 0.38); S.sad(3.2, 0.12); S.crunch(5.0, 3, 0.35); S.pop(7.0, 0.2); S.pop(7.4, 0.25)
S.pop(10.2, 0.4); S.chime(10.25, 1318, 6, 0.06, 0.25); S.whoosh(10.6, 1.6, 0.25); S.chime(12.4, 1568, 4, 0.06, 0.2)
S.hoot(13.0, 0.3); S.flap(13.0, 12); S.ding(15.0); S.flap(16.5, 24); S.chime(21.5, 1046, 8, 0.1, 0.25)
S.music(jingle, beat=0.3, style="box", start=22.5, gain=1.2)
for k in range(3): S.boing(26.1 + k * 0.66, 0.15)

if __name__ == "__main__":
    if "--still" in sys.argv:
        still(TOTAL, bg, draw, [2, 5, 8, 11, 14, 17.5, 20, 22.5, 27], "/home/claude/shorts/out/ep08_strip.png", KIND, 0.15)
    else:
        render(TOTAL, bg, draw, S, "/home/claude/shorts/out/ep08_gift.mp4", KIND)
