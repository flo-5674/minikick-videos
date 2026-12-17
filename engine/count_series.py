"""'Count with Maple' series: count from 1 to 10, one object at a time.
Usage: python3 count_series.py N [--still]   (N = 1..6)
Every video: 2.5 s cover intro (used as thumbnail), yellow 123 badge in the corner, counting 1-10, recount, big 10.
"""
import sys, math
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *

TOTAL = 42.0
SAFE = "--safe" in sys.argv
START, STEP = 4.0, 2.6          # first object at 4 s, one every 2.6 s
RECOUNT = START + 10 * STEP + 0.6
FINAL = RECOUNT + 10 * 0.42 + 0.4
COLS = [(0.95, 0.30, 0.30), (1.0, 0.55, 0.15), (0.95, 0.70, 0.05), (0.30, 0.72, 0.30), (0.15, 0.62, 0.85),
        (0.35, 0.45, 0.95), (0.60, 0.40, 0.90), (0.90, 0.40, 0.75), (0.95, 0.35, 0.45), (0.20, 0.66, 0.58)]
SCALE = [60, 62, 64, 65, 67, 69, 71, 72, 74, 76]

def number(c, n, x, y, size, k=1.0, col=(1, 1, 1)):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    txt = str(n); ext = c.text_extents(txt)
    c.move_to(-ext[4] / 2 - ext[0], ext[3] / 2); c.text_path(txt)
    c.set_source_rgb(1, 1, 1); c.set_line_width(size * 0.12); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    src(c, col); c.fill(); c.restore()

def badge(c, x, y, k=1.0):
    """Yellow '123' badge - the series mark."""
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    c.set_source_rgba(0, 0, 0, 0.18); rrect(c, -118, -58, 244, 124, 34); c.fill()
    src(c, (1, 0.82, 0.15)); rrect(c, -122, -64, 244, 124, 34); c.fill()
    src(c, (1, 1, 1)); c.set_line_width(7); rrect(c, -122, -64, 244, 124, 34); c.stroke()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(82)
    for i, (d, col) in enumerate(zip("123", [(0.92, 0.25, 0.30), (0.20, 0.55, 0.92), (0.25, 0.68, 0.30)])):
        c.move_to(-98 + i * 66, 28); src(c, col); c.show_text(d)
    c.restore()

# ------------------------------------------------------------------ objects
def snowball(c, x, y, r):
    src(c, (0.55, 0.62, 0.80, 0.35)); ellipse(c, x, y + r * 0.95, r * 1.05, r * 0.28); c.fill()
    circle(c, x, y, r, (0.80, 0.86, 0.98)); circle(c, x - r * 0.12, y - r * 0.12, r * 0.86, (1, 1, 1))
    circle(c, x - r * 0.35, y - r * 0.35, r * 0.22, (1, 1, 1))
    src(c, (0.45, 0.55, 0.80)); c.set_line_width(r * 0.08); c.arc(x, y, r, 0, 2 * PI); c.stroke()

def firefly(c, x, y, r, t, k):
    a = 0.85 + 0.15 * math.sin(t * 3 + k)
    gl = cairo.RadialGradient(x, y, 0, x, y, r * 3); gl.add_color_stop_rgba(0, 1, 0.95, 0.45, 0.8 * a); gl.add_color_stop_rgba(1, 1, 0.95, 0.45, 0)
    c.set_source(gl); c.arc(x, y, r * 3, 0, 2 * PI); c.fill()
    circle(c, x, y, r * 0.6, (1, 1, 0.65, a)); circle(c, x, y, r * 0.3, (1, 1, 1, a))
    src(c, (0.85, 0.9, 1, 0.6)); ellipse(c, x - r * 0.6, y - r * 0.5, r * 0.5, r * 0.25); c.fill(); ellipse(c, x + r * 0.6, y - r * 0.5, r * 0.5, r * 0.25); c.fill()

