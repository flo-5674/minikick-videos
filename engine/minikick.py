"""Minikick animation engine: wordless kids Shorts drawn with cairo.
An episode module defines TOTAL, BG, MUSIC (dict), draw(c, t) and sfx(S) and calls render().
"""
import math, subprocess, wave
import numpy as np, cairocffi as cairo

W, H, FPS, SR = 1080, 1920, 30, 44100
GROUND = 1500
PI = math.pi

# ------------------------------------------------------------------ helpers
def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def seg(t, s, e): return ease((t - s) / (e - s)) if e > s else float(t >= s)
def between(t, s, e): return s <= t < e
def path_lerp(t, keys):
    """keys: [(time, (x, y)), ...] -> eased position."""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t < t1:
            k = ease((t - t0) / (t1 - t0)); return (lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k))
    return keys[-1][1]
def hop(t, s, e, n, height):
    if not between(t, s, e): return 0
    p = (t - s) / (e - s) * n; return abs(math.sin(p * PI)) * height

def ellipse(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(max(rx, 0.01), max(ry, 0.01)); c.arc(0, 0, 1, 0, 2 * PI); c.restore()
def circle(c, x, y, r, col):
    c.set_source_rgba(*col) if len(col) == 4 else c.set_source_rgb(*col); c.arc(x, y, r, 0, 2 * PI); c.fill()
def rrect(c, x, y, w, h, r):
    c.new_path(); c.arc(x + w - r, y + r, r, -PI / 2, 0); c.arc(x + w - r, y + h - r, r, 0, PI / 2)
    c.arc(x + r, y + h - r, r, PI / 2, PI); c.arc(x + r, y + r, r, PI, 1.5 * PI); c.close_path()
def src(c, col): c.set_source_rgba(*col) if len(col) == 4 else c.set_source_rgb(*col)

# ------------------------------------------------------------------ backgrounds
rng = np.random.default_rng(3)
def _hill(c, cx, cy, rx, ry, col):
    c.save(); c.translate(cx, cy); c.scale(rx, ry); c.arc(0, 0, 1, PI, 2 * PI); c.restore(); c.close_path(); src(c, col); c.fill()

SKY = {
    "night": [(0, (0.10, 0.12, 0.35)), (0.55, (0.32, 0.22, 0.55)), (1, (0.55, 0.35, 0.60))],
    "day":   [(0, (0.45, 0.75, 0.98)), (0.7, (0.75, 0.90, 1.0)), (1, (0.95, 0.97, 1.0))],
    "snow":  [(0, (0.62, 0.78, 0.95)), (0.7, (0.85, 0.92, 1.0)), (1, (0.95, 0.97, 1.0))],
    "dusk":  [(0, (0.35, 0.35, 0.70)), (0.55, (0.95, 0.62, 0.62)), (1, (1.0, 0.80, 0.60))],
    "rain":  [(0, (0.50, 0.58, 0.70)), (0.7, (0.68, 0.74, 0.82)), (1, (0.80, 0.84, 0.88))],
}
LAND = {  # back hill, front hill, ground, tuft
    "night": ((0.22, 0.42, 0.45), (0.25, 0.50, 0.45), (0.30, 0.58, 0.42), (0.38, 0.70, 0.45)),
    "day":   ((0.45, 0.75, 0.45), (0.50, 0.82, 0.45), (0.55, 0.85, 0.42), (0.45, 0.75, 0.35)),
    "dusk":  ((0.45, 0.55, 0.45), (0.50, 0.62, 0.42), (0.52, 0.68, 0.40), (0.45, 0.60, 0.35)),
    "rain":  ((0.38, 0.58, 0.45), (0.42, 0.65, 0.45), (0.45, 0.70, 0.42), (0.38, 0.60, 0.35)),
    "snow":  ((0.86, 0.90, 0.97), (0.92, 0.95, 1.00), (0.96, 0.98, 1.00), (0.80, 0.86, 0.95)),
}
STARS = [(rng.uniform(0, W), rng.uniform(0, 1150), rng.uniform(2, 5), rng.uniform(0, 6.28)) for _ in range(70)]
# widescreen (16:9) view of the portrait world
WW, WH = 1920, 1080
WS = 0.72                                  # portrait units -> screen pixels
WY0 = 1870 - WH / WS                       # top of the visible portrait area
WXL = W / 2 - (WW / WS) / 2                # left edge in portrait units
WXR = W / 2 + (WW / WS) / 2
STARS_WIDE = STARS + [(rng.uniform(WXL, 0), rng.uniform(WY0, 1150), rng.uniform(2, 5), rng.uniform(0, 6.28)) for _ in range(65)] \
                   + [(rng.uniform(W, WXR), rng.uniform(WY0, 1150), rng.uniform(2, 5), rng.uniform(0, 6.28)) for _ in range(65)]

def make_bg(kind, flowers=True, trees=(), wide=False):
    x0, x1 = (WXL, WXR) if wide else (0, W)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(x1 - x0) + 2, H); c = cairo.Context(s); c.translate(-x0, 0)
    g = cairo.LinearGradient(0, 0, 0, H)
    for o, col in SKY[kind]: g.add_color_stop_rgb(o, *col)
    c.set_source(g); c.rectangle(x0, 0, x1 - x0, H); c.fill()
    if kind == "night":
        circle(c, 860, 520, 80, (1, 0.96, 0.78)); c.set_source(g); c.arc(895, 495, 70, 0, 2 * PI); c.fill()
    elif kind in ("day", "snow"):
        gl = cairo.RadialGradient(880, 420, 10, 880, 420, 260); gl.add_color_stop_rgba(0, 1, 0.95, 0.6, 0.8); gl.add_color_stop_rgba(1, 1, 0.95, 0.6, 0)
        c.set_source(gl); c.arc(880, 420, 260, 0, 2 * PI); c.fill(); circle(c, 880, 420, 90, (1, 0.90, 0.40))
    elif kind == "dusk":
        circle(c, 540, 1300, 200, (1, 0.75, 0.45, 0.9))
    back, front, ground, tuft = LAND[kind]
    if wide:
        _hill(c, -650, GROUND, 600, 300, back); _hill(c, 1750, GROUND, 600, 280, back)
        _hill(c, 2000, GROUND, 450, 340, front); _hill(c, -300, GROUND, 520, 260, front)
    _hill(c, 1000, GROUND, 650, 320, back); _hill(c, 300, GROUND, 520, 330, front)
    for (tx, ty, ts) in trees: tree(c, tx, ty, ts, kind)
    src(c, ground); c.rectangle(x0, GROUND - 20, x1 - x0, H - GROUND + 20); c.fill()
    r2 = np.random.default_rng(11)
    for _ in range(int(160 * (x1 - x0) / W)):
        x = r2.uniform(x0, x1); y = r2.uniform(GROUND - 10, H)
        src(c, tuft + (0.8,)); c.set_line_width(5)
        c.move_to(x, y); c.line_to(x - 6, y - 22); c.move_to(x, y); c.line_to(x + 7, y - 20); c.stroke()
    if flowers and kind != "snow":
        for i in range(int(25 * (x1 - x0) / W)):
            x = r2.uniform(x0, x1); y = r2.uniform(GROUND + 60, H - 60)
            src(c, [(1, .8, .9), (1, .95, .6), (.8, .9, 1)][i % 3])
            for k in range(5):
                a = k * 2 * PI / 5; c.arc(x + 10 * math.cos(a), y + 10 * math.sin(a), 7, 0, 6.3); c.fill()
            circle(c, x, y, 6, (1, .75, .3))
    return s

