"""Who is hiding in the bush? - hook, 3 rounds, funny climax (big rumble -> tiny frog). Shorts-safe layout."""
import sys, math
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *
from animals import *

TOTAL = 22.0; KIND = "day"
BX, BY = 830, GROUND + 15
FX, HX = 220, 430
R1, R2, R3 = 0.0, 6.0, 12.4          # round starts
REV1, REV2, REV3 = 3.2, 9.2, 16.2    # reveals

def shake_amt(t):
    a = 0
    for s, e, k in [(R1, REV1, 1.0), (R2, REV2, 1.0), (R3 + 0.4, REV3, 2.6), (TOTAL - 0.8, TOTAL, 1.0)]:
        if s <= t < e: a = k * (0.6 + 0.4 * math.sin((t - s) * 3))
    return a

def peek(t, rev, hide):
    """0..1 how far the animal is out of the bush"""
    if t < rev or t >= hide + 0.4: return 0
    return seg(t, rev, rev + 0.25) * (1 - seg(t, hide, hide + 0.4))

def draw(c, t):
    cloud(c, 200 + t * 6, 400, 0.85); cloud(c, 820 - t * 4, 640, 0.6)
    # ---- animals behind the bush
    k = peek(t, REV1, 5.4)
    if k > 0: cow(c, BX, BY - 120 - 170 * k + hop(t, REV1, REV1 + 0.5, 1, 30), 1.0, t, mood=("surprised" if t < REV1 + 0.6 else "happy"))
    if REV2 <= t < 12.0:
        if t < 10.6:
            k = peek(t, REV2, 99); duck(c, BX, BY - 120 - 140 * k, 0.9, t, flip=True, quack=(1 if REV2 + 0.05 < t < REV2 + 0.4 or 10.0 < t < 10.3 else 0))
        else:   # the duck waddles off to the right, out of the bush
            p = seg(t, 10.6, 12.0); duck(c, lerp(BX, BX + 520, p), lerp(BY - 260, GROUND, min(1, p * 2.5)) - abs(math.sin(t * 14)) * 12, 0.9, t)
    bush(c, BX, BY, 1.25, shake_amt(t), t)
    # ---- the tiny frog (climax)
    if t >= REV3:
        if t < REV3 + 0.6:
            p = seg(t, REV3, REV3 + 0.6); fx_, fy_ = BX, BY - 250 - math.sin(p * PI) * 160
        elif t < 18.6:
            fx_, fy_ = BX, BY - 260
        elif t < 19.4:   # hops onto Hoot's head
            p = seg(t, 18.6, 19.4); fx_ = lerp(BX, HX, p); fy_ = lerp(BY - 260, GROUND - 250, p) - math.sin(p * PI) * 200
        else:
            fx_, fy_ = HX, GROUND - 250 - hop(t, 19.6, 21.0, 3, 30)
        fmood = "happy2" if t >= 17.6 else "happy"
        frog(c, fx_, fy_, 0.6, t, mood=fmood)
    # ---- Maple and Hoot
    scared = R3 + 0.4 <= t < REV3 + 0.9
    lean = 70 * seg(t, R3 + 0.4, R3 + 1.0) * (1 - seg(t, REV3 + 0.9, REV3 + 1.4))     # they huddle together
    jump_back = hop(t, REV1, REV1 + 0.6, 1, 90)
    laugh = hop(t, 17.6, 19.0, 4, 30)
    shiver = 6 * math.sin(t * 55) if scared else 0
    fm = hm = "happy"
    if R1 <= t < REV1 or R2 <= t < REV2: fm = hm = "surprised"
    if scared: fm = hm = "surprised"
    if REV3 + 0.9 <= t < 17.6: fm = hm = "sleepy"          # deadpan blink at the tiny frog
    if 17.6 <= t: fm = hm = "happy2"
    if REV2 + 0.2 <= t < 12: hm = "happy2"
    fox(c, FX + lean + shiver - 40 * seg(t, REV1, REV1 + 0.3) * (1 - seg(t, REV1 + 0.8, REV1 + 1.4)), GROUND - jump_back - laugh, 0.95, t,
        mood=fm, flip=True, look=-0.8)
    owl(c, HX - lean * 0.6 + shiver, GROUND - laugh, 0.8, t, mood=hm, flip=True, look=-0.5, flap=(0.8 if scared or laugh > 5 else 0))
    # ---- cues
    for s, e in [(R1 + 0.25, REV1), (R2 + 0.25, REV2)]:
        bubble_icon(c, BX, BY - 420, 1.4 * pop_scale(t, s, e), "?")
    bubble_icon(c, FX + lean, GROUND - 440, pop_scale(t, R3 + 0.5, REV3), "!"); bubble_icon(c, HX - lean * 0.6, GROUND - 350, pop_scale(t, R3 + 0.6, REV3), "!")
    for i, s in enumerate([R1 + 1.2, R1 + 1.9, R1 + 2.6, R2 + 1.2, R2 + 1.9, R2 + 2.6]):   # 3 guessing dots per round
        r0 = R1 if i < 3 else R2; rv = REV1 if i < 3 else REV2
        if s <= t < rv: circle(c, BX - 60 + (i % 3) * 60, BY - 560, 16, (1, 1, 1, 0.95))
    sparkle_burst(c, BX, BY - 300, t, REV1, 0.9, 10, 160); sparkle_burst(c, BX, BY - 300, t, REV2, 0.9, 10, 160)
    if 17.6 <= t: hearts_rise(c, (FX + HX) / 2, GROUND - 450, t, 17.8, n=4, every=0.7)

