"""Fips and the fly - a frog tries to catch a fly at the pond; tongue knot, big splash, they become friends."""
import sys, math
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *
from animals import *

TOTAL = 23.0; KIND = "day"
PAD = (520, 1600)           # frog's lily pad (world units)
MOUTH = lambda fx, fy, s: (fx + 0 * s, fy - 82 * s)

def fly_pos(t):
    if t < 3.0: return 520 + 220 * math.sin(t * 2.3), 1180 + 90 * math.sin(t * 4.1)
    if t < 3.5: return 520 + 220 * math.sin(3.0 * 2.3) + (t - 3.0) * 600, 1180 + 90 * math.sin(3.0 * 4.1) - (t - 3.0) * 300   # dodge
    if t < 6.5: return 600 + 200 * math.sin(t * 2.6 + 1), 1150 + 80 * math.sin(t * 3.7)
    if t < 10.5: return 600 + 200 * math.sin(t * 2.6 + 1) * (1 - seg(t, 9.5, 10.5)) + 220 * seg(t, 9.5, 10.5), 1150 + 80 * math.sin(t * 3.7) * (1 - seg(t, 9.5, 10.5)) + 360 * seg(t, 9.5, 10.5)
    if t < 13.2: return 820, 1510 + 6 * math.sin(t * 9)          # sits on the flower pad, teasing
    if t < 14.0: return lerp(820, 700, seg(t, 13.2, 14.0)), lerp(1510, 1080, seg(t, 13.2, 14.0))  # escapes upward
    if t < 16.8: return 700 + 60 * math.sin(t * 3), 1080 + 40 * math.sin(t * 5)
    if t < 17.6: p = seg(t, 16.8, 17.6); return lerp(700, PAD[0] + 5, p), lerp(1080, PAD[1] - 330, p)   # lands on the pad hat
    return PAD[0] + 5 + 4 * math.sin(t * 6), PAD[1] - 330

def frog_state(t):
    """returns x, y, mood, extra"""
    x, y = PAD; mood = "happy"
    if 13.6 <= t < 14.6:   # big jump towards the fly ... into the pond
        p = seg(t, 13.6, 14.6); x = lerp(PAD[0], 760, p); y = PAD[1] - 30 - math.sin(p * PI) * 420 + p * 140
        mood = "surprised"
    elif 14.6 <= t < 15.6: x, y = 760, 1760   # under water
    elif 15.6 <= t < 16.6: p = seg(t, 15.6, 16.6); x = lerp(760, PAD[0], p); y = lerp(1640, PAD[1] - 30, p) - math.sin(p * PI) * 120
    else: y = PAD[1] - 30
    return x, y, mood

