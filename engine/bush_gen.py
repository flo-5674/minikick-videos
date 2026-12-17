"""'Who's hiding in the bush?' generator. Same beat structure as sound01_bush.py (hook, 2 guessing rounds,
big-rumble climax -> tiny animal, it hops onto Hoot's head, laugh, loop), but animals, sounds and scenery come
from a config, so every episode is a new little story.
Usage: python3 bush_gen.py <episode-name> [--still]
"""
import sys, math
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *
from animals import *
from animals2 import *

def _wrap(fn, s, **kw):
    return lambda c, x, y, t, mood: fn(c, x, y, s, t, mood=mood, **kw)

# Each round: draw(c,x,y,t,mood), rise (px out of the bush), sound(), repeat count
CAST = {
    "cow":   dict(draw=lambda c, x, y, t, m: cow(c, x, y, 1.0, t, mood=m), base=-120, rise=170, snd=lambda: moo(), snd_gain=0.55, rep=1),
    "duck":  dict(draw=_wrap(duck, 0.9, flip=True), base=-120, rise=140, snd=lambda: quack(), snd_gain=0.5, rep=2),
    "sheep": dict(draw=_wrap(sheep, 0.95, flip=True), base=-110, rise=150, snd=lambda: baa(), snd_gain=0.5, rep=1),
    "pig":   dict(draw=_wrap(pig, 0.9, flip=True), base=-110, rise=140, snd=lambda: oink(), snd_gain=0.55, rep=3),
    "dog":   dict(draw=_wrap(dog, 0.9, flip=True), base=-120, rise=150, snd=lambda: woof(), snd_gain=0.55, rep=2),
}
TINY = {
    "frog":  dict(draw=lambda c, x, y, t, m: frog(c, x, y, 0.6, t, mood=m), snd=lambda: ribbit(), gain=0.55),
    "chick": dict(draw=lambda c, x, y, t, m: chick(c, x, y, 0.95, t, mood=m), snd=lambda: peep(), gain=0.35),
}
EPISODES = {
    "busch02": dict(kind="snow", r1="sheep", r2="pig", tiny="chick",
                    melody=[67, 72, 76, None, 74, 71, 67, None], finale=[67, 72, 76, 79, 76, 72, 74, 71], out="Wer_ist_im_Busch_2"),
    "busch03": dict(kind="day", r1="dog", r2="duck", tiny="frog",
                    melody=[74, 77, 81, None, 79, 76, 74, None], finale=[74, 77, 81, 86, 81, 77, 79, 76], out="Wer_ist_im_Busch_3"),
}

TOTAL = 22.0
BX, BY = 830, GROUND + 15
FX, HX = 220, 430
R1, R2, R3 = 0.0, 6.0, 12.4
REV1, REV2, REV3 = 3.2, 9.2, 16.2

def shake_amt(t):
    a = 0
    for s, e, k in [(R1, REV1, 1.0), (R2, REV2, 1.0), (R3 + 0.4, REV3, 2.6), (TOTAL - 0.8, TOTAL, 1.0)]:
        if s <= t < e: a = k * (0.6 + 0.4 * math.sin((t - s) * 3))
    return a

def peek(t, rev, hide):
    if t < rev or t >= hide + 0.4: return 0
    return seg(t, rev, rev + 0.25) * (1 - seg(t, hide, hide + 0.4))