def sky_twinkle(c, t, kind, wide=False):
    if kind != "night": return
    for (sx, sy, sr, ph) in (STARS_WIDE if wide else STARS):
        circle(c, sx, sy, sr, (1, 1, 0.9, 0.45 + 0.45 * math.sin(t * 2 + ph)))

def cloud(c, x, y, s, col=(1, 1, 1, 0.95)):
    src(c, col)
    for dx, dy, r in [(-70, 10, 55), (0, -20, 75), (75, 5, 60), (30, 30, 50), (-30, 30, 50)]:
        c.arc(x + dx * s, y + dy * s, r * s, 0, 2 * PI); c.fill()

def tree(c, x, y, s=1.0, kind="day", nest=False):
    src(c, (0.50, 0.33, 0.20)); c.rectangle(x - 28 * s, y - 380 * s, 56 * s, 380 * s); c.fill()
    c.set_line_width(18 * s); c.move_to(x, y - 300 * s); c.line_to(x + 150 * s, y - 380 * s); c.stroke()
    leaf = (0.95, 0.97, 1.0) if kind == "snow" else ((0.20, 0.45, 0.35) if kind == "night" else (0.30, 0.68, 0.35))
    for dx, dy, r in [(-90, -470, 110), (60, -520, 120), (0, -600, 110), (140, -440, 90), (-150, -400, 80)]:
        circle(c, x + dx * s, y + dy * s, r * s, leaf)

def nest(c, x, y, s=1.0):
    src(c, (0.55, 0.38, 0.22)); ellipse(c, x, y, 80 * s, 32 * s); c.fill()
    c.set_source_rgb(0.42, 0.28, 0.16); c.set_line_width(4 * s)
    for k in range(7):
        c.move_to(x - 75 * s + k * 22 * s, y - 20 * s); c.line_to(x - 60 * s + k * 22 * s, y + 22 * s); c.stroke()

# ------------------------------------------------------------------ characters
ORANGE = (0.96, 0.52, 0.18); WHITE = (1, 0.98, 0.95); DARK = (0.18, 0.12, 0.12)

EYE_DY = 0.0   # >0 moves pupils down, <0 up (e.g. camera above eye level)
def _eyes(c, ex, ey, er, mood, blink, look=0.0):
    for sx in (-1, 1):
        x = sx * ex + look * er * 0.5
        if blink or mood == "sleepy":
            c.set_source_rgb(*DARK); c.set_line_width(er * 0.45); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.arc(x, ey - er * 0.2, er * 0.9, 0.2 * PI, 0.8 * PI); c.stroke()
        elif mood == "happy2":   # ^ ^ eyes
            c.set_source_rgb(*DARK); c.set_line_width(er * 0.45); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.arc(x, ey + er * 0.4, er * 0.9, 1.2 * PI, 1.8 * PI); c.stroke()
        else:
            k = 1.25 if mood == "surprised" else 1.0
            py = ey + EYE_DY * er
            src(c, DARK); ellipse(c, x, py, er * k, er * 1.25 * k); c.fill()
            circle(c, x + er * 0.35, py - er * 0.4, er * 0.38, (1, 1, 1))
        if mood == "sad":
            c.set_source_rgb(*DARK); c.set_line_width(er * 0.35)
            c.move_to(x - sx * er * 0.9, ey - er * 2.9); c.line_to(x + sx * er * 1.2, ey - er * 2.2); c.stroke()
        if mood == "angry":
            c.set_source_rgb(*DARK); c.set_line_width(er * 0.4)
            c.move_to(x - sx * er * 0.9, ey - er * 2.0); c.line_to(x + sx * er * 1.2, ey - er * 2.9); c.stroke()

