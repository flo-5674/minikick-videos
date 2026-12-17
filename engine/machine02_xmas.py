"""Machine #2 - the Christmas machine: same satisfying chain reaction (marble run -> spiral -> musical dominoes
playing Jingle Bells (traditional, public domain) -> seesaw), but this time the seesaw launches the little star
onto the top of the Christmas tree, and the lights come on. Wordless, ~17 s, seamless loop."""
import sys, math
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *

TOTAL = 17.0
MR = 26                                   # marble radius
WOOD, WOOD_D = (0.86, 0.64, 0.40), (0.66, 0.45, 0.26)
RAMPS = []                                # (x0, y0, x1, y1)
for i in range(4):
    y0 = 560 + i * 270
    RAMPS.append((150, y0, 930, y0 + 95) if i % 2 == 0 else (940, y0, 170, y0 + 95))
FUNNEL = (430, 1720)
PLAT_Y = 2110
DOM_X0, DOM_DX, DOM_N = 540, 36, 12
DOM_T0, DOM_DT = 7.85, 0.18
SEE = (560, 2640)                         # seesaw pivot
HOOT = (215, 3030)
COOKIE0 = (350, 2680)
TREE_X = HOOT[0] - 40
TREE_TOP = (TREE_X, HOOT[1] - 650)
OWL_X = 900

def ramp_y(r, x):
    x0, y0, x1, y1 = r; return lerp(y0, y1, (x - x0) / (x1 - x0))

# ---------------------------------------------------------------- motion
def marble(t):
    if t < 0.35: return 230, ramp_y(RAMPS[0], 230) - MR
    for i, r in enumerate(RAMPS):
        s = 0.4 + i * 1.25
        if t < s + 1.0:
            p = clamp((t - s) / 1.0) ** 1.35
            xs = 230 if i == 0 else r[0] + (40 if r[0] < r[2] else -40)
            x = lerp(xs, r[2], p); return x, ramp_y(r, x) - MR
        if t < s + 1.25:
            p = (t - s - 1.0) / 0.25
            nx = RAMPS[i + 1][0] + (40 if RAMPS[i + 1][0] < RAMPS[i + 1][2] else -40) if i < 3 else 300
            ny = (ramp_y(RAMPS[i + 1], nx) - MR) if i < 3 else 1610
            dx = 30 if r[2] > r[0] else -30
            return lerp(r[2] + dx * 0.3, nx, p), lerp(r[3] - MR, ny, p * p)
    if t < 7.25:   # spiral in the funnel
        p = seg(t, 5.4, 7.25); a = PI + p * 2 * PI * 3.2; rad = lerp(150, 18, p)
        return FUNNEL[0] + rad * math.cos(a), FUNNEL[1] - 70 + p * 110 + rad * 0.3 * math.sin(a)
    if t < 7.55:
        p = (t - 7.25) / 0.3; return lerp(FUNNEL[0], 450, p), lerp(FUNNEL[1] + 40, PLAT_Y - MR, p * p)
    if t < DOM_T0:
        p = (t - 7.55) / (DOM_T0 - 7.55); return lerp(450, DOM_X0 - 30, p), PLAT_Y - MR
    return DOM_X0 - 30, PLAT_Y - MR

def domino_angle(k, t):
    t0 = DOM_T0 + k * DOM_DT
    return 0 if t < t0 else min(1.22, (t - t0) / 0.22 * 1.22)

BALL2_T = DOM_T0 + (DOM_N - 1) * DOM_DT + 0.15
def ball2(t):
    x0 = DOM_X0 + DOM_N * DOM_DX + 25
    if t < BALL2_T: return x0, PLAT_Y - 22
    if t < BALL2_T + 0.3: p = (t - BALL2_T) / 0.3; return lerp(x0, 1010, p), PLAT_Y - 22
    if t < BALL2_T + 1.0:   # down the chute to the raised end of the seesaw
        p = seg(t, BALL2_T + 0.3, BALL2_T + 1.0); return lerp(1010, SEE[0] + 200, p), lerp(PLAT_Y - 22, SEE[1] - 110, p ** 1.6)
    k = seg(t, BALL2_T + 1.0, BALL2_T + 1.15); return SEE[0] + lerp(200, 191, k), SEE[1] - 110 + 130 * k   # rides the plank down

