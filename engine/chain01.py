"""Maple's chain reaction - the 'perfect Short' challenge.
Hook at frame 0 (whole machine visible), every domino plays a note, Hoot rings the bell with his head,
the tiny last domino refuses to fall (joke), dizzy Hoot knocks it over -> confetti cannon + full melody,
then a 1-second rewind back to frame 0 for a seamless loop.
"""
import sys, math, random
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *
from animals import giggle

TOTAL = 14.6; KIND = "day"; REW = 13.6
SHELF_Y = 1300; N = 8
DOM_X = [250 + i * 56 for i in range(N)]
DOM_T = [1.0 + i * 0.27 for i in range(N)]          # fall start times
DH, DW = 112, 26
RAINBOW = [(0.95, 0.30, 0.30), (1, 0.55, 0.15), (1, 0.82, 0.15), (0.35, 0.75, 0.35), (0.2, 0.65, 0.85), (0.35, 0.45, 0.95), (0.6, 0.4, 0.9), (0.92, 0.4, 0.72)]
BALL0 = (720, SHELF_Y - 26); RAMP_END = (905, 1430)
SEE_C = (790, 1478); SEE_L = 170
BELL = (590, 760)
TINY = (868, 1500); BUTTON = (935, 1500); CANNON = (985, 1500)
T_BALL = DOM_T[-1] + 0.25; T_SEE = T_BALL + 1.1; T_BELL = T_SEE + 1.0; T_STILL = T_BELL + 0.4
T_BUMP = 8.6; T_BOOM = 9.0

def dom_angle(i, t):
    """0 = standing, ~1.1 rad = leaning on the next one"""
    if t < DOM_T[i]: return 0
    p = seg(t, DOM_T[i], DOM_T[i] + 0.3)
    return p * (1.25 if i == N - 1 else 1.05)

def domino(c, x, y, ang, col, h=DH, w=DW):
    c.save(); c.translate(x + w / 2, y); c.rotate(ang)
    rrect(c, -w, -h, w, h, 5); src(c, col); c.fill_preserve(); src(c, (1, 1, 1, 0.6)); c.set_line_width(3); c.stroke()
    circle(c, -w / 2, -h * 0.3, 4, (1, 1, 1, 0.8)); circle(c, -w / 2, -h * 0.7, 4, (1, 1, 1, 0.8))
    c.restore()

def ball_pos(t):
    if t < T_BALL: return BALL0
    if t < T_BALL + 1.1:
        p = seg(t, T_BALL, T_BALL + 1.1) ** 1.6
        return lerp(BALL0[0], RAMP_END[0], p), lerp(BALL0[1], RAMP_END[1], p)
    return RAMP_END[0] + 8, RAMP_END[1] + 18

def see_angle(t):
    a0, a1 = -0.28, 0.28            # left end down -> right end down
    return lerp(a0, a1, seg(t, T_SEE, T_SEE + 0.15))

def hoot_pos(t):
    lx = SEE_C[0] - SEE_L * math.cos(see_angle(t)) + 10; ly = SEE_C[1] - SEE_L * math.sin(-see_angle(t)) - 12
    if t < T_SEE: return lx, SEE_C[1] + SEE_L * math.sin(0.28) - 10, 0
    if t < T_BELL:     # launched straight up to the bell
        p = seg(t, T_SEE, T_BELL); return lerp(lx, BELL[0], p), lerp(SEE_C[1] - 60, BELL[1] + 190, 1 - (1 - p) ** 2), 1
    if t < T_BUMP - 0.6:   # dizzy hovering
        p = seg(t, T_BELL, T_BUMP - 0.6)
        return BELL[0] + 120 * p + 30 * math.sin(t * 5), BELL[1] + 220 + 330 * p + 20 * math.sin(t * 7), 2
    if t < T_BUMP:        # bumps into the tiny domino
        p = seg(t, T_BUMP - 0.6, T_BUMP); return lerp(BELL[0] + 120, TINY[0] - 40, p), lerp(BELL[1] + 550, TINY[1] - 10, p), 2
    p = seg(t, T_BUMP, T_BUMP + 0.6); return lerp(TINY[0] - 40, 700, p), TINY[1] + 0 - hop(t, T_BOOM + 0.4, T_BOOM + 3.0, 4, 40), 3

