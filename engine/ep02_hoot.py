"""Episode 2: Maple meets Hoot - a little owl fell out of its nest."""
import sys, math
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *

TOTAL = 34.0; KIND = "night"
bg = make_bg(KIND, trees=[(820, GROUND, 1.0)])
NEST = (930, 1122)

def fox_x(t):
    if t < 3: return lerp(-150, 420, seg(t, 0, 3))
    if t < 7: return lerp(420, 520, seg(t, 6, 7))
    if t < 20: return 520
    if t < 22: return lerp(520, 700, seg(t, 20, 22))
    return 700

def draw(c, t):
    nest(c, *NEST)
    fx = fox_x(t)
    fy = GROUND - hop(t, 0, 3, 5, 30) - hop(t, 6, 7, 2, 25) - hop(t, 20, 22, 3, 90)
    mood = "happy"
    if 3 <= t < 6: mood = "surprised"
    if 7 <= t < 15: mood = "sad"
    if t >= 27: mood = "happy2"
    fox(c, fx, fy, 1.0, t, mood=mood, look=(0.8 if 3 <= t < 17 else (0.6 if t >= 22 else 0)))
    # ---- Hoot
    if t < 17.5:
        hx, hy = 690, GROUND
        lift = 0
        if 12 <= t < 13.6: lift = math.sin((t - 12) / 1.6 * PI) * 90
        omood = "sad" if t < 15 else "surprised"
        owl(c, hx, hy - lift, 0.8, t, mood=omood, flap=(0.5 + 0.5 * math.sin(t * 30) if 12 <= t < 13.6 else 0), look=-0.6)
        if 5 <= t < 12: tear(c, hx - 18, hy - 125, t, 5)
    elif t < 22.4:
        k = seg(t, 17.5, 18.3)
        hx = lerp(690, fx, k); hy = lerp(GROUND, fy - 230, k) - math.sin(k * PI) * 80
        owl(c, hx, hy, 0.8, t, mood="happy", flap=(0.8 if k < 1 else 0))
    elif t < 24:
        k = seg(t, 22.4, 24)
        hx = lerp(fx, NEST[0], k); hy = lerp(fy - 230, NEST[1] - 10, k) - math.sin(k * PI) * 120
        owl(c, hx, hy, 0.8, t, mood="happy", flap=0.5 + 0.5 * math.sin(t * 28))
    else:
        flap = 0.5 + 0.5 * math.sin(t * 10) if 24 <= t < 27 else 0
        owl(c, NEST[0], NEST[1] - 10, 0.8, t, mood=("happy2" if t >= 27 else "happy"), flap=flap)
    # ---- cues
    bubble_icon(c, fx, fy - 440, pop_scale(t, 3.2, 5.6), "?")
    bubble_icon(c, fx, fy - 440, pop_scale(t, 6.0, 7.2), "!")
    thought(c, 760, 1180, pop_scale(t, 8.5, 11.8), lambda cc: (cc.set_source_rgb(0.16, 0.18, 0.42), cc.paint(), nest(cc, 0, 30, 0.8)), t)
    bubble_icon(c, fx, fy - 470, pop_scale(t, 15.2, 17.4), "bulb", t)
    if t >= 25: hearts_rise(c, (fx + NEST[0]) / 2, 1050, t, 25, n=6, every=0.8)
    sparkle_burst(c, NEST[0], NEST[1] - 60, t, 24.0, 1.2)

S = Sound(TOTAL)
S.music([72, 76, 79, None, 74, 77, 81, None, 72, 76, 79, 84, 79, 76, 74, None], beat=0.55)
for k in range(5): S.boing(0.3 + k * 0.6, 0.10)
S.hoot(3.0); S.pop(3.2); S.pop(6.0, 0.25); S.boing(6.2, 0.1); S.boing(6.7, 0.1)
S.sad(5.5); S.hoot(9.0, 0.2)
S.flap(12.0, 6); S.boing(13.6, 0.22); S.sad(13.9, 0.14)
S.ding(15.2); S.flap(17.5, 3); S.pop(18.3)
for k in range(3): S.boing(20.1 + k * 0.66, 0.2)
S.flap(22.4, 8); S.chime(24.0, 1046, 6, 0.08); S.hoot(25.0, 0.3)
for k in range(6): S.add(S.tone(1318, 0.5, 7), 25.4 + k * 0.8, 0.07)

if __name__ == "__main__":
    if "--still" in sys.argv:
        still(TOTAL, bg, draw, [2, 4.5, 9, 13, 16, 19, 23, 26, 30], "/home/claude/shorts/out/ep02_strip.png", KIND, 0.16)
    else:
        render(TOTAL, bg, draw, S, "/home/claude/shorts/out/ep02_maple_meets_hoot.mp4", KIND)