def flower(c, x, y, r, col, grow=1.0):
    if grow <= 0: return
    src(c, (0.25, 0.60, 0.28)); c.set_line_width(7); c.move_to(x, y + 70); c.line_to(x, y + 70 - 70 * grow); c.stroke()
    if grow < 0.5: return
    k = (grow - 0.5) * 2; rr = r * k
    src(c, (0.30, 0.65, 0.30)); ellipse(c, x + 16, y + 40, 18 * k, 8 * k); c.fill()
    src(c, col)
    for i in range(6):
        a = i * PI / 3; ellipse(c, x + rr * 0.75 * math.cos(a), y + rr * 0.75 * math.sin(a), rr * 0.45, rr * 0.45); c.fill()
    circle(c, x, y, rr * 0.45, (1, 0.85, 0.3))

BALLOON_COLS = [(0.92, 0.22, 0.28), (1, 0.55, 0.15), (0.98, 0.80, 0.15), (0.30, 0.72, 0.35), (0.20, 0.60, 0.90),
                (0.40, 0.40, 0.92), (0.62, 0.38, 0.88), (0.95, 0.45, 0.70), (0.25, 0.75, 0.75), (0.95, 0.35, 0.45)]
FLOWER_COLS = [(0.95, 0.45, 0.55), (0.70, 0.55, 0.95), (1, 0.95, 0.95), (0.98, 0.65, 0.25), (0.45, 0.65, 0.98)] * 2

# ------------------------------------------------------------------ series configs
GRASS = [(180 + (k % 5) * 180, 1640 if k < 5 else 1790) for k in range(10)]
SKY = [(170 + (k % 5) * 185, 760 if k < 5 else 960) for k in range(10)]
CROWN = [(470, 1040), (650, 990), (530, 930), (700, 1080), (420, 960), (600, 880), (560, 1020), (480, 880), (640, 1060), (700, 950)]

EPISODES = {
    1: dict(key="apples", emoji="🍎", name="Apples", kind="day", trees=[(540, GROUND - 10, 1.0)], slots=GRASS, num_y=520),
    2: dict(key="stars", emoji="⭐", name="Stars", kind="night", trees=[], slots=SKY, num_y=430),
    3: dict(key="snowballs", emoji="⛄", name="Snowballs", kind="snow", trees=[], slots=GRASS, num_y=520),
    4: dict(key="balloons", emoji="🎈", name="Balloons", kind="day", trees=[], slots=SKY, num_y=430),
    5: dict(key="fireflies", emoji="✨", name="Fireflies", kind="night", trees=[], slots=SKY, num_y=430),
    6: dict(key="flowers", emoji="🌸", name="Flowers", kind="day", trees=[], slots=GRASS, num_y=520),
}