CONF = None
def confetti(c, t):
    global CONF
    if CONF is None:
        r_ = random.Random(4); CONF = []
        for i in range(140):
            a = math.radians(r_.uniform(100, 165)); v = r_.uniform(900, 1700)
            CONF.append((v * math.cos(a), -v * math.sin(a), r_.uniform(0, 6.3), r_.uniform(-8, 8), RAINBOW[i % 8], r_.uniform(10, 20)))
    dt = t - T_BOOM
    if dt < 0: return
    for (vx, vy, rot, vr, col, sz) in CONF:
        x = CANNON[0] - 20 + vx * dt * (1 - 0.35 * min(dt, 2)); y = CANNON[1] - 80 + vy * dt + 900 * dt * dt * 0.55
        if y > H + 50: continue
        c.save(); c.translate(x, min(y, GROUND + 40 + (abs(vx) % 90))); c.rotate(rot + vr * dt); src(c, col); c.rectangle(-sz / 2, -sz / 4, sz, sz / 2); c.fill(); c.restore()

def draw_scene(c, t):
    cloud(c, 200 + t * 6, 380, 0.85); cloud(c, 840 - t * 4, 600, 0.6)
    # bell on a hook from the top
    src(c, (0.45, 0.32, 0.2)); c.set_line_width(10); c.move_to(BELL[0], 300); c.line_to(BELL[0], BELL[1] - 60); c.stroke()
    swing = 0.35 * math.sin((t - T_BELL) * 10) * math.exp(-(t - T_BELL) * 1.5) if t >= T_BELL else 0
    c.save(); c.translate(BELL[0], BELL[1] - 60); c.rotate(swing)
    src(c, (1, 0.78, 0.2)); c.move_to(-70, 140); c.curve_to(-70, 20, -45, 0, 0, 0); c.curve_to(45, 0, 70, 20, 70, 140); c.close_path(); c.fill()
    rrect(c, -82, 130, 164, 22, 10); c.fill(); circle(c, 0, 160, 16, (0.85, 0.6, 0.1)); circle(c, -25, 50, 12, (1, 1, 1, 0.5))
    c.restore()
    if T_BELL <= t < T_BELL + 0.8:
        for k in range(3):
            ph = (t - T_BELL) / 0.8; src(c, (1, 0.9, 0.3, 1 - ph)); c.set_line_width(6)
            c.arc(BELL[0], BELL[1] + 40, 110 + k * 40 + ph * 80, -0.6, 0.6); c.stroke(); c.arc(BELL[0], BELL[1] + 40, 110 + k * 40 + ph * 80, PI - 0.6, PI + 0.6); c.stroke()
    # shelf + ramp
    src(c, (0.62, 0.42, 0.25)); rrect(c, 200, SHELF_Y, 560, 26, 8); c.fill()
    for lx in (230, 700): c.rectangle(lx, SHELF_Y + 26, 18, GROUND - SHELF_Y - 26); c.fill()
    src(c, (0.70, 0.50, 0.30)); c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(BALL0[0] + 20, SHELF_Y + 5); c.line_to(RAMP_END[0] + 30, RAMP_END[1] + 40); c.stroke()
    # dominoes
    for i in range(N): domino(c, DOM_X[i], SHELF_Y, dom_angle(i, t), RAINBOW[i])
    # ball
    bx, by = ball_pos(t); rot = (bx - BALL0[0]) / 26
    c.save(); c.translate(bx, by); c.rotate(rot); circle(c, 0, 0, 26, (0.9, 0.2, 0.25)); src(c, (1, 1, 1)); c.set_line_width(5); c.arc(0, 0, 17, 0.3, 1.8); c.stroke(); c.restore()
    # seesaw
    src(c, (0.55, 0.55, 0.62)); c.move_to(SEE_C[0] - 40, GROUND + 10); c.line_to(SEE_C[0], SEE_C[1]); c.line_to(SEE_C[0] + 40, GROUND + 10); c.close_path(); c.fill()
    c.save(); c.translate(*SEE_C); c.rotate(see_angle(t)); src(c, (0.30, 0.60, 0.90)); rrect(c, -SEE_L - 20, -12, 2 * SEE_L + 40, 22, 10); c.fill(); c.restore()
    # tiny domino, red button, confetti cannon
    tang = 0 if t < T_BUMP else seg(t, T_BUMP, T_BUMP + 0.35) * 1.2
    if T_STILL <= t < T_BUMP: tang = 0.06 * math.sin(t * 9) * (t > 7.2)   # it wobbles ... but doesn't fall
    domino(c, TINY[0], TINY[1], tang, (0.95, 0.85, 0.2), h=56, w=16)
    press = 6 if t >= T_BUMP + 0.3 else 0
    src(c, (0.4, 0.4, 0.45)); rrect(c, BUTTON[0] - 34, BUTTON[1] - 22, 68, 22, 6); c.fill(); circle(c, BUTTON[0], BUTTON[1] - 22 + press, 24, (0.92, 0.2, 0.25))
    c.save(); c.translate(*CANNON); c.rotate(-0.9 - (0.15 * math.sin((t - T_BOOM) * 30) * math.exp(-(t - T_BOOM) * 4) if t >= T_BOOM else 0))
    src(c, (0.3, 0.35, 0.75)); rrect(c, -30, -150, 60, 150, 14); c.fill(); src(c, (1, 0.85, 0.2)); c.rectangle(-30, -120, 60, 14); c.fill(); c.rectangle(-30, -60, 60, 14); c.fill()
    c.restore()
    # Maple: hops and taps the first domino, then watches
    tap = hop(t, 0.55, 1.05, 1, 70)
    fm = "happy"
    if t < 0.55: fm = "happy"
    elif t < T_STILL: fm = "surprised" if T_BELL <= t < T_BELL + 0.7 else "happy"
    elif t < T_BUMP: fm = "sleepy"               # deadpan: the tiny domino just stands there
    elif t < T_BOOM + 0.2: fm = "surprised"
    else: fm = "happy2"
    clap = hop(t, T_BOOM + 0.3, T_BOOM + 3.0, 5, 45)
    fox(c, 150 + 30 * seg(t, 0.55, 0.8) * (1 - seg(t, 0.9, 1.3)), GROUND - tap - clap, 0.82, t, mood=fm, flip=True, look=-0.8 if t > 1 else -0.2)
    bubble_icon(c, 165, GROUND - 400, pop_scale(t, 0.0, 0.55) if t < 0.55 else 0, "!")
    if T_STILL + 0.5 <= t < T_BUMP: bubble_icon(c, 165, GROUND - 400, pop_scale(t, T_STILL + 0.5, T_BUMP), "?")
    # Hoot
    hx, hy, st = hoot_pos(t)
    hm = {0: "happy", 1: "surprised", 2: "sleepy", 3: "happy2"}[st]
    flap = 0.5 + 0.5 * math.sin(t * 24) if st in (1, 2) else (0.6 if hop(t, T_BOOM + 0.4, T_BOOM + 3, 4, 40) > 5 else 0)
    owl(c, hx, hy, 0.62, t, mood=hm, flap=flap, flip=True, blink=(True if st == 2 else None))
    if st == 2:
        for k in range(3):
            a = t * 5 + k * 2 * PI / 3; star(c, hx + 70 * math.cos(a), hy - 160 + 18 * math.sin(a), 14, t, face=False, glow=0.3)
    # climax
    confetti(c, t)
    if t >= T_BOOM:
        sparkle_burst(c, 540, 900, t, T_BOOM + 0.1, 1.4, 14, 330); sparkle_burst(c, 300, 760, t, T_BOOM + 0.6, 1.2, 10, 200)
        sparkle_burst(c, 780, 700, t, T_BOOM + 1.1, 1.2, 10, 220)
        hearts_rise(c, 420, GROUND - 420, t, T_BOOM + 1.0, n=4, every=0.6)

