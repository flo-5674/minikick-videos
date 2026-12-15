"""Episode 6: Maple can't sleep - Hoot sings a lullaby and the little star becomes a night light."""
import sys, math
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *

TOTAL = 31.0; KIND = "night"
bg = make_bg(KIND)
BX, BY = 520, GROUND - 20

def draw(c, t):
    bed(c, BX, BY, 1.0)
    jitter = 18 * math.sin(t * 9) if 5 <= t < 7.5 else 0
    fm = "happy"
    if t < 3: fm = "happy"
    elif t < 4.4: fm = "sleepy"
    elif t < 6: fm = "surprised"
    elif t < 9.5: fm = "sad"
    elif t < 14.5: fm = "happy"
    else: fm = "sleepy"
    look = 0.8 * math.sin(t * 1.6) if t < 3 else (-0.8 if 9.5 <= t < 14.5 else 0)
    fox(c, BX - 40 + jitter, BY - 40, 0.9, t, mood=fm, look=look, flip=True, wag=0)
    blanket(c, BX - 40 + jitter * 0.5, BY - 5, 1.0)
    # Hoot flies to the bed post
    if 9 <= t < 11.5:
        k = seg(t, 9, 11.5); owl(c, lerp(1200, BX + 225, k), lerp(600, BY - 135, k) - math.sin(k * PI) * 100, 0.7, t, flap=0.5 + 0.5 * math.sin(t * 26), flip=True)
    elif t >= 11.5:
        om = "happy" if t < 22 else "sleepy"
        sway = 0.08 * math.sin(t * 2.2) if 12 <= t < 22 else 0
        c.save(); c.translate(BX + 225, BY - 135); c.rotate(sway); owl(c, 0, 0, 0.7, t, mood=om, flip=True, flap=(0.3 + 0.3 * math.sin(t * 4.4) if 12 <= t < 22 else 0)); c.restore()
        if 12.2 <= t < 22: notes(c, BX + 200, BY - 300, t, 12.2, (1, 0.95, 0.7))
    # the little star comes down as a night light
    if t >= 18:
        k = seg(t, 18, 21); sx = lerp(860, BX - 230, k); sy = lerp(450, BY - 300, k) + 10 * math.sin(t * 2)
        star(c, sx, sy, 38, t, face=True, glow=1.2 + 0.3 * math.sin(t * 3))
        if 21 <= t < 22.5: sparkle_burst(c, sx, sy, t, 21, 1.2, 8, 90)
    bubble_icon(c, BX - 40 + jitter, BY - 430, pop_scale(t, 4.5, 6.2), "?")
    if t >= 23: zzz(c, BX + 10, BY - 360, t, 23)
    if t >= 24.5: zzz(c, BX + 260, BY - 330, t, 24.5)
    # gentle dim towards the end
    if t > 25: c.set_source_rgba(0.02, 0.02, 0.1, 0.35 * seg(t, 25, 30)); c.paint()

S = Sound(TOTAL)
S.add(S.tone(300, 1.0, 2, 0.2), 1.0, 0.08)
S.pop(4.5, 0.25); S.boing(5.1, 0.12); S.boing(5.8, 0.12); S.boing(6.5, 0.12); S.sad(7.5, 0.15)
S.flap(9.0, 12); S.hoot(11.6, 0.3)
S.music([76, 79, 84, 79, 77, 74, 76, None, 72, 76, 79, 76, 74, 71, 72, None], beat=0.6, start=12.2, end=29.5)
S.chime(18.0, 1046, 5, 0.12, 0.15); S.chime(21.0, 1568, 4, 0.08, 0.15)

if __name__ == "__main__":
    if "--still" in sys.argv:
        still(TOTAL, bg, draw, [2, 3.5, 5.5, 8, 10, 14, 19, 22, 26], "/home/claude/shorts/out/ep06_strip.png", KIND, 0.15)
    else:
        render(TOTAL, bg, draw, S, "/home/claude/shorts/out/ep06_sleep.mp4", KIND)