def draw(c, t):
    cloud(c, 200 + t * 5, 400, 0.85); cloud(c, 820 - t * 4, 640, 0.6)
    # ripples
    for k in range(3):
        ph = (t * 0.5 + k / 3) % 1
        c.set_source_rgba(1, 1, 1, 0.35 * (1 - ph)); c.set_line_width(4); c.save(); c.translate(PAD[0], PAD[1] + 10); c.scale(1, 0.25)
        c.arc(0, 0, 120 + ph * 160, 0, 2 * PI); c.restore(); c.stroke()
    lily_pad(c, 220, 1700, 0.8); lily_pad(c, 840, 1540, 0.75, flower=True)
    fx, fy, mood = frog_state(t)
    if not (14.6 <= t < 15.6): lily_pad(c, *PAD, 1.7)
    # moods
    if 3.0 <= t < 4.2: mood = "surprised"
    if 4.2 <= t < 6.0: mood = "sad"
    if 7.6 <= t < 10.0: mood = "sleepy"             # dizzy after the tongue knot
    if 10.5 <= t < 13.2: mood = "angry"
    if t >= 17.6: mood = "happy2"
    look = 0.0
    s = 1.6
    if not (14.6 <= t < 15.6):
        # tongue shots
        mx, my = fx, fy - 82 * s
        if 2.4 <= t < 3.2:     # shot 1 misses
            p = math.sin(seg(t, 2.4, 3.2) * PI); tx, ty = fly_pos(2.75)
            tongue(c, mx, my, lerp(mx, tx, p), lerp(my, ty + 40, p))
        if 6.2 <= t < 7.6:     # shot 2: the tongue loops around his own head
            p = seg(t, 6.2, 7.6); ang = p * 2 * PI * 1.2
            pts = [(mx + 150 * s * math.sin(a), my - 60 * s - 110 * s * (1 - math.cos(a)) / 2) for a in np.linspace(0, ang, 24)]
            src(c, (0.95, 0.45, 0.55)); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(mx, my)
            for (px, py) in pts: c.line_to(px, py)
            c.stroke()
        frog(c, fx, fy, s, t, mood=mood, blink=(True if 7.6 <= t < 10 else None))
        if 7.6 <= t < 10.0:   # dizzy stars circling
            for k in range(3):
                a = t * 4 + k * 2 * PI / 3; star(c, fx + 90 * s * math.cos(a), fy - 200 * s + 25 * math.sin(a), 22, t, face=False, glow=0.3)
        if t >= 16.0: lily_pad(c, fx, fy - 165 * s, 0.7)          # lily pad hat
    else:
        for k in range(5):   # bubbles where he sank
            ph = (t * 1.5 + k * 0.2) % 1; circle(c, 760 + 20 * math.sin(k * 3), 1700 - ph * 60, 8 - 4 * ph, (1, 1, 1, 0.7 * (1 - ph)))
    # splash
    if 14.6 <= t < 15.6:
        p = seg(t, 14.6, 15.6)
        for k in range(14):
            a = PI + k * PI / 13; d = 240 * p
            circle(c, 760 + d * math.cos(a) * 1.3, 1690 + d * math.sin(a) * 1.4 + 300 * p * p, 16 * (1 - p) + 3, (0.75, 0.9, 1, 1 - p))
        c.set_source_rgba(1, 1, 1, 0.7 * (1 - p)); c.set_line_width(8); c.save(); c.translate(760, 1700); c.scale(1, 0.25); c.arc(0, 0, 80 + p * 300, 0, 2 * PI); c.restore(); c.stroke()
    # the fly
    if not (2.4 <= t < 3.0 and False):
        x, y = fly_pos(t); fly(c, x, y, 2.4, t)
        if 10.5 <= t < 13.2: bubble_icon(c, x + 10, y - 90, 0.6 * pop_scale(t, 10.6, 13.0), "!")
    bubble_icon(c, PAD[0], PAD[1] - 420, pop_scale(t, 0.15, 2.3), "!")
    if 10.5 <= t < 13.2: bubble_icon(c, fx + 120, fy - 380, pop_scale(t, 10.8, 13.2), "angry")
    if t >= 17.8: hearts_rise(c, PAD[0], PAD[1] - 420, t, 17.9, n=4, every=0.7)

S = Sound(TOTAL)
S.music([67, 71, 74, None, 72, 76, 74, None], beat=0.33, style="pluck", gain=0.35, end=13.4)
S.music([72, 76, 79, 84, 79, 76, 77, 74], beat=0.3, style="pluck", gain=0.45, start=17.6)
S.add(buzz(13.5), 0.0, 0.10); S.add(buzz(5.2), 17.0, 0.06)
S.pop(0.15, 0.3)
S.whoosh(2.4, 0.4, 0.25); S.add(S.tone(180, 0.3, 8, 0.4), 2.9, 0.2); S.sad(4.2, 0.12)
S.whoosh(6.2, 1.2, 0.25); S.boing(7.5, 0.3)
for k in range(6): S.add(S.tone(1568 + 300 * (k % 2), 0.2, 8), 7.7 + k * 0.35, 0.08)          # dizzy twinkles
S.add(ribbit(0.3), 10.8, 0.35); S.add(ribbit(0.3), 11.3, 0.35)
S.add(ribbit(0.5), 13.5, 0.4); S.whoosh(13.6, 1.0, 0.3)
S.add(splash(), 14.6, 0.7)
for k in range(5): S.add(S.tone(500 + k * 60, 0.1, 30, 0.2), 14.9 + k * 0.15, 0.1)            # bubbles
S.boing(15.6, 0.25); S.add(ribbit(0.4), 16.6, 0.35)
giggle(S, 17.7, 1200, 0.16); giggle(S, 18.0, 800, 0.16)

if __name__ == "__main__":
    bg = make_safe_bg(KIND)
    pond = make_pond_bg()
    # rebuild the safe background with the pond world
    bs = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cc = cairo.Context(bs)
    src(cc, SKY["day"][0][1]); cc.paint()
    cc.save(); cc.translate(SAFE_X, SAFE_Y); cc.scale(SAFE_S, SAFE_S); cc.set_source_surface(pond, WXL, 0); cc.paint(); cc.restore()
    yb = SAFE_Y + H * SAFE_S - 2; src(cc, LAND["day"][2]); cc.rectangle(0, yb, W, H - yb); cc.fill()
    if "--still" in sys.argv:
        still_safe(bs, draw, [0.5, 2.8, 5, 7.2, 8.5, 11.5, 14.2, 15, 16.4, 19], "/home/claude/shorts/out/frog01_strip.png", KIND, scale=0.17)
    else:
        render_safe(TOTAL, bs, draw, S, "/home/claude/shorts/out/Fips_und_die_Fliege_Probe.mp4", KIND)
