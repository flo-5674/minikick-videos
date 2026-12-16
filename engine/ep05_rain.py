"""Episode 5: Rainy day - Maple shares a big leaf as umbrella, then a rainbow appears."""
import sys, math
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *

TOTAL = 31.0; KIND = "rain"
bg = make_bg(KIND)

def plant(c, x, y, has_leaf):
    src(c, (0.25, 0.55, 0.28)); c.set_line_width(10); c.move_to(x, y); c.curve_to(x - 20, y - 120, x + 10, y - 200, x, y - 260); c.stroke()
    leaf_umbrella(c, x - 90, y - 140, 0.45, -0.6); leaf_umbrella(c, x + 80, y - 190, 0.4, 0.6)
    if has_leaf: leaf_umbrella(c, x, y - 300, 0.55, 0.1)

def draw(c, t):
    clear = seg(t, 20, 23)
    if clear > 0:
        gl = cairo.RadialGradient(880, 420, 10, 880, 420, 260); gl.add_color_stop_rgba(0, 1, 0.95, 0.6, 0.8 * clear); gl.add_color_stop_rgba(1, 1, 0.95, 0.6, 0)
        c.set_source(gl); c.arc(880, 420, 260, 0, 2 * PI); c.fill(); circle(c, 880, 420, 90, (1, 0.9, 0.4, clear))
        c.set_source_rgba(0.6, 0.82, 1.0, 0.35 * clear); c.rectangle(WXL, 0, WXR - WXL, GROUND - 300); c.fill()
    rainbow(c, 540, 1380, 620, seg(t, 23, 26))
    dark = seg(t, 3, 4.5) * (1 - clear)
    for i, (x0, y0, s) in enumerate([(150, 330, 1.3), (520, 260, 1.6), (900, 360, 1.3), (330, 520, 1.0), (760, 560, 1.1)]):
        drift = (t - 20) * 220 * (1 if i % 2 else -1) if t > 20 else 0
        cloud(c, x0 + drift, y0, s, (0.55, 0.58, 0.66, 0.95 * dark))
    plant(c, 150, GROUND, t < 12.3)
    raindrops(c, t, k=seg(t, 4.5, 5.5) * (1 - seg(t, 19.5, 21)))
    # positions
    if t < 4: fx = 420 + 60 * math.sin(t * 2.2); hx = 690 - 50 * math.sin(t * 2.2)
    elif t < 11: fx, hx = 420, 690
    elif t < 12.3: fx, hx = lerp(420, 230, seg(t, 11, 12.3)), 690
    elif t < 13.8: fx, hx = lerp(230, 470, seg(t, 12.3, 13.8)), 690
    else: fx, hx = 470, lerp(690, 640, seg(t, 14, 15))
    fy = GROUND - hop(t, 0, 4, 6, 50) - hop(t, 11, 13.8, 5, 35) - hop(t, 26, 28, 3, 50)
    hy = GROUND - hop(t, 0, 4, 6, 50) - hop(t, 26, 28, 3, 50)
    shiver = 5 * math.sin(t * 50) if 5.5 <= t < 14 else 0
    fm = hm = "happy"
    if 4.2 <= t < 5.5: hm = "surprised"
    if 5.5 <= t < 9: fm = hm = "sad"
    if 9 <= t < 14: hm = "sad"
    if 23 <= t < 25: fm = hm = "surprised"
    if t >= 25: fm = hm = "happy2"
    flip_f = 11 <= t < 12.3
    fox(c, fx, fy, 1.0, t, mood=fm, flip=not flip_f, look=-0.8)
    owl(c, hx + shiver, hy, 0.85, t, mood=hm, flip=True, flap=(0.6 if 26 <= t < 28 else 0))
    if 5.5 <= t < 14: tear(c, hx + 25, hy - 140, t, 5.5)
    if 4.0 <= t < 4.6:
        k = seg(t, 4.0, 4.4); src(c, (0.6, 0.8, 1, 1)); ellipse(c, hx, lerp(hy - 500, hy - 210, k), 9, 14); c.fill()
    if 12.3 <= t < 13.8: leaf_umbrella(c, fx + 60, fy - 330, 0.55, -0.3)
    if t >= 13.8:
        tilt = 0.15 + 0.05 * math.sin(t * 2) if t < 20 else lerp(0.15, -1.2, seg(t, 21, 22.5))
        leaf_umbrella(c, fx + 90, fy - 400, 0.95, tilt)
    bubble_icon(c, hx, hy - 330, pop_scale(t, 4.3, 5.6), "!")
    bubble_icon(c, fx, fy - 440, pop_scale(t, 9.2, 11.0), "bulb", t)
    bubble_icon(c, fx - 40, fy - 450, pop_scale(t, 23.2, 24.8), "!")
    hearts_rise(c, (fx + hx) / 2, 1100, t, 15.5, n=3, every=1.0)
    hearts_rise(c, (fx + hx) / 2, 1100, t, 26, n=4, every=0.8)

S = Sound(TOTAL)
S.music([72, 74, 76, 79, 76, 74, 72, None, 69, 72, 76, 74, 72, 69, 67, None], beat=0.45, style="pluck", end=4.2)
for k in range(6): S.boing(0.2 + k * 0.66, 0.1)
S.whoosh(3.0, 1.5, 0.2); S.pop(4.3, 0.3); S.rain(4.5, 21.5, 0.06)
S.sad(5.6); S.ding(9.2); S.crunch(11.0, 4, 0.33, 0.12); S.whoosh(12.3, 0.4, 0.2, seed=4); S.pop(13.8, 0.25)
S.music([72, 76, 79, 76, 72, None, 74, 77], beat=0.55, start=14, end=20, gain=0.7)
S.whoosh(20.5, 1.5, 0.2, seed=6); S.chime(23.0, 1046, 7, 0.09, 0.22)
S.music([72, 76, 79, 84, 79, 76, 77, 81], beat=0.4, style="pluck", start=24.5)
for k in range(3): S.boing(26.1 + k * 0.66, 0.15)

if __name__ == "__main__":
    if "--still" in sys.argv:
        still(TOTAL, bg, draw, [2, 4.3, 7, 10, 12.5, 16, 21.5, 24, 28], "/home/claude/shorts/out/ep05_strip.png", KIND, 0.15)
    else:
        render(TOTAL, bg, draw, S, "/home/claude/shorts/out/ep05_rain.mp4", KIND)
