"""Episode 9: The Cookie Thief - Maple's Christmas cookies vanish one by one. Hoot is suspected ... but the thief
is Pip, perfectly camouflaged as the silver tray (only his blinking eyes give him away). Everyone shares. Wordless."""
import sys, math
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *
from animals import *

TOTAL = 28.0; KIND = "snow"
STUMP = (640, GROUND)
TRAY_Y = GROUND - 150
TRAY_COL = (0.80, 0.83, 0.88)
COOKIE_X = [-90, -45, 0, 45, 90]
GONE = [7.0, 12.6, 15.9]                 # when a cookie vanishes (index 4, 3, 2)
REVEAL = 18.6
FX0, HX = 260, 930

def cookie_draw(c, x, y, r=24, bite=False):
    circle(c, x, y, r, (0.80, 0.58, 0.32)); circle(c, x, y, r * 0.86, (0.90, 0.68, 0.40))
    for dx, dy in [(-0.35, -0.3), (0.3, -0.4), (0.4, 0.25), (-0.25, 0.35), (0, 0)]: circle(c, x + dx * r, y + dy * r, r * 0.13, (0.35, 0.20, 0.10))
    if bite: circle(c, x + r * 0.8, y - r * 0.5, r * 0.45, (0, 0, 0, 0)); src(c, (0.97, 0.98, 1)); c.arc(x + r * 0.85, y - r * 0.55, r * 0.45, 0, 2 * PI); c.fill()

def stump(c, x, y):
    src(c, (0.55, 0.36, 0.22)); c.rectangle(x - 110, y - 140, 220, 140); c.fill()
    src(c, (0.72, 0.52, 0.34)); ellipse(c, x, y - 140, 110, 28); c.fill()
    src(c, (0.60, 0.42, 0.26)); c.set_line_width(4); ellipse(c, x, y - 140, 60, 15); c.stroke()
    src(c, (0.97, 0.98, 1)); ellipse(c, x - 60, y - 145, 45, 12); c.fill()      # a bit of snow

def n_cookies(t):
    return 5 - sum(1 for g in GONE if t >= g)