def build(E):
    A1, A2, T = CAST[E["r1"]], CAST[E["r2"]], TINY[E["tiny"]]
    def draw(c, t):
        if E["kind"] in ("day", "snow"): cloud(c, 200 + t * 6, 400, 0.85); cloud(c, 820 - t * 4, 640, 0.6)
        if E["kind"] == "snow": snowflakes(c, t, 40, speed=60, alpha=0.8)
        k = peek(t, REV1, 5.4)
        if k > 0:
            A1["draw"](c, BX, BY + A1["base"] - A1["rise"] * k + hop(t, REV1, REV1 + 0.5, 1, 30), t, "surprised" if t < REV1 + 0.6 else "happy")
        if REV2 <= t < 12.0:
            if t < 10.6:
                k = peek(t, REV2, 99); A2["draw"](c, BX, BY + A2["base"] - A2["rise"] * k, t, "happy")
            else:   # trots off to the right, out of the bush
                p = seg(t, 10.6, 12.0)
                wx = lerp(BX, BX + 560, p)
                c.save(); c.translate(wx, 0); c.scale(-1, 1); c.translate(-wx, 0)      # face the way it runs
                A2["draw"](c, wx, lerp(BY + A2["base"] - A2["rise"], GROUND, min(1, p * 2.5)) - abs(math.sin(t * 14)) * 12, t, "happy2")
                c.restore()
        bush(c, BX, BY, 1.25, shake_amt(t), t)
        if t >= REV3:
            if t < REV3 + 0.6:
                p = seg(t, REV3, REV3 + 0.6); fx_, fy_ = BX, BY - 250 - math.sin(p * PI) * 160
            elif t < 18.6: fx_, fy_ = BX, BY - 260
            elif t < 19.4:
                p = seg(t, 18.6, 19.4); fx_ = lerp(BX, HX, p); fy_ = lerp(BY - 260, GROUND - 250, p) - math.sin(p * PI) * 200
            else: fx_, fy_ = HX, GROUND - 250 - hop(t, 19.6, 21.0, 3, 30)
            T["draw"](c, fx_, fy_, t, "happy2" if t >= 17.6 else "happy")
        scared = R3 + 0.4 <= t < REV3 + 0.9
        lean = 70 * seg(t, R3 + 0.4, R3 + 1.0) * (1 - seg(t, REV3 + 0.9, REV3 + 1.4))
        jump_back = hop(t, REV1, REV1 + 0.6, 1, 90); laugh = hop(t, 17.6, 19.0, 4, 30)
        shiver = 6 * math.sin(t * 55) if scared else 0
        fm = hm = "happy"
        if R1 <= t < REV1 or R2 <= t < REV2 or scared: fm = hm = "surprised"
        if REV3 + 0.9 <= t < 17.6: fm = hm = "sleepy"
        if 17.6 <= t: fm = hm = "happy2"
        if REV2 + 0.2 <= t < 12: hm = "happy2"
        fox(c, FX + lean + shiver - 40 * seg(t, REV1, REV1 + 0.3) * (1 - seg(t, REV1 + 0.8, REV1 + 1.4)), GROUND - jump_back - laugh, 0.95, t,
            mood=fm, flip=True, look=-0.8, scarf=(E["kind"] == "snow"))
        owl(c, HX - lean * 0.6 + shiver, GROUND - laugh, 0.8, t, mood=hm, flip=True, look=-0.5, flap=(0.8 if scared or laugh > 5 else 0))
        for s, e in [(R1 + 0.25, REV1), (R2 + 0.25, REV2)]: bubble_icon(c, BX, BY - 420, 1.4 * pop_scale(t, s, e), "?")
        bubble_icon(c, FX + lean, GROUND - 440, pop_scale(t, R3 + 0.5, REV3), "!"); bubble_icon(c, HX - lean * 0.6, GROUND - 350, pop_scale(t, R3 + 0.6, REV3), "!")
        for i, s in enumerate([R1 + 1.2, R1 + 1.9, R1 + 2.6, R2 + 1.2, R2 + 1.9, R2 + 2.6]):
            rv = REV1 if i < 3 else REV2
            if s <= t < rv: circle(c, BX - 60 + (i % 3) * 60, BY - 560, 16, (1, 1, 1, 0.95))
        sparkle_burst(c, BX, BY - 300, t, REV1, 0.9, 10, 160); sparkle_burst(c, BX, BY - 300, t, REV2, 0.9, 10, 160)
        if 17.6 <= t: hearts_rise(c, (FX + HX) / 2, GROUND - 450, t, 17.8, n=4, every=0.7)

    S = Sound(TOTAL)
    S.music(E["melody"], beat=0.32, style="pluck", gain=0.35, end=REV3 - 1.6)
    S.music(E["finale"], beat=0.3, style="pluck", gain=0.45, start=17.6)
    for A, r, rev in ((A1, R1, REV1), (A2, R2, REV2)):
        for k in range(A["rep"]): S.add(A["snd"](), r + 0.25 + k * 0.4, A["snd_gain"])
        S.boing(rev, 0.25); S.pop(rev, 0.25); S.add(A["snd"](), rev + 0.05, A["snd_gain"])
    for s in (R1 + 1.2, R1 + 1.9, R1 + 2.6, R2 + 1.2, R2 + 1.9, R2 + 2.6): S.add(S.tone(1000, 0.08, 40, 0.1), s, 0.2)
    for k in range(6): S.add(S.tone(180 + (k % 2) * 40, 0.07, 30, 0.3), 10.7 + k * 0.22, 0.12)   # trotting
    S.add(A2["snd"](), 10.6, A2["snd_gain"] * 0.8)
    S.add(rumble(), R3 + 0.4, 0.65); S.add(rumble(1.2), R3 + 2.0, 0.5)
    for k in range(14): S.add(S.tone(300, 0.06, 40, 0.3), R3 + 3.0 + k * 0.06 * (1 + (14 - k) * 0.04), 0.18)
    S.add(T["snd"](), REV3 + 0.2, T["gain"])
    S.add(S.tone(523, 0.5, 6, 0.1), REV3 + 1.0, 0.12)
    giggle(S, 17.6, 900, 0.18); giggle(S, 17.9, 700, 0.15)
    S.add(T["snd"](), 19.4, T["gain"] * 0.8); S.boing(19.4, 0.2)
    S.whoosh(TOTAL - 0.9, 0.8, 0.15)
    return draw, S

if __name__ == "__main__":
    name = sys.argv[1]; E = EPISODES[name]; draw, S = build(E)
    bg = make_safe_bg(E["kind"])
    if "--still" in sys.argv:
        still_safe(bg, draw, [0.6, 4, 7.5, 10.2, 11.3, 14, 16.5, 17.2, 20], f"/home/claude/shorts/out/{name}_strip.png", E["kind"], ui=True, scale=0.18)
    else:
        render_safe(TOTAL, bg, draw, S, f"/home/claude/shorts/out/week52/{E['out']}.mp4", E["kind"])