def _mouth(c, x, y, r, mood):
    c.set_source_rgb(*DARK); c.set_line_width(r * 0.45); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if mood == "sad": c.arc(x, y + r * 1.4, r, 1.15 * PI, 1.85 * PI); c.stroke()
    elif mood == "surprised": src(c, DARK); ellipse(c, x, y + r * 0.6, r * 0.6, r * 0.8); c.fill()
    elif mood == "angry": c.move_to(x - r, y + r * 0.6); c.line_to(x + r, y + r * 0.6); c.stroke()
    elif mood == "chew":
        src(c, DARK); ellipse(c, x, y + r * 0.5, r * 0.7, r * 0.35); c.fill()
    else:
        c.arc(x - r * 0.9, y, r * 0.9, 0.2, PI - 0.4); c.stroke(); c.arc(x + r * 0.9, y, r * 0.9, 0.4, PI - 0.2); c.stroke()

def fox(c, x, y, s, t, mood="happy", blink=None, wag=None, look=0.0, flip=False, scarf=False, tail=True):
    if blink is None: blink = (t % 3.3) < 0.12
    if wag is None: wag = 0.25 * math.sin(t * 4)
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    c.save(); c.translate(70, -40); c.rotate(-0.6 + wag)
    if tail:
        src(c, ORANGE); ellipse(c, 60, 0, 75, 34); c.fill(); src(c, WHITE); ellipse(c, 118, 0, 26, 22); c.fill()
    c.restore()
    src(c, ORANGE); ellipse(c, 0, -60, 70, 75); c.fill(); src(c, WHITE); ellipse(c, 0, -45, 40, 52); c.fill()
    src(c, DARK); ellipse(c, -32, 8, 22, 12); c.fill(); ellipse(c, 32, 8, 22, 12); c.fill()
    if scarf:
        src(c, (0.85, 0.15, 0.2)); rrect(c, -62, -125, 124, 34, 16); c.fill(); rrect(c, 20, -110, 30, 80, 12); c.fill()
        src(c, (1, 1, 1, 0.8)); c.rectangle(24, -60, 22, 8); c.fill()
    c.translate(look * 10, -175)
    for sx in (-1, 1):
        src(c, ORANGE); c.move_to(sx * 30, -40); c.line_to(sx * 72, -120); c.line_to(sx * 82, -20); c.close_path(); c.fill()
        src(c, DARK); c.move_to(sx * 44, -45); c.line_to(sx * 70, -100); c.line_to(sx * 74, -35); c.close_path(); c.fill()
    src(c, ORANGE); ellipse(c, 0, 0, 92, 80); c.fill()
    src(c, WHITE); ellipse(c, -38, 30, 42, 34); c.fill(); ellipse(c, 38, 30, 42, 34); c.fill()
    _eyes(c, 34, -6, 12, mood, blink, look)
    circle(c, -58, 22, 13, (1, 0.5, 0.55, 0.45)); circle(c, 58, 22, 13, (1, 0.5, 0.55, 0.45))
    src(c, DARK); ellipse(c, 0, 26, 12, 9); c.fill()
    _mouth(c, 0, 38, 11, mood)
    c.restore()

OWL_B = (0.55, 0.40, 0.30); OWL_L = (0.93, 0.83, 0.68)
def owl(c, x, y, s, t, mood="happy", blink=None, flap=0.0, look=0.0, flip=False, scarf=False):
    """(x, y) = feet position. flap 0..1 raises wings."""
    if blink is None: blink = ((t + 1.4) % 3.7) < 0.12
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    for sx in (-1, 1):  # wings
        c.save(); c.translate(sx * 62, -95); c.rotate(sx * (0.25 + flap * 1.1))
        src(c, (0.45, 0.32, 0.24)); ellipse(c, sx * 10, 25, 28, 62); c.fill(); c.restore()
    src(c, OWL_B); ellipse(c, 0, -95, 72, 92); c.fill()
    src(c, OWL_L); ellipse(c, 0, -70, 46, 58); c.fill()
    c.set_source_rgba(0.75, 0.62, 0.48, 0.8); c.set_line_width(4)
    for r_ in range(3):
        for k in range(3):
            xx = -24 + k * 24 + (r_ % 2) * 12; yy = -95 + r_ * 22; c.arc(xx, yy, 9, 0.2, PI - 0.2); c.stroke()
    src(c, (0.95, 0.65, 0.2))
    for sx in (-1, 1): ellipse(c, sx * 22, 2, 16, 8); c.fill()
    if scarf:
        src(c, (0.2, 0.55, 0.9)); rrect(c, -58, -150, 116, 28, 12); c.fill(); rrect(c, -40, -138, 24, 60, 10); c.fill()
    # head merged with body; tufts
    for sx in (-1, 1):
        src(c, OWL_B); c.move_to(sx * 30, -170); c.line_to(sx * 66, -215); c.line_to(sx * 70, -150); c.close_path(); c.fill()
    src(c, OWL_B); ellipse(c, 0, -160, 70, 52); c.fill()
    for sx in (-1, 1): circle(c, sx * 30, -160, 30, (1, 0.98, 0.92))
    c.save(); c.translate(look * 6, -160); _eyes(c, 30, 0, 15, mood, blink, 0); c.restore()
    if mood == "sad": pass
    src(c, (0.97, 0.66, 0.2)); c.move_to(-11, -142); c.line_to(11, -142); c.line_to(0, -122); c.close_path(); c.fill()
    circle(c, -55, -138, 10, (1, 0.5, 0.55, 0.4)); circle(c, 55, -138, 10, (1, 0.5, 0.55, 0.4))
    c.restore()