def draw(c, t):
    snowflakes(c, t, n=45, seed=4, speed=60, alpha=0.6)
    stump(c, *STUMP)
    # tray + cookies (steam while warm)
    on_stump = t >= 3.2
    tx = STUMP[0] if on_stump else None
    if on_stump:
        src(c, (0.62, 0.65, 0.72)); ellipse(c, tx, TRAY_Y + 4, 150, 26); c.fill()
        src(c, TRAY_COL); ellipse(c, tx, TRAY_Y, 145, 22); c.fill()
        n = n_cookies(t) if t < 21.5 else 0
        for i in range(n): cookie_draw(c, tx + COOKIE_X[i], TRAY_Y - 14)
        if t < 7:
            for k in range(3):
                ph = (t * 0.7 + k / 3) % 1
                c.set_source_rgba(1, 1, 1, 0.5 * (1 - ph)); c.set_line_width(6)
                xx = tx - 60 + k * 60; c.move_to(xx, TRAY_Y - 40 - ph * 90); c.curve_to(xx + 15, TRAY_Y - 60 - ph * 90, xx - 15, TRAY_Y - 80 - ph * 90, xx, TRAY_Y - 100 - ph * 90); c.stroke()
    # Pip: hidden on the tray, tray-coloured; only his eyes blink now and then
    if on_stump:
        if t < REVEAL:
            pcol = TRAY_COL; blink = ((t + 0.3) % 2.2) < 0.15
            chameleon(c, tx + 40, TRAY_Y - 6, 0.55, t, col=pcol, mood="happy", blink=blink, flip=True)
        else:
            k = seg(t, REVEAL, REVEAL + 0.4)
            pcol = tuple(lerp(a, b, k) for a, b in zip(TRAY_COL, (0.95, 0.35, 0.40)))       # blushes red
            if t >= 22.5: pcol = PIP                                                      # his own turquoise again
            mood = "surprised" if t < 20 else ("sad" if t < 21.5 else "happy2")
            jump = hop(t, REVEAL, REVEAL + 0.5, 1, 60) + hop(t, 24.5, 26.5, 3, 30)
            chameleon(c, tx + 40, TRAY_Y - 6 - jump, 0.55, t, col=pcol, mood=mood, blink=False, flip=True)
            if t < 21.5: cookie_draw(c, tx - 10, TRAY_Y - 70 - jump, 20, bite=True)       # caught with the cookie
            for i in range(3):                                                            # crumbs
                circle(c, tx + 10 + i * 16, TRAY_Y - 28 + (i % 2) * 6, 5, (0.80, 0.58, 0.32))
    # Maple carries the tray in, then gets Hoot
    if t < 3.2:
        fx = lerp(-150, STUMP[0] - 170, seg(t, 0, 3.0)); fy = GROUND - hop(t, 0, 3.0, 5, 22)
        fox(c, fx, fy, 1.0, t, mood="happy2", scarf=True)
        src(c, (0.62, 0.65, 0.72)); ellipse(c, fx + 150, fy - 150, 120, 20); c.fill(); src(c, TRAY_COL); ellipse(c, fx + 150, fy - 154, 115, 17); c.fill()
        for i in range(5): cookie_draw(c, fx + 150 + COOKIE_X[i] * 0.8, fy - 166, 20)
    else:
        sneak = seg(t, 13.6, 15.4) * (1 - seg(t, 16.2, 17.0))
        fx = lerp(STUMP[0] - 170, FX0, seg(t, 3.4, 4.6))
        fx = lerp(fx, STUMP[0] - 230, sneak)
        fm = "happy"
        if 7.2 <= t < 8.4 or 12.8 <= t < 13.6 or 16.0 <= t < 16.8: fm = "surprised"
        if 8.4 <= t < 11.2: fm = "angry"                      # suspicious of Hoot
        if REVEAL <= t < 20: fm = "surprised"
        if 20 <= t: fm = "happy2"
        look = -0.8 if 8.4 <= t < 11.2 else 0.8
        step = hop(t, 13.6, 15.4, 4, 12)
        laugh = hop(t, 20.0, 21.5, 3, 30) + hop(t, 24.5, 26.5, 3, 30)
        fox(c, fx, GROUND - step - laugh, 0.95, t, mood=fm, look=0.8, scarf=True)
        if 22.0 <= t: cookie_draw(c, fx + 70, GROUND - 120 - laugh, 22)
    # Hoot flies in, gets suspected, shakes his head
    if t >= 4.0:
        k = seg(t, 4.0, 6.2)
        hx = lerp(1250, HX, k); hy = lerp(500, GROUND, k) - math.sin(k * PI) * 120
        hm = "happy"
        if 7.2 <= t < 8.4 or 12.8 <= t < 13.6 or 16.0 <= t < 16.8 or REVEAL <= t < 20: hm = "surprised"
        if 8.6 <= t < 11.2: hm = "sad"
        if t >= 20: hm = "happy2"
        shake = 0.9 * math.sin(t * 14) if 9.4 <= t < 11.0 else 0.6
        laugh = hop(t, 20.0, 21.5, 3, 30) + hop(t, 24.5, 26.5, 3, 30)
        owl(c, hx, hy - laugh, 0.8, t, mood=hm, scarf=True, look=shake if 9.4 <= t < 11.0 else 0.6,
            flap=(0.5 + 0.5 * math.sin(t * 24) if k < 1 else (0.6 if laugh > 5 else 0)))
        if 22.0 <= t: cookie_draw(c, hx + 62, GROUND - 150 - laugh, 22)
    # cues
    for g in GONE:
        sparkle_burst(c, STUMP[0] + 40, TRAY_Y - 30, t, g - 0.05, 0.5, 6, 70)
        bubble_icon(c, STUMP[0], TRAY_Y - 230, pop_scale(t, g + 0.15, g + 1.4), "?")
    bubble_icon(c, HX, GROUND - 340, pop_scale(t, 8.8, 11.2), "?")
    bubble_icon(c, STUMP[0] + 40, TRAY_Y - 200, pop_scale(t, REVEAL, REVEAL + 1.4), "!")
    if 15.6 <= t < 18.6: bubble_icon(c, STUMP[0] - 230, GROUND - 430, pop_scale(t, 16.8, 18.4), "?")
    if t >= 22.0: hearts_rise(c, STUMP[0], GROUND - 480, t, 22.2, n=4, every=0.8)
    snowflakes(c, t, n=30, seed=9, speed=110, alpha=0.9)

S = Sound(TOTAL)
S.music([72, 76, 79, 76, 74, 77, 79, None, 72, 76, 79, 84, 81, 79, 77, None], beat=0.42, style="pluck", gain=0.32, end=6.8)
S.music([69, None, 72, None, 69, None, 71, None], beat=0.38, style="pluck", gain=0.28, start=8.4, end=18.4)   # sneaky
S.crunch(0.2, 6, 0.3); S.ding(3.2, 0.2)
S.hoot(5.6, 0.3); S.flap(4.0, 10)
for g in GONE: S.munch(g - 0.4, 3, 0.35); S.pop(g, 0.2)
S.sad(8.8, 0.1)
for k in range(5): S.add(S.tone(700 - k * 40, 0.12, 14, 0.2), 13.7 + k * 0.38, 0.08)   # tiptoe
S.chime(REVEAL, 1318, 5, 0.06, 0.25); S.boing(REVEAL + 0.1, 0.3)
giggle(S, 20.0, 900, 0.18); giggle(S, 20.3, 700, 0.15)
S.munch(22.3, 4, 0.25)
S.music([76, 76, 76, None, 76, 76, 76, None, 76, 79, 72, 74, 76, None, None, None], beat=0.3, style="box", start=22.0, gain=1.0)   # Jingle Bells (traditional)
for k in range(3): S.boing(24.6 + k * 0.66, 0.12)

if __name__ == "__main__":
    bg = make_safe_bg(KIND, flowers=False)
    if "--still" in sys.argv:
        still_safe(bg, draw, [1.5, 5.5, 7.6, 10, 13, 14.8, 17.5, 19.2, 21, 23.5], "/home/claude/shorts/out/ep09_strip.png", KIND, scale=0.17)
    else:
        render_safe(TOTAL, bg, draw, S, "/home/claude/shorts/out/week52/Der_Keksdieb.mp4", KIND)