def make_episode(n):
    E = EPISODES[n]; key = E["key"]; kind = ("dusk" if "--dusk" in sys.argv else E["kind"]); slots = E["slots"]; NUMY = E["num_y"]
    bg = make_bg(kind, trees=E["trees"], flowers=(key not in ("flowers",)))
    FOX = (230, GROUND); OWL = (850, GROUND)

    def obj_at(c, k, x, y, t, p=1.0, settled=True, glow=0):
        if key == "apples": apple(c, x, y, lerp(24, 38, p))
        elif key == "stars": star(c, x, y, lerp(20, 40, p), t + k, face=settled, glow=0.6 + 0.4 * glow)
        elif key == "snowballs": snowball(c, x, y, 40)
        elif key == "balloons": balloon(c, x, y, 46, x + 8 * math.sin(k), y + 180, BALLOON_COLS[k])
        elif key == "fireflies": firefly(c, x, y, 30, t, k)
        elif key == "flowers": flower(c, x, y - 30, 46, FLOWER_COLS[k], p)

    def draw(c, t):
        if kind not in ("night", "dusk"):
            cloud(c, 200 + t * 4, 420, 0.8); cloud(c, 860 - t * 3, 640, 0.6)
        if key == "apples":
            for k, (ax, ay) in enumerate(CROWN):
                if t < START + k * STEP: apple(c, ax, ay, 24)
        count = 0
        for k in range(10):
            t0 = START + k * STEP
            if t < t0: continue
            sx, sy = slots[k]; tx, ty = sx, (sy - 40 if slots is GRASS else sy)
            glow = 1 if RECOUNT + k * 0.42 <= t < RECOUNT + k * 0.42 + 0.5 else 0
            if t < t0 + 0.7:
                p = (t - t0) / 0.7
                if key == "apples":
                    x = lerp(CROWN[k][0], tx, p); y = lerp(CROWN[k][1], ty, p * p) - math.sin(p * PI) * 60
                elif key == "stars":
                    x = lerp(tx + 260, tx, p); y = lerp(-60, ty, p)
                    for j in range(6): circle(c, lerp(tx + 260, tx, max(0, p - j * 0.04)), lerp(-60, ty, max(0, p - j * 0.04)), 8 - j, (1, 0.95, 0.6, 0.5 - j * 0.07))
                elif key == "snowballs":
                    side = -1 if k % 2 == 0 else 1; x = lerp(tx + side * 700, tx, ease(p)); y = ty
                elif key == "balloons":
                    x = lerp(OWL[0] - 40, tx, ease(p)); y = lerp(OWL[1] - 200, ty, ease(p))
                elif key == "fireflies":
                    x = tx + (1 - p) * 220 * math.cos(p * 9 + k); y = ty + (1 - p) * 160 * math.sin(p * 9 + k)
                else:
                    x, y = tx, ty
                obj_at(c, k, x, y, t, p=p, settled=False)
            else:
                b = hop(t, t0 + 0.7, t0 + 1.0, 1, 18) if key in ("apples", "snowballs") else 0
                wob = 8 * math.sin(t * 1.5 + k) if key in ("balloons", "fireflies") else 0
                if glow:
                    gl = cairo.RadialGradient(tx, ty, 0, tx, ty, 95); gl.add_color_stop_rgba(0, 1, 0.95, 0.5, 0.7); gl.add_color_stop_rgba(1, 1, 0.95, 0.5, 0)
                    c.set_source(gl); c.arc(tx, ty, 95, 0, 2 * PI); c.fill()
                obj_at(c, k, tx, ty - b - glow * 10 + wob, t, p=1.0, glow=glow)
                count = k + 1
                if t >= RECOUNT + k * 0.42:
                    ny = ty - (95 if slots is GRASS else 105)
                    if key == "balloons": ny = ty - 110
                    number(c, k + 1, tx, ny, 56, pop_scale(t, RECOUNT + k * 0.42, TOTAL), COLS[k])
        if START <= t < RECOUNT and count > 0:
            k = count - 1; tl = START + k * STEP + 0.7
            number(c, count, 540, NUMY, 250, pop_scale(t, tl, START + (k + 1) * STEP + 0.7 if k < 9 else RECOUNT), COLS[k])
        if t >= FINAL:
            number(c, 10, 540, NUMY, 290, pop_scale(t, FINAL, TOTAL), COLS[9]); sparkle_burst(c, 540, NUMY, t, FINAL, 1.4, 14, 300)
        # cover / intro: Maple and Hoot present the series badge with one object
        if t < 3.6:
            k = pop_scale(t, 0.0, 3.6)
            badge(c, 540, 820, 1.35 * k)
            if key == "balloons": balloon(c, 540, 1060, 70 * k, 540, 1200, BALLOON_COLS[0])
            elif key == "flowers": flower(c, 540, 1090, 60 * k, FLOWER_COLS[0], 1.0)
            elif key == "fireflies": firefly(c, 540, 1080, 36 * k, t, 0)
            elif key == "snowballs": snowball(c, 540, 1090, 60 * k)
            elif key == "stars": star(c, 540, 1080, 64 * k, t, face=True, glow=1.2)
            else: apple(c, 540, 1090, 60 * k)
        elif not SAFE:
            badge(c, 930, 150, 0.62)
        # Maple and Hoot nod along with every number
        nod = sum(hop(t, START + k * STEP + 0.7, START + k * STEP + 1.1, 1, 22) for k in range(10))
        jump = hop(t, FINAL + 0.4, FINAL + 2.9, 3, 60)
        fresh = START < t < RECOUNT and 0.7 < ((t - START) % STEP) < 1.3
        fm = "happy2" if t >= FINAL + 0.4 else ("surprised" if fresh else "happy")
        lk = 0.8 if slots is GRASS else 0.4
        fox(c, FOX[0], FOX[1] - nod - jump, 0.85, t, mood=fm, look=-lk, flip=True, scarf=(kind == "snow"))
        owl(c, OWL[0], OWL[1] - nod - jump, 0.72, t, mood=fm, flip=True, look=-0.5, flap=(0.6 if nod > 5 or jump > 5 else 0), scarf=(kind == "snow"))
        if kind == "snow": snowflakes(c, t, n=40, seed=4, speed=70, alpha=0.7)
        hearts_rise(c, 540, 1300, t, FINAL + 0.8, n=4, every=0.7)

    S = Sound(TOTAL)
    tunes = {1: [72, None, 76, None, 79, None, 76, None, 77, None, 74, None, 72, None, None, None],
             2: [76, None, 79, None, 84, None, 79, None, 77, None, 76, None, 74, None, None, None],
             3: [72, 74, 76, None, 79, None, 76, None, 74, 72, 74, None, 72, None, None, None],
             4: [79, None, 76, None, 72, None, 76, None, 79, 81, 79, None, 76, None, None, None],
             5: [74, None, 77, None, 81, None, 77, None, 76, None, 72, None, 74, None, None, None],
             6: [72, None, 79, None, 77, None, 76, None, 74, None, 76, None, 72, None, None, None]}
    S.music(tunes[n], beat=0.65, style=("box" if kind in ("night", "dusk") else "pluck"), gain=0.55)
    S.pop(0.1, 0.25); S.chime(0.15, 1046, 4, 0.07, 0.2)
    for k in range(10):
        t0 = START + k * STEP
        if key in ("apples", "stars", "snowballs", "balloons"): S.whoosh(t0, 0.5, 0.08, seed=k)
        if key in ("apples", "snowballs"): S.boing(t0 + 0.68, 0.1)
        if key == "flowers": S.add(S.tone(1568, 0.3, 8), t0 + 0.5, 0.06)
        if key == "fireflies": S.add(S.tone(2093, 0.4, 8), t0 + 0.6, 0.05)
        f = 440 * 2 ** ((SCALE[k] + 12 - 69) / 12)
        S.add(S.tone(f, 1.2, 3.5, 0.2), t0 + 0.72, 0.30); S.pop(t0 + 0.7, 0.10)
    for k in range(10):
        f = 440 * 2 ** ((SCALE[k] + 12 - 69) / 12); S.add(S.tone(f, 0.6, 6, 0.2), RECOUNT + k * 0.42, 0.22)
    S.chime(FINAL, 1046, 6, 0.08, 0.28)
    for k in range(3): S.boing(FINAL + 0.5 + k * 0.83, 0.15)
    if SAFE: bg = make_safe_bg(kind, flowers=(key not in ("flowers",)), trees=E["trees"])
    return bg, draw, S, kind, E

def badge_overlay(c, t):
    if t >= 3.6: badge(c, 905, 330, 0.55)

if __name__ == "__main__":
    n = int(sys.argv[1]); bg, draw, S, kind, E = make_episode(n)
    name = f"/home/claude/shorts/out/count/count{n:02d}_{E['key']}" + ("_dusk" if "--dusk" in sys.argv else "")
    import os; os.makedirs("/home/claude/shorts/out/count", exist_ok=True)
    if SAFE and "--still" in sys.argv:
        still_safe(bg, draw, [1.8, 14, 34], name + "_safe_strip.png", kind, overlay=badge_overlay, ui=True, scale=0.3)
    elif SAFE:
        render_safe(TOTAL, bg, draw, S, name + "_safe.mp4", kind, overlay=badge_overlay)
    elif "--still" in sys.argv:
        still(TOTAL, bg, draw, [1.8, 6, 14, 27, 33, 39], name + "_strip.png", kind, 0.15)
    else:
        render(TOTAL, bg, draw, S, name + ".mp4", kind)
