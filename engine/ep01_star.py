"""Episode 1: Maple and the little star (port of the first Short to the engine)."""
import sys, math
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *

TOTAL = 40.0; KIND = "night"
bg = make_bg(KIND)
FOX0 = (560, 1500); HILL = (330, 1205); STAR_END = (720, 640)

def fox_pos(t):
    if t < 20: return FOX0
    if t < 24.5:
        p = ease((t - 20) / 4.5); h = abs(math.sin((t - 20) * 7)) * 35 * (1 - p * 0.3)
        return (lerp(FOX0[0], HILL[0], p), lerp(FOX0[1], HILL[1], p) - h)
    if t < 25.3: return (HILL[0], HILL[1] - math.sin((t - 24.5) / 0.8 * PI) * 60)
    return HILL

def star_state(t):
    if t < 4: return None
    if t < 8.5: return (880, 1470), 34, ease((t - 4) / 1.2) * 0.8, False
    if t < 20:
        b = abs(math.sin(t * 3)) * 25 if t < 12.5 else 0
        return (880, 1440 - b), 46, 1.0, True
    if t < 24.5:
        fx, fy = fox_pos(t); return (fx + 95, fy - 150), 46, 1.0, True
    if t < 28.5:
        p = ease((t - 24.5) / 4.0); sx, sy = HILL[0] + 95, HILL[1] - 150
        return (lerp(sx, 560, p), lerp(sy, 950, p) - math.sin(p * PI) * 120), 46, 1.0, True
    if t < 32:
        p = ease((t - 28.5) / 3.5)
        return (lerp(560, STAR_END[0], p), lerp(950, STAR_END[1], p)), lerp(46, 60, p), 1.0 + p * 0.4, True
    return STAR_END, 60 + 4 * math.sin(t * 4), 1.4 + 0.3 * math.sin(t * 5), True

def night_sky(cc):
    cc.set_source_rgb(0.16, 0.18, 0.42); cc.paint()
    circle(cc, 30, -30, 20, (1, 0.96, 0.78)); circle(cc, 40, -38, 17, (0.16, 0.18, 0.42))
    for (sx, sy) in [(-40, -60), (-10, -10), (-45, 0), (20, -20), (45, 5)]: circle(cc, sx, sy - 20, 4, (1, 1, 0.85))

def draw(c, t):
    fx, fy = fox_pos(t); st = star_state(t)
    look = 0.8 if (st and t < 20) else (0.6 if t >= 28.5 else 0)
    if 16.7 <= t < 19.8: look = 0
    mood = "happy2" if t >= 33 else "happy"
    fl = t < 20
    fox(c, fx, fy, 1.15, t, look=(-look if fl else look), mood=mood, flip=fl)
    if st:
        (sx, sy), r, glow, face = st
        star(c, sx, sy, r, t, face=face, glow=glow, sad=(12.5 <= t < 16.7))
    bubble_icon(c, fx, fy - 470, pop_scale(t, 4.3, 6.0), "!")
    if st: thought(c, st[0][0] - 40, st[0][1] - 230, pop_scale(t, 13.0, 16.6), night_sky, t)
    bubble_icon(c, fx, fy - 500, pop_scale(t, 16.7, 19.8), "bulb", t)
    if 28.5 <= t < 33 and st:
        for k in range(10):
            s2 = star_state(max(28.5, t - k * 0.07))
            if s2: circle(c, s2[0][0] + 6 * math.sin(k * 2.1), s2[0][1] + 20, 9 - k * 0.6, (1, 0.95, 0.6, (1 - k / 10) * 0.8))
    hearts_rise(c, fx, fy - 420, t, 33, n=5, every=0.9)

S = Sound(TOTAL)
S.music([72, 76, 79, 76, 74, 77, 81, 77, 72, 76, 79, 84, 79, 76, 74, 72], beat=0.5)
S.pop(4.3); S.chime(4.35, 1318, 5)
for k in range(5): S.add(S.tone(1568 + 200 * (k % 2), 0.4, 9), 8.6 + k * 0.6, 0.12)
S.sad(13.0); S.ding(16.7)
for k in range(10): S.boing(20.05 + k * 0.449, 0.18)
S.boing(24.55, 0.25); S.whoosh(24.9, 1.1); S.rise(28.5); S.chime(32.0, 1046, 6, 0.09, 0.2)
for k in range(5): S.add(S.tone(1318, 0.5, 7), 33.4 + k * 0.9, 0.08)