def cam(c, t):
    c.save(); c.translate(540, 967); c.scale(1.21, 1.21); c.translate(-565, -1060); draw_scene(c, t); c.restore()

def draw(c, t):
    if t < REW: cam(c, t); return
    p = seg(t, REW, TOTAL); tr = (REW - 0.01) * (1 - p) ** 1.4      # fast rewind to frame 0
    cam(c, tr)
    for k in range(6):   # 'tape rewind' lines
        y = (k * 330 + t * 4000) % 1900
        c.set_source_rgba(1, 1, 1, 0.25 * (1 - p)); c.rectangle(-300, y, 1700, 8); c.fill()

S = Sound(TOTAL)
SCALE = [60, 62, 64, 65, 67, 69, 71, 72]
for i in range(N):
    f = 440 * 2 ** ((SCALE[i] + 12 - 69) / 12)
    S.add(S.pluck(f, 0.9), DOM_T[i] + 0.25, 0.5); S.add(S.tone(f, 0.6, 5, 0.1), DOM_T[i] + 0.25, 0.12)
S.add(S.tone(1800, 0.06, 50), 0.8, 0.2)                                   # the tap
for k in range(10): S.add(S.tone(300 + k * 30, 0.08, 30, 0.3), T_BALL + k * 0.1, 0.06)   # rolling
S.boing(T_SEE, 0.35); S.whoosh(T_SEE, 1.0, 0.3)
for k in range(3): S.add(S.tone(1046 * (1 + k * 0.003), 2.5, 1.4, 0.4), T_BELL, 0.25)   # DING
for k in range(6): S.add(S.tone(1568 + 250 * (k % 2), 0.2, 8), T_BELL + 0.6 + k * 0.4, 0.06)  # dizzy
S.add(S.tone(110, 0.25, 12, 0.2), 7.4, 0.12); S.add(S.tone(104, 0.25, 12, 0.2), 7.9, 0.12)  # wobble ... nothing
S.boing(T_BUMP, 0.2); S.add(S.tone(1800, 0.05, 50), T_BUMP + 0.35, 0.25)
x = np.arange(int(SR * 0.8)) / SR; nz = np.random.default_rng(2).normal(0, 1, len(x))
S.add((nz * np.exp(-x * 7) + 0.9 * np.sin(2 * PI * (80 - 40 * x) * x) * np.exp(-x * 5)).astype(np.float32), T_BOOM, 0.55)   # BOOM
melody = [72, 76, 79, 84, 79, 81, 79, 76, 77, 79, 84, None]
for k, m in enumerate(melody):
    if m: S.add(S.pluck(440 * 2 ** ((m - 69) / 12), 0.9), T_BOOM + 0.2 + k * 0.25, 0.45)
for k in range(4):
    for st in (0, 4, 7):
        S.add(S.tone(440 * 2 ** ((60 + st - 69) / 12), 1.2, 2.2, 0.1), T_BOOM + 0.2 + k * 1.0, 0.08)
giggle(S, T_BOOM + 0.5, 1100, 0.14)
xr = np.arange(int(SR * 1.0)) / SR; S.add((np.sin(2 * PI * np.cumsum(900 - 700 * xr) / SR) * 0.5 * np.minimum(1, xr * 8)).astype(np.float32), REW, 0.18)

if __name__ == "__main__":
    bg = make_safe_bg(KIND, flowers=True)
    if "--still" in sys.argv:
        still_safe(bg, draw, [0.0, 1.8, 3.8, 4.9, 5.4, 7.6, 8.7, 9.6, 11.5, 14.0], "/home/claude/shorts/out/chain_strip.png", KIND, scale=0.17)
    else:
        render_safe(TOTAL, bg, draw, S, "/home/claude/shorts/out/Maple_Kettenreaktion.mp4", KIND)
