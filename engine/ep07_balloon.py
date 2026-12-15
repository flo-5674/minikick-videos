"""Episode 7: The runaway balloon - Hoot flies after it and brings it back."""
import sys, math
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *

TOTAL = 30.0; KIND = "day"
bg = make_bg(KIND)

def draw(c, t):
    cloud(c, 200 + t * 6, 420, 0.9); cloud(c, 760 - t * 4, 700, 0.6)
    fx = lerp(-150, 380, seg(t, 0, 3)) if t < 3 else 380
    fy = GROUND - hop(t, 0, 3, 5, 25) - hop(t, 5, 8, 4, 120) - hop(t, 25, 27, 3, 50)
    hand = (fx + 75, fy - 130)
    # balloon state
    if t < 3.6: bx, by = fx + 70 + 15 * math.sin(t * 2), fy - 560; send = hand
    elif t < 16.5:
        k = seg(t, 3.6, 16.5); bx = lerp(fx + 70, 930, k) + 40 * math.sin(t * 1.7); by = lerp(fy - 560, 230, k ** 0.7)
        send = (bx + 10, by + 330 + 20 * math.sin(t * 3))
    if 12 <= t < 16.5:
        k = seg(t, 12, 16.5); ox = lerp(-150, bx, k); oy = lerp(700, by + 390, k) - math.sin(k * PI) * 150
        owl(c, ox, oy, 0.7, t, flap=0.5 + 0.5 * math.sin(t * 26), flip=(k > 0.5))
    if 16.5 <= t < 20.5:
        k = seg(t, 16.5, 20.5); ox = lerp(930 + 40 * math.sin(16.5 * 1.7), fx + 180, k); oy = lerp(230 + 390, fy - 260, k)
        bx, by = ox - 10 + 20 * math.sin(t * 2), oy - 690; send = (ox, oy - 40)
        owl(c, ox, oy, 0.7, t, mood="happy", flap=0.5 + 0.5 * math.sin(t * 24), flip=True)
    if t >= 20.5:
        bx, by = fx + 70 + 15 * math.sin(t * 2), fy - 560; send = hand
        k = seg(t, 20.5, 21.5); ox = lerp(fx + 180, 700, k); oy = lerp(fy - 260, GROUND, k) - hop(t, 25, 27, 3, 50)
        om = "happy2" if t >= 23 else "happy"
        owl(c, ox, oy, 0.85, t, mood=om, flip=True, flap=(0.5 + 0.5 * math.sin(t * 24) if k < 1 else (0.6 if 25 <= t < 27 else 0)))
    fm = "happy"
    if 3.6 <= t < 5: fm = "surprised"
    if 8 <= t < 12: fm = "sad"
    if 12 <= t < 16.5: fm = "surprised"
    if t >= 23: fm = "happy2"
    fox(c, fx, fy, 1.0, t, mood=fm, flip=True, look=(-0.8 if t > 3.6 else 0))
    balloon(c, bx, by, 95, send[0], send[1])
    # wind gust lines
    if 3.0 <= t < 4.5:
        k = seg(t, 3.0, 4.5)
        for i in range(4):
            yy = 900 + i * 110; xx = lerp(-300, W + 200, k) - i * 80
            src(c, (1, 1, 1, 0.7 * (1 - k))); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(xx, yy); c.curve_to(xx + 80, yy - 30, xx + 160, yy + 30, xx + 240, yy); c.stroke()
    bubble_icon(c, fx, fy - 450, pop_scale(t, 3.7, 5.0), "!")
    if 8.5 <= t < 12: tear(c, fx + 34, fy - 160, t, 8.5)
    if 20.3 <= t < 21.6: sparkle_burst(c, fx + 75, fy - 300, t, 20.3, 1.3, 10, 140)
    hearts_rise(c, (fx + 700) / 2, 1150, t, 22, n=6, every=0.8)

S = Sound(TOTAL)
S.music([67, 71, 74, 79, 78, 74, 71, None, 72, 76, 79, 76, 74, 71, 67, None], beat=0.4, style="pluck")
for k in range(5): S.boing(0.3 + k * 0.6, 0.08)
S.whoosh(3.0, 1.4, 0.4); S.pop(3.7, 0.3)
for k in range(4): S.boing(5.1 + k * 0.75, 0.2)
S.sad(8.4); S.hoot(11.2, 0.3); S.flap(12.0, 20); S.chime(16.5, 1318, 3, 0.07, 0.2); S.flap(17.0, 16)
S.chime(20.3, 1046, 6, 0.08, 0.25)
for k in range(3): S.boing(25.1 + k * 0.66, 0.15)
for k in range(6): S.add(S.tone(1318, 0.5, 7), 22.4 + k * 0.8, 0.07)

if __name__ == "__main__":
    if "--still" in sys.argv:
        still(TOTAL, bg, draw, [2, 4, 7, 10, 14, 18, 21, 26], "/home/claude/shorts/out/ep07_strip.png", KIND, 0.16)
    else:
        render(TOTAL, bg, draw, S, "/home/claude/shorts/out/ep07_balloon.mp4", KIND)