# ------------------------------------------------------------------ props
def star(c, x, y, r, t, face=True, glow=1.0, sad=False):
    gl = cairo.RadialGradient(x, y, 0, x, y, r * 3.2)
    gl.add_color_stop_rgba(0, 1, 0.95, 0.5, 0.65 * glow); gl.add_color_stop_rgba(1, 1, 0.9, 0.4, 0)
    c.set_source(gl); c.arc(x, y, r * 3.2, 0, 6.3); c.fill()
    c.save(); c.translate(x, y); c.rotate(0.12 * math.sin(t * 3)); c.move_to(0, -r)
    for k in range(1, 10):
        rr = r if k % 2 == 0 else r * 0.48; a = -PI / 2 + k * PI / 5; c.line_to(rr * math.cos(a), rr * math.sin(a))
    c.close_path(); src(c, (1, 0.86, 0.25)); c.fill_preserve(); src(c, (0.95, 0.65, 0.1)); c.set_line_width(r * 0.06); c.stroke()
    if face:
        circle(c, -r * 0.18, -r * 0.05, r * 0.07, DARK); circle(c, r * 0.18, -r * 0.05, r * 0.07, DARK)
        src(c, DARK); c.set_line_width(r * 0.05)
        if sad: c.arc(0, r * 0.30, r * 0.14, PI + 0.4, 2 * PI - 0.4)
        else: c.arc(0, r * 0.08, r * 0.14, 0.3, PI - 0.3)
        c.stroke()
    c.restore()

def apple(c, x, y, r, half=0, bite=False):
    """half: 0 whole, -1 left half, 1 right half (shown cut side)."""
    if half == 0:
        src(c, (0.90, 0.18, 0.20)); ellipse(c, x - r * 0.35, y, r * 0.75, r * 0.9); c.fill(); ellipse(c, x + r * 0.35, y, r * 0.75, r * 0.9); c.fill()
        circle(c, x - r * 0.35, y - r * 0.35, r * 0.18, (1, 1, 1, 0.5))
        if bite: circle(c, x + r * 0.95, y - r * 0.1, r * 0.35, (0, 0, 0, 0))
    else:
        src(c, (0.90, 0.18, 0.20)); ellipse(c, x, y, r * 0.75, r * 0.9); c.fill()
        src(c, (1, 0.95, 0.75)); ellipse(c, x + half * r * 0.08, y, r * 0.6, r * 0.78); c.fill()
        circle(c, x + half * r * 0.15, y, r * 0.08, (0.4, 0.25, 0.1))
    src(c, (0.45, 0.30, 0.15)); c.set_line_width(r * 0.12); c.move_to(x, y - r * 0.8); c.line_to(x + r * 0.08, y - r * 1.15); c.stroke()
    src(c, (0.35, 0.70, 0.30)); ellipse(c, x + r * 0.3, y - r * 1.05, r * 0.28, r * 0.13); c.fill()

def leaf_umbrella(c, x, y, s, tilt=0.0):
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    src(c, (0.30, 0.68, 0.32)); c.move_to(-170, 0); c.curve_to(-150, -150, 150, -150, 170, 0); c.curve_to(60, -30, -60, -30, -170, 0); c.fill()
    src(c, (0.22, 0.52, 0.25)); c.set_line_width(7); c.move_to(0, -112); c.line_to(0, 200); c.stroke()
    for k in (-1, 1):
        c.move_to(0, -90); c.curve_to(k * 50, -95, k * 100, -70, k * 140, -20); c.stroke()
    c.restore()

def balloon(c, x, y, r, sx, sy, col=(0.92, 0.22, 0.28)):
    src(c, (0.3, 0.3, 0.3)); c.set_line_width(3); c.move_to(x, y + r * 1.2)
    c.curve_to(x - 20, y + r * 2, sx + 20, (y + sy) / 2 + 80, sx, sy); c.stroke()
    src(c, col); ellipse(c, x, y, r, r * 1.2); c.fill()
    c.move_to(x - 10, y + r * 1.25); c.line_to(x + 10, y + r * 1.25); c.line_to(x, y + r * 1.15); c.close_path(); c.fill()
    circle(c, x - r * 0.35, y - r * 0.45, r * 0.2, (1, 1, 1, 0.55))