SEE_T = BALL2_T + 1.0
def seesaw_angle(t):
    return lerp(-0.3, 0.3, seg(t, SEE_T, SEE_T + 0.15))   # left end down -> left end up

COOKIE_T = SEE_T + 0.12
CATCH_T = COOKIE_T + 1.15
def cookie(t):
    if t < COOKIE_T: return COOKIE0[0], COOKIE0[1] - 8, 0
    if t < CATCH_T:
        p = (t - COOKIE_T) / (CATCH_T - COOKIE_T)
        x = lerp(COOKIE0[0], TREE_TOP[0], p); y = lerp(COOKIE0[1], TREE_TOP[1], p) - math.sin(p * PI) * 420
        return x, y, p * 4 * PI
    return None

def focus_y(t):
    if t < 7.4: return marble(t)[1]
    if t < BALL2_T: return PLAT_Y
    if t < SEE_T: return ball2(t)[1]
    if t < CATCH_T: c = cookie(t); return c[1] if c else HOOT[1] - 400
    return HOOT[1] - 420

ZOOM_T, BACK_T = CATCH_T + 1.6, TOTAL - 1.0
def camera(t):
    if t >= BACK_T:   # fast swoop back to the top: the loop point
        p = ease((t - BACK_T) / 1.0); return lerp(1800, 760, p), lerp(0.53, 1.0, p)
    ys = [clamp(focus_y(max(0, t - k * 0.08)), 760, 2780) for k in range(7)]
    cy, z = sum(ys) / len(ys), 1.0
    if t >= ZOOM_T:
        p = ease((t - ZOOM_T) / 1.6); cy, z = lerp(cy, 1800, p), lerp(1.0, 0.53, p)
    return cy, z

# ---------------------------------------------------------------- drawing
def plank(c, x0, y0, x1, y1, th=22):
    a = math.atan2(y1 - y0, x1 - x0); L = math.hypot(x1 - x0, y1 - y0)
    c.save(); c.translate(x0, y0); c.rotate(a)
    src(c, WOOD_D); rrect(c, 0, 0, L, th, 8); c.fill(); src(c, WOOD); rrect(c, 0, 0, L, th - 6, 8); c.fill()
    c.set_source_rgba(1, 1, 1, 0.18); c.rectangle(6, 3, L - 12, 4); c.fill()
    c.restore()

def shiny_ball(c, x, y, r, base):
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r)
    g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(0.25, *base); g.add_color_stop_rgb(1, *(v * 0.55 for v in base))
    c.set_source(g); c.arc(x, y, r, 0, 2 * PI); c.fill()

def cookie_draw(c, x, y, rot, r=34):
    c.save(); c.translate(x, y); c.rotate(rot)
    circle(c, 0, 0, r, (0.80, 0.58, 0.32)); circle(c, 0, 0, r * 0.86, (0.88, 0.66, 0.38))
    for dx, dy in [(-12, -10), (10, -14), (14, 8), (-8, 12), (0, 0)]: circle(c, dx * r / 34, dy * r / 34, 4.5 * r / 34, (0.35, 0.20, 0.10))
    c.restore()

