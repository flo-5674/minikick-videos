"""Counting episode 1: count the apples from 1 to 10 with Maple and Hoot."""
import sys, math
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *

TOTAL = 40.0; KIND = "day"
TREE_X = 540
bg = make_bg(KIND, trees=[(TREE_X, GROUND - 10, 1.0)], flowers=False)
START, STEP = 3.0, 2.6
SLOTS = [(180 + (k % 5) * 180, 1640 if k < 5 else 1790) for k in range(10)]
COLS = [(0.95, 0.30, 0.30), (1.0, 0.55, 0.15), (0.95, 0.75, 0.10), (0.35, 0.75, 0.35), (0.20, 0.65, 0.85),
        (0.35, 0.45, 0.95), (0.60, 0.40, 0.90), (0.90, 0.40, 0.75), (0.95, 0.35, 0.45), (0.25, 0.70, 0.60)]
CROWN = [(470, 1040), (650, 990), (530, 930), (700, 1080), (420, 960), (600, 880), (560, 1020), (480, 880), (640, 1060), (700, 950)]

def number(c, n, x, y, size, k=1.0, col=(1, 1, 1)):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    txt = str(n); ext = c.text_extents(txt); tx = -ext[4] / 2 - ext[0]; ty = -ext[1] - ext[3] / 2 + ext[3] / 2 - ext[3] / 2
    c.move_to(tx, ext[3] / 2); c.text_path(txt)
    c.set_source_rgb(1, 1, 1); c.set_line_width(size * 0.12); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    src(c, col); c.fill(); c.restore()

def landed(k, t): return t >= START + k * STEP + 0.7

def draw(c, t):
    cloud(c, 200 + t * 4, 420, 0.8); cloud(c, 860 - t * 3, 620, 0.6)
    # apples still hanging in the tree
    for k, (ax, ay) in enumerate(CROWN):
        if t < START + k * STEP: apple(c, ax, ay, 24)
    # falling / landed apples
    count = 0
    for k in range(10):
        t0 = START + k * STEP
        if t < t0: continue
        sx, sy = SLOTS[k]
        if t < t0 + 0.7:
            p = (t - t0) / 0.7; ax = lerp(CROWN[k][0], sx, p); ay = lerp(CROWN[k][1], sy - 40, p * p) - math.sin(p * PI) * 60
            apple(c, ax, ay, 24 + 14 * p)
        else:
            b = hop(t, t0 + 0.7, t0 + 1.0, 1, 18)
            glow = 0
            if 30 <= t < 34.5 and 30 + k * 0.42 <= t < 30 + k * 0.42 + 0.5: glow = 1
            if glow:
                gl = cairo.RadialGradient(sx, sy - 40, 0, sx, sy - 40, 90); gl.add_color_stop_rgba(0, 1, 0.95, 0.5, 0.7); gl.add_color_stop_rgba(1, 1, 0.95, 0.5, 0)
                c.set_source(gl); c.arc(sx, sy - 40, 90, 0, 2 * PI); c.fill()
            apple(c, sx, sy - 40 - b - glow * 10, 38)
            count = k + 1
            if t >= 30 and t >= 30 + k * 0.42:   # recount: small numbers stay above each apple
                number(c, k + 1, sx, sy - 125, 58, pop_scale(t, 30 + k * 0.42, 40), COLS[k])
    # big number for the current count
    if 3 <= t < 30 and count > 0:
        k = count - 1; tl = START + k * STEP + 0.7
        number(c, count, 540, 560, 260, pop_scale(t, tl, START + (k + 1) * STEP + 0.7 if k < 9 else 30), COLS[k])
    if t >= 34.6:
        number(c, 10, 540, 560, 300, pop_scale(t, 34.6, 40), COLS[9])
        sparkle_burst(c, 540, 560, t, 34.6, 1.4, 14, 300)
    # Maple and Hoot watch and nod along with every count
    nod = 0
    for k in range(10):
        nod += hop(t, START + k * STEP + 0.7, START + k * STEP + 1.1, 1, 22)
    jump = hop(t, 35, 37.5, 3, 60)
    fm = "happy2" if t >= 35 else ("surprised" if 0.7 < ((t - START) % STEP) < 1.3 and START < t < 30 else "happy")
    fox(c, 230, GROUND - nod - jump, 0.85, t, mood=fm, look=0.8)
    owl(c, 850, GROUND - nod - jump, 0.72, t, mood=fm, flip=True, look=-0.5, flap=(0.6 if nod > 5 or jump > 5 else 0))
    hearts_rise(c, 540, 1300, t, 35.5, n=4, every=0.7)

S = Sound(TOTAL)
S.music([72, None, 76, None, 79, None, 76, None, 77, None, 74, None, 72, None, None, None], beat=0.65, style="pluck", gain=0.55)
scale = [60, 62, 64, 65, 67, 69, 71, 72, 74, 76]   # rises with every number
for k in range(10):
    t0 = START + k * STEP
    S.whoosh(t0, 0.5, 0.08, seed=k); S.boing(t0 + 0.68, 0.1)
    f = 440 * 2 ** ((scale[k] + 12 - 69) / 12)
    S.add(S.tone(f, 1.2, 3.5, 0.2), t0 + 0.72, 0.30); S.pop(t0 + 0.7, 0.12)
for k in range(10):
    f = 440 * 2 ** ((scale[k] + 12 - 69) / 12); S.add(S.tone(f, 0.6, 6, 0.2), 30 + k * 0.42, 0.22)
S.chime(34.6, 1046, 6, 0.08, 0.28)
for k in range(3): S.boing(35.1 + k * 0.83, 0.15)

if __name__ == "__main__":
    if "--still" in sys.argv:
        still(TOTAL, bg, draw, [2, 4, 9, 16, 29, 32, 35.5], "/home/claude/shorts/out/count01_strip.png", KIND, 0.18)
    else:
        render(TOTAL, bg, draw, S, "/home/claude/shorts/out/count01_apples.mp4", KIND)
