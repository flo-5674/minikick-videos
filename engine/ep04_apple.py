"""Episode 4: One apple, two friends - fighting doesn't work, sharing does."""
import sys, math
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *

TOTAL = 31.0; KIND = "day"
bg = make_bg(KIND, trees=[(560, GROUND - 10, 1.0)])
TREE_APPLES = [(470, 1040), (650, 990), (530, 930), (700, 1080)]
FALL0 = (610, 1000)

def draw(c, t):
    cloud(c, 230, 380, 0.9); cloud(c, 820 + 15 * math.sin(t * 0.3), 640, 0.7)
    for ax, ay in TREE_APPLES: apple(c, ax, ay, 26)
    # Maple / Hoot positions
    if t < 3: fx = lerp(-150, 300, seg(t, 0, 3))
    elif t < 5.5: fx = 300
    elif t < 6.5: fx = lerp(300, 440, seg(t, 5.5, 6.5))
    elif t < 11.2: fx = 440 + 12 * math.sin(t * 14) * (t < 11)
    elif t < 12: fx = lerp(440, 330, seg(t, 11.2, 12))
    elif t < 20: fx = 330
    elif t < 20.8: fx = lerp(330, 420, seg(t, 20, 20.8))
    else: fx = 420
    hx = 800 if t < 5.5 else (lerp(800, 690, seg(t, 5.5, 6.5)) if t < 6.5 else (690 - 12 * math.sin(t * 14) if t < 11.2 else (lerp(690, 800, seg(t, 11.2, 12)) if t < 20 else lerp(800, 680, seg(t, 20, 20.8)) if t < 20.8 else 680)))
    fy = GROUND - hop(t, 0, 3, 5, 25) - hop(t, 5.5, 6.5, 2, 30) - hop(t, 11.2, 12, 1, 60)
    hy = GROUND - hop(t, 5.5, 6.5, 2, 30) - hop(t, 11.2, 12, 1, 60)
    fm = hm = "happy"
    if 4 <= t < 5.5: fm = hm = "surprised"
    if 6.5 <= t < 11.2: fm = hm = "angry"
    if 12 <= t < 15: fm = hm = "sad"
    if 22 <= t < 26: fm = hm = ("chew" if (t * 3) % 1 < 0.5 else "happy")
    if t >= 26: fm = hm = "happy2"
    fox(c, fx, fy, 1.0, t, mood=fm, flip=t >= 3, look=-0.8 if t >= 3 else 0)
    owl(c, hx, hy, 0.85, t, mood=hm, flip=True, flap=(0.4 + 0.4 * math.sin(t * 20) if 6.5 <= t < 11.2 else 0))
    # the apple
    if 3 <= t < 4.2:
        k = seg(t, 3, 4.0); apple(c, FALL0[0] - 50 * k, lerp(FALL0[1], 1440, k * k), 34)
    elif 4.2 <= t < 6.5: apple(c, 560, 1440 - hop(t, 4.0, 4.6, 1, 40), 34)
    elif 6.5 <= t < 11.2: apple(c, 565 + 10 * math.sin(t * 14), 1330, 34)
    elif 11.2 <= t < 17:
        k = seg(t, 11.2, 13); apple(c, lerp(565, 560, k), 1330 + (1440 - 1330) * k - math.sin(k * PI) * 80, 34)
    elif 17 <= t < 19: apple(c, 560, lerp(1440, 1250, seg(t, 17, 18)), 34 + 6 * math.sin(t * 8))
    elif 19 <= t < 22:
        k = seg(t, 19, 20.6)
        if t < 21: apple(c, lerp(545, fx + 80, k), lerp(1250, fy - 140, k), 46, half=-1); apple(c, lerp(575, hx - 75, k), lerp(1250, hy - 120, k), 46, half=1)
        else: apple(c, fx + 95, fy - 150, 46, half=-1); apple(c, hx - 75, hy - 120, 46, half=1)
    elif 22 <= t < 26:
        s = 1 - seg(t, 22, 25.5)
        if s > 0.05: apple(c, fx + 95, fy - 150, 46 * s, half=-1); apple(c, hx - 75, hy - 120, 46 * s, half=1)
    if 19 <= t < 20.2: sparkle_burst(c, 560, 1250, t, 19, 1.2, 10, 150)
    bubble_icon(c, fx, fy - 440, pop_scale(t, 4.1, 5.5), "!"); bubble_icon(c, hx, hy - 330, pop_scale(t, 4.2, 5.5), "!")
    for k_ in (0, 1.6, 3.2):
        bubble_icon(c, fx + 70, fy - 420, pop_scale(t, 7 + k_, 8.3 + k_), "angry"); bubble_icon(c, hx - 60, hy - 330, pop_scale(t, 7.6 + k_, 8.9 + k_), "angry")
    if 12.5 <= t < 15: tear(c, fx - 34, fy - 160, t, 12.5); tear(c, hx + 25, hy - 140, t, 12.9)
    bubble_icon(c, fx, fy - 470, pop_scale(t, 15.2, 17.2), "bulb", t)
    hearts_rise(c, (fx + hx) / 2, 1150, t, 26, n=5, every=0.8)

S = Sound(TOTAL)
S.music([67, 71, 74, 71, 72, 76, 74, None, 67, 71, 74, 79, 77, 74, 72, None], beat=0.42, style="pluck")
for k in range(5): S.boing(0.3 + k * 0.6, 0.08)
S.whoosh(3.0, 0.8, 0.2); S.boing(4.0, 0.3); S.pop(4.1); S.pop(4.2, 0.2)
for k in range(12): S.whoosh(6.6 + k * 0.38, 0.2, 0.12, seed=k)
S.add(S.tone(220, 2.0, 1.5, 0.4), 7.0, 0.1)
S.boing(11.2, 0.25); S.boing(12.0, 0.2); S.sad(12.5)
S.ding(15.2); S.chime(17.0, 880, 3, 0.1, 0.2); S.pop(19.0, 0.4); S.chime(19.05, 1318, 5, 0.06, 0.22)
S.munch(22.3, 8, 0.2); S.munch(24.1, 6, 0.15)
for k in range(5): S.add(S.tone(1318, 0.5, 7), 26.4 + k * 0.8, 0.07)

if __name__ == "__main__":
    if "--still" in sys.argv:
        still(TOTAL, bg, draw, [2, 3.6, 4.6, 8, 12.2, 14, 16, 18, 19.5, 21.5, 23, 27], "/home/claude/shorts/out/ep04_strip.png", KIND, 0.13)
    else:
        render(TOTAL, bg, draw, S, "/home/claude/shorts/out/ep04_apple.mp4", KIND)