LIGHTS = [(-110, -110), (90, -140), (-45, -200), (55, -255), (-80, -290), (15, -340), (70, -380), (-50, -420), (30, -470), (-20, -530)]
LIGHT_COLS = [(1, 0.3, 0.3), (1, 0.85, 0.2), (0.35, 0.65, 1), (1, 0.5, 0.8), (0.5, 0.9, 0.4)]
def xmas_tree(c, x, y, t, lit=0.0):
    src(c, (0.50, 0.33, 0.20)); c.rectangle(x - 30, y - 70, 60, 70); c.fill()
    for (yb, w, h) in [(-60, 175, 230), (-220, 140, 210), (-370, 105, 200), (-500, 72, 160)]:
        src(c, (0.18, 0.55, 0.32)); c.move_to(x - w, y + yb); c.line_to(x, y + yb - h); c.line_to(x + w, y + yb); c.close_path(); c.fill()
        src(c, (0.95, 0.97, 1.0)); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(x - w + 20, y + yb - 6); c.line_to(x + w - 20, y + yb - 6); c.stroke()
    for i, (dx, dy) in enumerate(LIGHTS):
        col = LIGHT_COLS[i % 5]
        if lit > 0:
            tw = 0.6 + 0.4 * math.sin(t * 6 + i * 1.7)
            circle(c, x + dx, y + dy, 26 * lit, col + (0.25 * tw * lit,))
            circle(c, x + dx, y + dy, 11, tuple(lerp(0.55, v, lit) for v in col))
        else: circle(c, x + dx, y + dy, 11, (0.55, 0.55, 0.6))

DOM_COLS = [(0.95, 0.35, 0.35), (1, 0.6, 0.2), (1, 0.82, 0.2), (0.4, 0.78, 0.4), (0.3, 0.65, 0.95), (0.55, 0.45, 0.95)] * 2

def world(c, t):
    # top shelf, lever and Maple
    plank(c, 40, 600, 250, 600, 26)
    pull = 1 if (t < 0.35 or t >= TOTAL - 0.45) else 0
    src(c, (0.5, 0.5, 0.55)); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
    ang = -0.6 if pull else 0.5; c.move_to(205, 600); c.line_to(205 + 90 * math.sin(ang), 600 - 90 * math.cos(ang)); c.stroke()
    circle(c, 205 + 90 * math.sin(ang), 600 - 90 * math.cos(ang), 16, (0.95, 0.3, 0.3))
    fox(c, 110, 600, 0.55, t, mood=("happy2" if t > CATCH_T + 0.5 else ("surprised" if t < 0.6 else "happy")), look=0.6)
    # ramps with supports
    for (x0, y0, x1, y1) in RAMPS:
        for xs in (x0, x1):
            src(c, WOOD_D); c.rectangle(xs - 7, ramp_y((x0, y0, x1, y1), xs) + 10, 14, 120); c.fill()
        plank(c, x0, y0, x1, y1)
        # little end stopper
        src(c, (0.95, 0.35, 0.35)); circle(c, x1 + (10 if x1 > x0 else -10), y1 - 6, 10, (0.95, 0.35, 0.35))
    # funnel (back half)
    fx, fy = FUNNEL
    src(c, (0.55, 0.75, 0.95)); c.move_to(fx - 190, fy - 90); c.line_to(fx - 30, fy + 70); c.line_to(fx + 30, fy + 70); c.line_to(fx + 190, fy - 90); c.close_path(); c.fill()
    src(c, (0.40, 0.62, 0.88)); ellipse(c, fx, fy - 90, 190, 40); c.fill()
    # platform + dominoes
    plank(c, 400, PLAT_Y, 1030, PLAT_Y, 26)
    for k in range(DOM_N):
        x = DOM_X0 + k * DOM_DX; a = domino_angle(k, t)
        c.save(); c.translate(x + 11, PLAT_Y); c.rotate(a); src(c, DOM_COLS[k]); rrect(c, -22, -125, 22, 125, 5); c.fill()
        circle(c, -11, -100, 4, (1, 1, 1, 0.8)); circle(c, -11, -40, 4, (1, 1, 1, 0.8)); c.restore()
        if 0 < a < 1.22 and a > 1.0: circle(c, x + 20, PLAT_Y - 60, 26, (1, 1, 1, 0.25))
    # chute to the seesaw
    plank(c, 1010, PLAT_Y + 30, SEE[0] + 230, SEE[1] - 120, 20)
    # seesaw
    src(c, (0.6, 0.6, 0.65)); c.move_to(SEE[0] - 45, SEE[1] + 70); c.line_to(SEE[0], SEE[1]); c.line_to(SEE[0] + 45, SEE[1] + 70); c.close_path(); c.fill()
    c.save(); c.translate(*SEE); c.rotate(seesaw_angle(t)); plank(c, -260, -14, 260, -14, 26); c.restore()
    # snowy ground, Christmas tree, Hoot watching
    src(c, (0.95, 0.97, 1.0)); c.rectangle(-1200, HOOT[1] - 10, 3500, 2500); c.fill()
    for k in range(-30, 75):
        gx = -150 + k * 36; src(c, (0.78, 0.86, 0.96)); c.set_line_width(5); c.move_to(gx, HOOT[1] + 4); c.line_to(gx - 6, HOOT[1] - 14); c.stroke()
    xmas_tree(c, TREE_X, HOOT[1], t, lit=seg(t, CATCH_T, CATCH_T + 0.6))
    watching = t < CATCH_T
    om = "surprised" if (CATCH_T - 0.9) <= t < CATCH_T + 0.2 else ("happy2" if t >= CATCH_T + 0.2 else "happy")
    owl(c, OWL_X, HOOT[1] - hop(t, CATCH_T + 0.4, CATCH_T + 1.8, 3, 40), 0.85, t, mood=om, flip=True,
        flap=(0.7 if CATCH_T + 0.3 <= t < BACK_T else 0), look=(0.6 if watching else 0))
    ck = cookie(t)
    if ck: star(c, ck[0], ck[1], 36, t, face=True, glow=1.0)
    elif t >= CATCH_T: star(c, TREE_TOP[0], TREE_TOP[1], 44, t, face=True, glow=1.6)
    # moving balls
    mx, my = marble(t)
    if t < BACK_T: shiny_ball(c, mx, my, MR, (0.95, 0.30, 0.35))
    bx, by = ball2(t); shiny_ball(c, bx, by, 22, (0.30, 0.55, 0.95))
    # funnel front lip
    c.set_source_rgba(0.75, 0.88, 1, 0.55); c.set_line_width(10); c.save(); c.translate(fx, fy - 90); c.scale(190, 40); c.arc(0, 0, 1, 0.1, PI - 0.1); c.restore(); c.stroke()
    # payoff
    if t >= CATCH_T: sparkle_burst(c, TREE_TOP[0], TREE_TOP[1], t, CATCH_T, 1.1, 14, 200)
    if t >= CATCH_T + 1.4: hearts_rise(c, OWL_X, HOOT[1] - 330, t, CATCH_T + 1.4, n=4, every=0.5)

