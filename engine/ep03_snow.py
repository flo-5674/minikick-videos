"""Episode 3: Snow day - Maple builds a snowman, Hoot brings a carrot, the snowman smiles."""
import sys, math
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *

TOTAL = 32.0; KIND = "snow"
bg = make_bg(KIND, flowers=False)
SM = (650, GROUND + 10)

def carrot(c, x, y, s=1.0):
    src(c, (1, 0.55, 0.1)); c.move_to(x - 30 * s, y - 9 * s); c.line_to(x + 30 * s, y); c.line_to(x - 30 * s, y + 9 * s); c.close_path(); c.fill()
    src(c, (0.3, 0.7, 0.3)); c.move_to(x - 30 * s, y); c.line_to(x - 48 * s, y - 14 * s); c.move_to(x - 30 * s, y); c.line_to(x - 48 * s, y + 12 * s)
    c.set_line_width(5 * s); c.stroke()

def draw(c, t):
    snowflakes(c, t, n=50, seed=4, speed=70, alpha=0.6)
    built = seg(t, 8.5, 15.5)
    if built > 0:
        snowman(c, *SM, 1.0, built=built, nose=t >= 19.2, scarf=t >= 21.6, smile=t >= 23)
        if built < 1:
            for k in range(6): circle(c, SM[0] - 160 + (k * 53) % 320, SM[1] - 20 - (k * 31 % 40), 10, (1, 1, 1, 0.8))
    # Maple
    if t < 3: fx = lerp(-150, 330, seg(t, 0, 3))
    elif t < 20.5: fx = 330
    elif t < 21.5: fx = lerp(330, 430, seg(t, 20.5, 21.5))
    else: fx = 430 if t < 22.5 else lerp(430, 300, seg(t, 22.5, 23.3))
    fy = GROUND - hop(t, 0, 3, 5, 25) - hop(t, 4.9, 5.5, 1, 70) - hop(t, 8.5, 15.5, 10, 35) - hop(t, 20.5, 21.5, 1, 50)
    mood = "happy"
    if 3.6 <= t < 4.9: mood = "surprised"
    if 23 <= t < 25: mood = "surprised"
    if t >= 25: mood = "happy2"
    fox(c, fx, fy, 1.0, t, mood=mood, scarf=t < 21.6, look=(0.8 if t >= 8 else 0))
    # snowflake falling onto her nose
    if 3.0 <= t < 4.9:
        k = seg(t, 3.0, 3.8); circle(c, lerp(fx + 40, fx, k), lerp(fy - 500, fy - 150, k), 10, (1, 1, 1))
    if 4.9 <= t < 5.6: sparkle_burst(c, fx, fy - 150, t, 4.9, 0.7, 8, 90)
    # Hoot brings a carrot
    if t >= 16:
        if t < 18.5:
            k = seg(t, 16, 18.5); hx = lerp(1200, 760, k); hy = lerp(500, SM[1] - 370, k)
            owl(c, hx, hy, 0.75, t, flap=0.5 + 0.5 * math.sin(t * 26), flip=True); carrot(c, hx - 10, hy + 15)
        elif t < 19.2:
            owl(c, 760, SM[1] - 370, 0.75, t, flap=0.5 + 0.5 * math.sin(t * 26), flip=True)
            carrot(c, lerp(750, 690, seg(t, 18.5, 19.2)), SM[1] - 438)
        elif t < 20.2:
            k = seg(t, 19.2, 20.2); owl(c, lerp(760, 880, k), lerp(SM[1] - 370, GROUND, k), 0.75, t, flap=0.5 + 0.5 * math.sin(t * 26), flip=True)
        else:
            m = "surprised" if 23 <= t < 25 else ("happy2" if t >= 25 else "happy")
            owl(c, 880, GROUND - hop(t, 25, 27, 3, 40), 0.75, t, mood=m, flip=True, flap=(0.6 if 25 <= t < 27 else 0))
    bubble_icon(c, fx, fy - 440, pop_scale(t, 6.0, 8.2), "bulb", t)
    if 23 <= t < 24.5: sparkle_burst(c, SM[0], SM[1] - 440, t, 23, 1.3, 12, 200)
    bubble_icon(c, fx, fy - 440, pop_scale(t, 23.1, 24.6), "!")
    hearts_rise(c, SM[0], SM[1] - 600, t, 25, n=6, every=0.7)
    snowflakes(c, t, n=40, seed=9, speed=120, alpha=0.95)

S = Sound(TOTAL)
S.music([72, 76, 79, 76, 77, 81, 79, None, 76, 79, 84, 79, 74, 77, 72, None], beat=0.42, style="pluck")
S.crunch(0.2, 8, 0.36); S.add(S.tone(1800, 0.6, 5), 3.1, 0.08); S.sneeze(4.5)
S.ding(6.0)
for k in range(10): S.crunch(8.6 + k * 0.7, 1, 0.1, 0.2); S.pop(8.9 + k * 0.7, 0.08)
S.flap(16.0, 10); S.pop(19.2, 0.3); S.flap(19.3, 4); S.crunch(20.6, 2, 0.4)
S.pop(21.6, 0.25); S.chime(23.0, 1318, 6, 0.07, 0.25); S.pop(23.1, 0.2)
for k in range(3): S.boing(25.1 + k * 0.66, 0.15)
for k in range(6): S.add(S.tone(1568, 0.5, 7), 25.5 + k * 0.7, 0.07)

if __name__ == "__main__":
    if "--still" in sys.argv:
        still(TOTAL, bg, draw, [2, 4.2, 5.1, 7, 12, 17, 19, 22, 23.6, 27], "/home/claude/shorts/out/ep03_strip.png", KIND, 0.15)
    else:
        render(TOTAL, bg, draw, S, "/home/claude/shorts/out/ep03_snowman.mp4", KIND)
