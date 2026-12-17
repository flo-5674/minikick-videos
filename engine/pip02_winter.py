"""Where is Pip? #2 (winter) - Pip hides on giant Christmas baubles: orange, purple, pink; rainbow-sneeze climax."""
import sys, math
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *
from animals import *

TOTAL = 24.0; KIND = "snow"
FX, HX = 210, 410
RED, YEL, BLU, GRN = (1.0, 0.55, 0.12), (0.62, 0.35, 0.85), (1.0, 0.45, 0.68), (0.42, 0.78, 0.36)   # here: orange, purple, pink
ROUNDS = [  # start, found, end, colour, object
    (1.2, 5.2, 6.8, RED, "bauble"),
    (7.0, 11.0, 12.6, YEL, "bauble"),
    (12.8, 16.6, 18.2, BLU, "bauble"),
]

def bauble(c, x, y, col, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    src(c, (0, 0, 0, 0.12)); ellipse(c, 0, 0, 150, 22); c.fill()
    circle(c, 0, -150, 150, col)
    src(c, (1, 1, 1, 0.35)); ellipse(c, -60, -215, 38, 26); c.fill()
    c.save(); c.arc(0, -150, 150, 0, 2 * PI); c.clip()
    src(c, (1, 1, 1, 0.85)); c.rectangle(-160, -172, 320, 16); c.fill(); c.rectangle(-160, -132, 320, 16); c.fill()
    for k in range(-3, 4): circle(c, k * 42, -150, 7, (1, 0.92, 0.55))
    c.restore()
    src(c, (0.85, 0.72, 0.30)); rrect(c, -38, -330, 76, 40, 8); c.fill(); src(c, (0.70, 0.56, 0.20)); c.set_line_width(7); c.arc(0, -340, 18, PI, 2 * PI); c.stroke()
    c.restore()

def swatch(c, x, y, col, k):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    circle(c, 0, 0, 70, (1, 1, 1)); circle(c, 0, 0, 58, col); circle(c, -18, -20, 14, (1, 1, 1, 0.45)); c.restore()

def draw(c, t):
    cloud(c, 200 + t * 5, 400, 0.85); cloud(c, 820 - t * 4, 640, 0.6); snowflakes(c, t, 40, speed=60, alpha=0.8)
    rb = seg(t, 18.4, 19.2)
    if rb > 0: rainbow(c, 760, GROUND - 20, 300, rb)
    found_now = None
    for (s, f, e, col, obj) in ROUNDS:
        if not (s - 0.3 <= t < e): continue
        k = pop_scale(t, s - 0.3, e)
        if k <= 0.01: continue
        c.save(); c.translate(790, GROUND + 10); c.scale(k, k); c.translate(-790, -(GROUND + 10))
        bauble(c, 790, GROUND + 10, col, 0.95)
        c.restore()
        if t >= s:
            found = t >= f
            pcol = GRN if found else col
            px, py, ps = 800, GROUND - 255, 0.95
            if k > 0.99:
                chameleon(c, px, py - hop(t, f, f + 0.5, 1, 40), ps, t, col=pcol, mood=("happy2" if found else "happy"),
                          blink=(abs(t - (s + 2.6)) < 0.2) or None, flip=True)
            if abs(t - (s + 2.6)) < 0.35: sparkle_burst(c, px - 70, py - 70, t, s + 2.45, 0.6, 6, 60)   # hint: the eye blinks
            if found: found_now = (col, f, e)
    # intro: Pip waves, then "poof" - he turns grass-green and vanishes
    if t < 1.1:
        chameleon(c, 640, GROUND + 5, 1.0, t, col=(GRN if t < 0.55 else LAND["snow"][2]), mood="happy2", flip=True)
        sparkle_burst(c, 600, GROUND - 60, t, 0.55, 0.6, 10, 120)
    # climax: in front of the rainbow Pip can't decide on a colour ... and sneezes
    if t >= 18.6:
        jump = hop(t, 20.7, 21.1, 1, 60)
        chameleon(c, 760, GROUND + 5 - jump, 1.05, t, rainbow=(1 if 19.2 <= t < 22.5 else 0), col=GRN,
                  mood=("surprised" if 20.2 <= t < 20.7 else "happy2"), flip=True)
        if 20.7 <= t < 21.6: sparkle_burst(c, 820, GROUND - 120, t, 20.7, 0.9, 14, 180)
    # Maple and Hoot search
    searching = any(s <= t < f for (s, f, e, col, obj) in ROUNDS)
    look = 0.8 * math.sin(t * 2.2) if searching else -0.8
    fm = hm = "happy"
    for (s, f, e, col, obj) in ROUNDS:
        if f <= t < f + 0.8: fm = hm = "surprised"
    if 20.2 <= t < 20.8: fm = hm = "surprised"
    if t >= 20.8: fm = hm = "happy2"
    laugh = hop(t, 20.9, 23.0, 4, 30)
    fox(c, FX, GROUND - laugh, 0.9, t, mood=fm, flip=True, look=-look, scarf=True)
    owl(c, HX, GROUND - laugh, 0.75, t, mood=hm, flip=True, look=-look * 0.6, flap=(0.6 if laugh > 5 else 0))
    for (s, f, e, col, obj) in ROUNDS:
        if s <= t < f: bubble_icon(c, FX, GROUND - 430, pop_scale(t, s + 0.2, f), "?")
        who = FX if ROUNDS.index((s, f, e, col, obj)) != 1 else HX
        bubble_icon(c, who, GROUND - (430 if who == FX else 340), pop_scale(t, f, f + 1.0), "!")
    # colour swatch learning cue
    if found_now: swatch(c, 540, 520, found_now[0], pop_scale(t, found_now[1] + 0.2, found_now[2]))
    if t >= 21.0:
        for i, col in enumerate([RED, YEL, BLU]): swatch(c, 300 + i * 240, 520, col, pop_scale(t, 21.0 + i * 0.25, TOTAL) * 0.8)
        hearts_rise(c, (FX + HX) / 2, GROUND - 440, t, 21.3, n=3, every=0.7)

S = Sound(TOTAL)
S.music([76, 79, 83, 79, 76, None, 74, 79], beat=0.33, style="pluck", gain=0.38, end=18.4)
S.music([72, 76, 79, 84, 79, 76, 77, 74], beat=0.3, style="pluck", gain=0.45, start=21.0)
S.chime(0.1, 1318, 3, 0.05, 0.2); S.pop(0.55, 0.35); S.whoosh(0.55, 0.5, 0.2)
for (s, f, e, col, obj) in ROUNDS:
    S.pop(s - 0.3, 0.2)
    for k in range(3): S.add(S.tone(700 + k * 80, 0.15, 12, 0.2), s + 0.6 + k * 0.6, 0.08)   # sneaky search steps
    S.add(S.tone(2093, 0.3, 10), s + 2.6, 0.12)                                              # the blink hint
    S.ding(f, 0.3); giggle(S, f + 0.2, 1100, 0.14)
S.chime(18.4, 1046, 6, 0.07, 0.22)
for k in range(10): S.add(S.tone(500 + k * 90, 0.12, 14, 0.2), 19.2 + k * 0.1, 0.1)          # colour flicker
sneeze_big(S, 20.2); giggle(S, 21.0, 900, 0.18); giggle(S, 21.3, 700, 0.15)

if __name__ == "__main__":
    bg = make_safe_bg(KIND)
    if "--still" in sys.argv:
        still_safe(bg, draw, [0.3, 3, 5.6, 9, 11.4, 15, 17, 19.6, 22], "/home/claude/shorts/out/pip02_strip.png", KIND, scale=0.18)
    else:
        render_safe(TOTAL, bg, draw, S, "/home/claude/shorts/out/week52/Wo_ist_Pip_2.mp4", KIND)