S = Sound(TOTAL)
S.music([72, 76, 79, None, 77, 74, 72, None], beat=0.32, style="pluck", gain=0.35, end=REV3 - 1.6)
S.music([72, 76, 79, 84, 79, 76, 77, 74], beat=0.3, style="pluck", gain=0.45, start=17.6)
S.add(moo(), R1 + 0.25, 0.55); S.add(moo(1.2), REV1 + 0.05, 0.5); S.boing(REV1, 0.25); S.pop(REV1, 0.25)
for s in (R1 + 1.2, R1 + 1.9, R1 + 2.6, R2 + 1.2, R2 + 1.9, R2 + 2.6): S.add(S.tone(1000, 0.08, 40, 0.1), s, 0.2)
S.add(quack(), R2 + 0.25, 0.5); S.add(quack(), R2 + 0.62, 0.5)
S.boing(REV2, 0.25); S.pop(REV2, 0.25); S.add(quack(), REV2 + 0.05, 0.5); S.add(quack(), 10.0, 0.45)
for k in range(6): S.add(quack(0.15), 10.7 + k * 0.22, 0.12)          # waddling
S.add(rumble(), R3 + 0.4, 0.65); S.add(rumble(1.2), R3 + 2.0, 0.5)
for k in range(14): S.add(S.tone(300, 0.06, 40, 0.3), R3 + 3.0 + k * 0.06 * (1 + (14 - k) * 0.04), 0.18)   # drum roll
S.add(ribbit(), REV3 + 0.2, 0.55)
S.add(S.tone(523, 0.5, 6, 0.1), REV3 + 1.0, 0.12)                     # 'pling' of disbelief
giggle(S, 17.6, 900, 0.18); giggle(S, 17.9, 700, 0.15)
S.add(ribbit(0.3), 19.4, 0.4); S.boing(19.4, 0.2)
S.whoosh(TOTAL - 0.9, 0.8, 0.15)

if __name__ == "__main__":
    bg = make_safe_bg(KIND)
    if "--still" in sys.argv:
        still_safe(bg, draw, [0.6, 4, 7.5, 10.2, 11.3, 14, 16.5, 17.2, 20], "/home/claude/shorts/out/sound01_strip.png", KIND, ui=True, scale=0.18)
    else:
        render_safe(TOTAL, bg, draw, S, "/home/claude/shorts/out/Wer_ist_im_Busch_Probe.mp4", KIND)