def gift(c, x, y, s, lid_open=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    src(c, (0.35, 0.55, 0.95)); rrect(c, -80, -140, 160, 140, 14); c.fill()
    src(c, (1, 0.85, 0.25)); c.rectangle(-14, -140, 28, 140); c.fill()
    c.save(); c.translate(0, -150 - lid_open * 160); c.rotate(-lid_open * 0.6)
    src(c, (0.30, 0.48, 0.88)); rrect(c, -90, -10, 180, 34, 10); c.fill()
    src(c, (1, 0.85, 0.25)); c.rectangle(-14, -10, 28, 34); c.fill()
    for k in (-1, 1): ellipse(c, k * 32, -24, 34, 18); c.fill()
    c.restore(); c.restore()

def snowman(c, x, y, s, built=1.0, nose=False, scarf=False, smile=True, hat=False):
    c.save(); c.translate(x, y); c.scale(s, s)
    parts = [(0, -110, 115), (0, -300, 85), (0, -440, 62)]
    for i, (px, py, r) in enumerate(parts):
        k = clamp(built * 3 - i)
        if k > 0: circle(c, px, py, r * k, (1, 1, 1)); src(c, (0.75, 0.82, 0.95)); c.set_line_width(5); c.arc(px, py, r * k, 0.3, PI - 0.3); c.stroke()
    if built >= 1:
        circle(c, -22, -455, 8, DARK); circle(c, 22, -455, 8, DARK)
        for k in range(3): circle(c, 0, -330 + k * 40, 9, DARK)
        if smile:
            for k in range(5): a = 0.35 * PI + k * 0.075 * PI; circle(c, 28 * math.cos(a), -435 + 28 * math.sin(a), 5, DARK)
        if nose: src(c, (1, 0.55, 0.1)); c.move_to(0, -448); c.line_to(55, -438); c.line_to(0, -428); c.close_path(); c.fill()
        if scarf: src(c, (0.85, 0.15, 0.2)); rrect(c, -70, -392, 140, 30, 14); c.fill(); rrect(c, 30, -380, 28, 80, 10); c.fill()
        if hat: src(c, (0.2, 0.2, 0.25)); c.rectangle(-55, -505, 110, 16); c.fill(); c.rectangle(-38, -580, 76, 80); c.fill()
    c.restore()

def bed(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    src(c, (0.65, 0.45, 0.30)); rrect(c, -230, -60, 460, 60, 12); c.fill(); c.rectangle(-240, -170, 30, 170); c.fill(); c.rectangle(210, -120, 30, 120); c.fill()
    src(c, (0.85, 0.88, 0.98)); rrect(c, -205, -100, 90, 50, 22); c.fill()
    c.restore()

def blanket(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    src(c, (0.55, 0.65, 0.95)); rrect(c, -150, -105, 360, 70, 30); c.fill()
    src(c, (1, 1, 1, 0.6))
    for k in range(5): circle(c, -100 + k * 70, -70, 8, (1, 1, 1, 0.6))
    c.restore()

def rainbow(c, x, y, r, k):
    cols = [(0.95, 0.3, 0.3), (1, 0.6, 0.2), (1, 0.9, 0.3), (0.4, 0.8, 0.4), (0.3, 0.6, 0.95), (0.6, 0.4, 0.85)]
    c.set_line_width(26)
    for i, col in enumerate(cols):
        src(c, col + (0.85 * k,)); c.arc(x, y, r - i * 26, PI, PI + PI * k); c.stroke()

# ------------------------------------------------------------------ emotion cues
def pop_scale(t, s, e):
    if not (s <= t < e): return 0
    a = (t - s) / 0.25
    if a < 0.8: return 1.25 * math.sin(a / 0.8 * PI / 2)
    if a < 1: return 1.25 - 0.25 * (a - 0.8) / 0.2
    return min(1, (e - t) / 0.2)

def bubble_icon(c, x, y, k, kind, t=0.0):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    if kind in ("!", "?"):
        circle(c, 0, 0, 46, (1, 1, 1))
        col = (0.95, 0.35, 0.3) if kind == "!" else (0.3, 0.5, 0.95)
        if kind == "!": src(c, col); c.rectangle(-8, -30, 16, 38); c.fill(); circle(c, 0, 22, 9, col)
        else:
            src(c, col); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.arc(0, -10, 16, PI, 2.3 * PI); c.line_to(0, 10); c.stroke(); circle(c, 0, 26, 7, col)
    elif kind == "bulb":
        gl = cairo.RadialGradient(0, 0, 0, 0, 0, 120); gl.add_color_stop_rgba(0, 1, .95, .5, .6); gl.add_color_stop_rgba(1, 1, .95, .5, 0)
        c.set_source(gl); c.arc(0, 0, 120, 0, 6.3); c.fill()
        circle(c, 0, -10, 42, (1, 0.93, 0.35)); src(c, (0.6, 0.6, 0.68)); c.rectangle(-20, 28, 40, 28); c.fill()
        src(c, (1, 0.85, 0.3)); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k2 in range(7):
            a = -PI + k2 * PI / 6; r1 = 62 + 6 * math.sin(t * 10); r2 = r1 + 26
            c.move_to(r1 * math.cos(a), -10 + r1 * math.sin(a)); c.line_to(r2 * math.cos(a), -10 + r2 * math.sin(a)); c.stroke()
    elif kind == "angry":
        src(c, (0.95, 0.3, 0.3)); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for a in (0, PI / 2, PI, 1.5 * PI):
            c.move_to(14 * math.cos(a + 0.78), 14 * math.sin(a + 0.78)); c.line_to(34 * math.cos(a + 0.78), 34 * math.sin(a + 0.78)); c.stroke()
    c.restore()

def thought(c, x, y, k, inner, t=0.0):
    """Thought bubble; inner(c) draws content centred at (0,0) inside radius ~75."""
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    circle(c, -55, 95, 12, (1, 1, 1, 0.95)); circle(c, -30, 60, 18, (1, 1, 1, 0.95)); circle(c, 0, -40, 95, (1, 1, 1, 0.95))
    c.save(); c.translate(0, -40); c.arc(0, 0, 80, 0, 2 * PI); c.clip(); inner(c); c.restore()
    c.restore()

def heart(c, x, y, r, a=1.0, col=(1, 0.42, 0.55)):
    c.save(); c.translate(x, y); src(c, col + (a,)); c.move_to(0, r * 0.9)
    c.curve_to(-r * 1.6, -r * 0.2, -r * 0.6, -r * 1.3, 0, -r * 0.4); c.curve_to(r * 0.6, -r * 1.3, r * 1.6, -r * 0.2, 0, r * 0.9); c.fill(); c.restore()

def hearts_rise(c, x, y, t, start, n=5, every=0.9, life=3.2):
    for k in range(n):
        ph = t - start - k * every
        if 0 < ph < life: heart(c, x + 60 * math.sin(ph * 2 + k), y - ph * 120, 28, 1 - ph / life)

def tear(c, x, y, t, start):
    ph = (t - start) % 1.2; yy = y + ph * 60
    src(c, (0.45, 0.70, 1.0, 1 - ph / 1.2)); c.move_to(x, yy - 16); c.curve_to(x + 12, yy, x + 10, yy + 12, x, yy + 12)
    c.curve_to(x - 10, yy + 12, x - 12, yy, x, yy - 16); c.fill()

def zzz(c, x, y, t, start):
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for k in range(3):
        ph = (t - start - k * 0.7) % 2.1
        if t - start - k * 0.7 < 0: continue
        c.set_font_size(40 + ph * 20); src(c, (1, 1, 1, 1 - ph / 2.1))
        c.move_to(x + ph * 50, y - ph * 90); c.show_text("z")

def notes(c, x, y, t, start, col=(1, 1, 1)):
    for k in range(4):
        ph = (t - start - k * 0.6) % 2.4
        if t - start - k * 0.6 < 0: continue
        a = 1 - ph / 2.4; xx = x + 40 * math.sin(ph * 3 + k) + k * 10; yy = y - ph * 110
        src(c, col + (a,)); ellipse(c, xx, yy, 14, 10); c.fill(); c.set_line_width(5); c.move_to(xx + 12, yy); c.line_to(xx + 12, yy - 45); c.stroke()

def sparkle_burst(c, x, y, t, start, dur=1.2, n=12, r=160):
    ph = (t - start) / dur
    if not 0 <= ph < 1: return
    for k in range(n):
        a = k * 2 * PI / n; d = r * ease(ph)
        star(c, x + d * math.cos(a), y + d * math.sin(a), 18 * (1 - ph), t, face=False, glow=0.4 * (1 - ph))

def snowflakes(c, t, n=80, seed=5, speed=90, alpha=0.9):
    r_ = np.random.default_rng(seed)
    n = int(n * (WXR - WXL) / W); xs = r_.uniform(WXL, WXR, n); ys = r_.uniform(0, H, n); sz = r_.uniform(4, 11, n); ph = r_.uniform(0, 6.3, n)
    for i in range(n):
        y = (ys[i] + t * speed * (0.6 + sz[i] / 14)) % (H + 40) - 20; x = xs[i] + 25 * math.sin(t * 0.8 + ph[i])
        circle(c, x, y, sz[i], (1, 1, 1, alpha))

def raindrops(c, t, n=110, seed=8, k=1.0):
    if k <= 0: return
    r_ = np.random.default_rng(seed)
    n = int(n * (WXR - WXL) / W); xs = r_.uniform(WXL, WXR, n); ys = r_.uniform(-SAFE_Y / SAFE_S - 60, H, n)
    c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        y = (ys[i] + t * 1100) % (H + 120) - 90
        src(c, (0.85, 0.92, 1.0, 0.7 * k)); c.move_to(xs[i], y); c.line_to(xs[i] - 6, y + 34); c.stroke()

def fade(c, t, total, inn=0.6, out=1.0):
    a = 0
    if t < inn: a = 1 - t / inn
    if t > total - out: a = max(a, (t - (total - out)) / out)
    if a > 0: c.set_source_rgba(0.05, 0.05, 0.15, a); c.paint()

# ------------------------------------------------------------------ sound
class Sound:
    def __init__(self, total):
        self.total = total; self.a = np.zeros(int(SR * total) + SR, np.float32)
    def add(self, sig, at, gain=1.0):
        s = int(at * SR)
        if s >= len(self.a) or s < 0: return
        e = min(len(self.a), s + len(sig)); self.a[s:e] += sig[: e - s] * gain
    @staticmethod
    def tone(f, d, decay=6, harm=0.3):
        x = np.arange(int(SR * d)) / SR
        return ((np.sin(2 * PI * f * x) + harm * np.sin(4 * PI * f * x)) * np.exp(-x * decay)).astype(np.float32)
    @staticmethod
    def pluck(f, d=0.9, damp=0.996):
        n = int(SR / f); buf = np.random.default_rng(int(f)).uniform(-1, 1, n).astype(np.float32)
        out = np.zeros(int(SR * d), np.float32)
        for i in range(0, len(out), n):
            seglen = min(n, len(out) - i); out[i:i + seglen] = buf[:seglen]
            buf = damp * 0.5 * (buf + np.roll(buf, -1))
        return out * np.exp(-np.arange(len(out)) / SR * 2.0)
    def chime(self, at, base=1046, n=4, step=0.07, gain=0.22):
        for k in range(n): self.add(self.tone(base * 2 ** (k * 4 / 12), 1.2, 5), at + k * step, gain)
    def boing(self, at, gain=0.2):
        x = np.arange(int(SR * 0.25)) / SR; f = 300 + 500 * x / 0.25
        self.add(np.sin(2 * PI * np.cumsum(f) / SR) * np.exp(-x * 12), at, gain)
    def whoosh(self, at, d=0.9, gain=0.35, seed=1):
        n = int(SR * d); nz = np.random.default_rng(seed).normal(0, 1, n).astype(np.float32)
        nz = np.convolve(nz, np.ones(40) / 40, "same"); self.add(nz * np.sin(np.linspace(0, PI, n)) ** 2, at, gain)
    def pop(self, at, gain=0.3):
        x = np.arange(int(SR * 0.12)) / SR; self.add(np.sin(2 * PI * (600 - 3000 * x) * x) * np.exp(-x * 40), at, gain)
    def ding(self, at, gain=0.28): self.pop(at, 0.2); self.chime(at + 0.05, 1568, 3, 0.05, gain)
    def sad(self, at, gain=0.18): self.add(self.tone(392, 1.6, 2.5, 0.1), at, gain); self.add(self.tone(370, 1.6, 2.5, 0.1), at + 1.2, gain)
    def hoot(self, at, gain=0.35):
        for k, d in ((0, 0.28), (0.42, 0.5)):
            x = np.arange(int(SR * d)) / SR; f = 420 * (1 + 0.03 * np.sin(2 * PI * 6 * x)) * (1 - 0.08 * x / d)
            env = np.sin(np.linspace(0, PI, len(x))) ** 0.6
            self.add((np.sin(2 * PI * np.cumsum(f) / SR) * env).astype(np.float32), at + k, gain)
    def flap(self, at, n=4, gain=0.15):
        for k in range(n): self.whoosh(at + k * 0.18, 0.12, gain, seed=k + 3)
    def munch(self, at, n=4, gain=0.25):
        for k in range(n):
            nz = np.random.default_rng(k + 20).normal(0, 1, int(SR * 0.06)).astype(np.float32) * np.exp(-np.arange(int(SR * 0.06)) / SR * 60)
            self.add(nz, at + k * 0.22, gain)
    def crunch(self, at, n=6, step=0.35, gain=0.18):
        for k in range(n):
            m = int(SR * 0.1); nz = np.random.default_rng(k + 40).normal(0, 1, m).astype(np.float32)
            nz = np.convolve(nz, np.ones(6) / 6, "same") * np.exp(-np.arange(m) / SR * 30); self.add(nz, at + k * step, gain)
    def sneeze(self, at, gain=0.3):
        self.add(self.tone(700, 0.25, 6, 0.2) * np.linspace(0.2, 1, int(SR * 0.25)), at, gain * 0.5)
        m = int(SR * 0.3); nz = np.random.default_rng(9).normal(0, 1, m).astype(np.float32) * np.exp(-np.arange(m) / SR * 12)
        self.add(nz, at + 0.3, gain)
    def rain(self, s, e, gain=0.05):
        m = int(SR * (e - s)); nz = np.random.default_rng(77).normal(0, 1, m).astype(np.float32)
        nz = nz - np.convolve(nz, np.ones(30) / 30, "same"); env = np.ones(m); fl = min(m // 3, SR)
        env[:fl] = np.linspace(0, 1, fl); env[-fl:] = np.linspace(1, 0, fl); self.add(nz * env, s, gain)
    def rise(self, at, n=12, step=0.28, base=880, gain=0.13):
        for k in range(n): self.add(self.tone(base * 2 ** (k / 6), 0.7, 6), at + k * step, gain)
    def music(self, notes, beat=0.5, style="box", gain=1.0, start=0.0, end=None):
        end = end or self.total - 0.8; tt = start; i = 0
        while tt < end:
            m = notes[i % len(notes)]
            if m is not None:
                f = 440 * 2 ** ((m - 69) / 12)
                if style == "pluck": self.add(self.pluck(f, 1.0), tt, 0.30 * gain)
                else: self.add(self.tone(f, 1.6, 3.2), tt, 0.16 * gain)
                if i % 4 == 0: self.add(self.tone(f / 4, 1.8, 1.5, 0.05), tt, 0.10 * gain)
            tt += beat; i += 1
    def write(self, path):
        a = self.a[: int(SR * self.total)]
        fl = int(SR * 1.5); a[-fl:] *= np.linspace(1, 0, fl); a[: int(SR * 0.4)] *= np.linspace(0, 1, int(SR * 0.4))
        peak = np.abs(a).max() or 1; a = a / peak * 0.85
        with wave.open(path, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())

def ki_label(c, text="KI-generiert", screen_h=H, k=1.0):
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(34 * k)
    w = c.text_extents(text)[4] + 40 * k; h = 58 * k; x = 36 * k; y = screen_h - 36 * k - h
    rrect(c, x, y, w, h, 18 * k); c.set_source_rgba(0, 0, 0, 0.45); c.fill()
    c.set_source_rgba(1, 1, 1, 0.95); c.move_to(x + 20 * k, y + h / 2 + 12 * k); c.show_text(text)

# ------------------------------------------------------------------ render
def render(total, bg, draw, sound, out, kind="day"):
    sound.write(out + ".wav")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", out + ".wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                           "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-16:TP=-1.5", "-c:a", "aac", "-b:a", "160k",
                           "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    for n in range(int(total * FPS)):
        t = n / FPS
        c.set_source_surface(bg, 0, 0); c.paint(); sky_twinkle(c, t, kind)
        draw(c, t); fade(c, t, total); ki_label(c)
        surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()

def still(total, bg, draw, times, out, kind="day", scale=0.2):
    """Preview strip of frames at given times."""
    from PIL import Image
    frames = []
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    for t in times:
        c.set_source_surface(bg, 0, 0); c.paint(); sky_twinkle(c, t, kind); draw(c, t); surf.flush()
        im = Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB")
        frames.append(im.resize((int(W * scale), int(H * scale))))
    strip = Image.new("RGB", (sum(f.width for f in frames), frames[0].height))
    x = 0
    for f in frames: strip.paste(f, (x, 0)); x += f.width
    strip.save(out)


def render_wide(total, bg_wide, draw, sound, out, kind="day", fps=30, crf=20, label=True, wav=None, extra=None):
    """Render an episode in 16:9 (1920x1080). bg_wide = make_bg(..., wide=True)."""
    if wav is None:
        sound.write(out + ".wav"); wav = out + ".wav"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{WW}x{WH}",
                           "-r", str(fps), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
                           "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-16:TP=-1.5", "-c:a", "aac", "-b:a", "160k",
                           "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, WH); c = cairo.Context(surf)
    for n in range(int(total * fps)):
        t = n / fps
        c.save(); c.scale(WS, WS); c.translate(-WXL, -WY0)
        c.set_source_surface(bg_wide, WXL, 0); c.paint(); sky_twinkle(c, t, kind, wide=True)
        draw(c, t); c.restore()
        if extra: extra(c, t)
        fade(c, t, total)
        if label: ki_label_wide(c)
        surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()

def still_wide(bg_wide, draw, times, out, kind="day", scale=0.25):
    from PIL import Image
    frames = []; surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, WH); c = cairo.Context(surf)
    for t in times:
        c.save(); c.scale(WS, WS); c.translate(-WXL, -WY0)
        c.set_source_surface(bg_wide, WXL, 0); c.paint(); sky_twinkle(c, t, kind, wide=True); draw(c, t); c.restore()
        ki_label(c, screen_h=WH, k=0.9); surf.flush()
        im = Image.frombuffer("RGBA", (WW, WH), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB")
        frames.append(im.resize((int(WW * scale), int(WH * scale))))
    cols = 2; rows = (len(frames) + 1) // 2
    sheet = Image.new("RGB", (frames[0].width * cols, frames[0].height * rows))
    for i, f in enumerate(frames): sheet.paste(f, ((i % cols) * f.width, (i // cols) * f.height))
    sheet.save(out)


# ------------------------------------------------------------------ Shorts-safe layout
# YouTube Shorts covers roughly: top ~240 px (icons), right ~150 px from y~1350 (buttons),
# bottom ~480 px (channel name, title). The world is scaled into the free area.
SAFE_S = 0.77
SAFE_X = (W - W * SAFE_S) / 2      # centre horizontally
SAFE_Y = 30

def make_safe_bg(kind, flowers=True, trees=()):
    """Full-size portrait background with the world scaled into the safe area."""
    bw = make_bg(kind, flowers=flowers, trees=trees, wide=True)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    src(c, SKY[kind][0][1]); c.paint()
    c.save(); c.translate(SAFE_X, SAFE_Y); c.scale(SAFE_S, SAFE_S); c.set_source_surface(bw, WXL, 0); c.paint(); c.restore()
    # extend the ground below the scaled world
    yb = SAFE_Y + H * SAFE_S - 2
    src(c, LAND[kind][2]); c.rectangle(0, yb, W, H - yb); c.fill()
    r2 = np.random.default_rng(21)
    for _ in range(90):
        x = r2.uniform(0, W); y = r2.uniform(yb, H)
        src(c, LAND[kind][3] + (0.8,)); c.set_line_width(4)
        c.move_to(x, y); c.line_to(x - 5, y - 18); c.move_to(x, y); c.line_to(x + 6, y - 16); c.stroke()
    return s

def ki_label_wide(c, text="KI-generiert"):
    """16:9 version: bottom-right corner, no background."""
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(26)
    e = c.text_extents(text); x = WW - 30 - e[4] - e[0]; y = WH - 26
    c.move_to(x, y); c.text_path(text)
    c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(3.5); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(1, 1, 1, 0.95); c.fill()

def ki_label_safe(c, text="KI-generiert"):
    """Small KI label in the bottom-right corner, no background box (thin outline keeps it readable)."""
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(24)
    e = c.text_extents(text); x = 1048 - e[4] - e[0]; y = 1902
    c.move_to(x, y); c.text_path(text)
    c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(3.5); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(1, 1, 1, 0.95); c.fill()

def render_safe(total, bg_safe, draw, sound, out, kind="day", overlay=None):
    sound.write(out + ".wav")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", out + ".wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                           "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-16:TP=-2,alimiter=limit=0.8:level=false", "-c:a", "aac", "-b:a", "160k",
                           "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    for n in range(int(total * FPS)):
        t = n / FPS
        c.set_source_surface(bg_safe, 0, 0); c.paint()
        c.save(); c.translate(SAFE_X, SAFE_Y); c.scale(SAFE_S, SAFE_S); sky_twinkle(c, t, kind, wide=True); draw(c, t); c.restore()
        if overlay: overlay(c, t)
        fade(c, t, total); ki_label_safe(c)
        surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()

def still_safe(bg_safe, draw, times, out, kind="day", overlay=None, scale=0.25, ui=False):
    from PIL import Image, ImageDraw
    frames = []; surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    for t in times:
        c.set_source_surface(bg_safe, 0, 0); c.paint()
        c.save(); c.translate(SAFE_X, SAFE_Y); c.scale(SAFE_S, SAFE_S); sky_twinkle(c, t, kind, wide=True); draw(c, t); c.restore()
        if overlay: overlay(c, t)
        ki_label_safe(c); surf.flush()
        im = Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB")
        if ui:   # mark the areas YouTube covers
            d = ImageDraw.Draw(im, "RGBA")
            d.rectangle((0, 0, W, 240), fill=(255, 0, 0, 60)); d.rectangle((W - 150, 1350, W, H), fill=(255, 0, 0, 60))
            d.rectangle((0, H - 480, W, H), fill=(255, 0, 0, 60))
        frames.append(im.resize((int(W * scale), int(H * scale))))
    strip = Image.new("RGB", (sum(f.width for f in frames), frames[0].height)); x = 0
    for f in frames: strip.paste(f, (x, 0)); x += f.width
    strip.save(out)