CONF = [(np.random.default_rng(i).uniform(0, W), np.random.default_rng(i + 50).uniform(-400, 0), i) for i in range(70)]
def draw(c, t):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.98, 0.93, 0.85); g.add_color_stop_rgb(1, 0.85, 0.92, 0.98)
    c.set_source(g); c.paint()
    cy, z = camera(t)
    c.save(); c.translate(540, 900); c.scale(z, z); c.translate(-540, -cy)
    src(c, (0.88, 0.84, 0.95, 0.5))   # soft dotted wall, gives a sense of motion
    for yy in range(0, 3400, 120):
        for xx in range(-400, 1500, 120): circle(c, xx + (60 if (yy // 120) % 2 else 0), yy, 5, (0.80, 0.76, 0.90, 0.5))
    world(c, t)
    c.restore()
    if CATCH_T + 1.0 <= t < BACK_T + 0.3:   # confetti on the zoom-out
        for (x0, y0, i) in CONF:
            y = y0 + (t - CATCH_T - 1.0) * (380 + (i % 5) * 60); x = x0 + 30 * math.sin(t * 3 + i)
            c.save(); c.translate(x, y); c.rotate(t * 4 + i); src(c, DOM_COLS[i % 6]); c.rectangle(-9, -5, 18, 10); c.fill(); c.restore()
    if t >= BACK_T: c.set_source_rgba(1, 1, 1, 0.5 * math.sin((t - BACK_T) / 1.0 * PI)); c.paint()

# ---------------------------------------------------------------- sound
S = Sound(TOTAL)
S.music([72, None, 76, None, 79, None, 76, None], beat=0.3, style="pluck", gain=0.22, end=DOM_T0 - 0.2)
S.add(S.tone(300, 0.15, 30, 0.6), 0.05, 0.25); S.add(S.tone(900, 0.08, 40, 0.2), 0.32, 0.3)   # lever clunk + gate click
def roll(s, e, gain=0.08):
    n = int(SR * (e - s)); nz = np.random.default_rng(int(s * 100)).normal(0, 1, n).astype(np.float32)
    nz = np.convolve(nz, np.ones(25) / 25, "same") * (0.7 + 0.3 * np.sin(np.arange(n) / SR * 2 * PI * 18)); S.add(nz * np.linspace(0.6, 1, n), s, gain)
def clack(at, f=1100, g=0.3):
    S.add(S.tone(f, 0.12, 30, 0.4), at, g)
    m = int(SR * 0.03); S.add(np.random.default_rng(int(at * 50)).normal(0, 1, m).astype(np.float32) * np.exp(-np.arange(m) / SR * 150), at, g * 0.6)
for i in range(4):
    s = 0.4 + i * 1.25; roll(s, s + 1.0); clack(s, 900 + i * 80); clack(s + 1.0 + 0.24, 800 + i * 60, 0.35)
for k in range(24):   # spiral: rising whirr
    S.add(S.tone(500 + k * 35, 0.09, 30, 0.3), 5.4 + k * 0.075, 0.1)
clack(7.5, 700, 0.35); roll(7.55, DOM_T0, 0.07)
MELODY = [76, 76, 76, 76, 76, 76, 76, 79, 72, 74, 76, 76]   # Jingle Bells (traditional)
for k in range(DOM_N):
    t0 = DOM_T0 + k * DOM_DT + 0.2; f = 440 * 2 ** ((MELODY[k] - 69) / 12)
    clack(t0, 1500, 0.12); S.add(S.pluck(f, 0.8), t0, 0.42)
roll(BALL2_T, SEE_T, 0.08); S.add(S.tone(140, 0.4, 8, 0.8), SEE_T, 0.45); S.boing(SEE_T + 0.05, 0.3)
S.whoosh(COOKIE_T, 1.1, 0.25)
S.ding(CATCH_T, 0.4); S.chime(CATCH_T + 0.1, 1318, 6, 0.06, 0.25)   # star lands, lights on
S.chime(CATCH_T + 1.4, 1046, 7, 0.07, 0.3)
S.music([77, 77, 77, 77, 77, 76, 76, 76, 79, 79, 77, 74, 72], beat=0.22, style="pluck", gain=0.5, start=CATCH_T + 1.4, end=BACK_T)
S.whoosh(BACK_T, 1.0, 0.3); S.add(S.tone(300, 0.15, 30, 0.6), TOTAL - 0.45, 0.25)

if __name__ == "__main__":
    out = "/home/claude/shorts/out/week52/Die_Maschine_2.mp4"
    if "--still" in sys.argv:
        from PIL import Image
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cc = cairo.Context(surf); fr = []
        for tt in [0.2, 2.0, 4.6, 6.3, 8.6, 10.4, 11.5, CATCH_T + 0.3, CATCH_T + 2.0, 16.3]:
            draw(cc, tt); ki_label_safe(cc); surf.flush()
            fr.append(Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB").resize((216, 384)))
        s = Image.new("RGB", (216 * len(fr), 384))
        for i, f in enumerate(fr): s.paste(f, (i * 216, 0))
        s.save("/home/claude/shorts/out/machine2_strip.png")
    else:
        S.write(out + ".wav")
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-i", out + ".wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                               "-af", "loudnorm=I=-15:TP=-2,alimiter=limit=0.8:level=false", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                              stdin=subprocess.PIPE)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cc = cairo.Context(surf)
        for n in range(int(TOTAL * FPS)):
            draw(cc, n / FPS); ki_label_safe(cc); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
        ff.stdin.close(); ff.wait(); print("done")
