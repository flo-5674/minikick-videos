"""Kids Short: 'Maple and the Little Star' - drawn with cairo, piped to ffmpeg."""
import math, subprocess, wave, struct
import numpy as np, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
LINES = [
    (0.0, 4.0, "This is Maple,\na little fox."),
    (4.0, 8.5, "One night, Maple found\nsomething shiny in the grass."),
    (8.5, 12.5, "It was a tiny star\nthat fell from the sky!"),
    (12.5, 16.5, "“I want to go home,”\nthe star whispered."),
    (16.5, 20.0, "Maple had an idea!"),
    (20.0, 24.5, "She ran to the top\nof the tallest hill..."),
    (24.5, 28.5, "...and gave the star\na gentle toss."),
    (28.5, 32.0, "Up, up, up it went!"),
    (32.0, 36.5, "Now the star twinkles\nevery night, just for Maple."),
    (36.5, 40.0, "The End!\nSee you tomorrow!"),
]
TOTAL = 40.0
rng = np.random.default_rng(3)

def lerp(a, b, t): return a + (b - a) * t
def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)

# ---------- background (drawn once) ----------
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
c = cairo.Context(bg)
g = cairo.LinearGradient(0, 0, 0, H)
g.add_color_stop_rgb(0, 0.10, 0.12, 0.35); g.add_color_stop_rgb(0.55, 0.32, 0.22, 0.55)
g.add_color_stop_rgb(1, 0.55, 0.35, 0.60)
c.set_source(g); c.paint()
STARS = [(rng.uniform(0, W), rng.uniform(0, 1150), rng.uniform(2, 5), rng.uniform(0, 6.28)) for _ in range(70)]
# moon
c.set_source_rgb(1, 0.96, 0.78); c.arc(860, 520, 80, 0, 2 * math.pi); c.fill()
c.set_source(g); c.arc(895, 495, 70, 0, 2 * math.pi); c.fill()
# hills
def hill(cx, cy, rx, ry, col):
    c.save(); c.translate(cx, cy); c.scale(rx, ry); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore()
    c.close_path(); c.set_source_rgb(*col); c.fill()
hill(1000, 1500, 650, 320, (0.22, 0.42, 0.45))
hill(300, 1500, 520, 330, (0.25, 0.50, 0.45))
c.set_source_rgb(0.30, 0.58, 0.42); c.rectangle(0, 1480, W, H - 1480); c.fill()
for i in range(160):  # grass tufts
    x = rng.uniform(0, W); y = rng.uniform(1490, H)
    c.set_source_rgba(0.38, 0.70, 0.45, 0.8); c.set_line_width(5)
    c.move_to(x, y); c.line_to(x - 6, y - 22); c.move_to(x, y); c.line_to(x + 7, y - 20); c.stroke()
# little flowers
for i in range(25):
    x = rng.uniform(0, W); y = rng.uniform(1560, H - 60)
    c.set_source_rgb(*[(1, .8, .9), (1, .95, .6), (.8, .9, 1)][i % 3])
    for k in range(5):
        a = k * 2 * math.pi / 5; c.arc(x + 10 * math.cos(a), y + 10 * math.sin(a), 7, 0, 6.3); c.fill()
    c.set_source_rgb(1, .75, .3); c.arc(x, y, 6, 0, 6.3); c.fill()

# ---------- characters ----------
ORANGE = (0.96, 0.52, 0.18); WHITE = (1, 0.98, 0.95); DARK = (0.18, 0.12, 0.12)

def ellipse(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()

def fox(c, x, y, s, t, blink=False, wag=0.0, look=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    # tail
    c.save(); c.translate(70, -40); c.rotate(-0.6 + wag)
    c.set_source_rgb(*ORANGE); ellipse(c, 60, 0, 75, 34); c.fill()
    c.set_source_rgb(*WHITE); ellipse(c, 118, 0, 26, 22); c.fill(); c.restore()
    # body
    c.set_source_rgb(*ORANGE); ellipse(c, 0, -60, 70, 75); c.fill()
    c.set_source_rgb(*WHITE); ellipse(c, 0, -45, 40, 52); c.fill()
    # feet
    c.set_source_rgb(*DARK); ellipse(c, -32, 8, 22, 12); c.fill(); ellipse(c, 32, 8, 22, 12); c.fill()
    # head
    c.translate(look * 10, -175)
    for sx in (-1, 1):  # ears
        c.set_source_rgb(*ORANGE); c.move_to(sx * 30, -40); c.line_to(sx * 72, -120); c.line_to(sx * 82, -20); c.close_path(); c.fill()
        c.set_source_rgb(*DARK); c.move_to(sx * 44, -45); c.line_to(sx * 70, -100); c.line_to(sx * 74, -35); c.close_path(); c.fill()
    c.set_source_rgb(*ORANGE); ellipse(c, 0, 0, 92, 80); c.fill()
    c.set_source_rgb(*WHITE); ellipse(c, -38, 30, 42, 34); c.fill(); ellipse(c, 38, 30, 42, 34); c.fill()
    # eyes
    for sx in (-1, 1):
        if blink:
            c.set_source_rgb(*DARK); c.set_line_width(6); c.move_to(sx * 34 - 12, -5); c.line_to(sx * 34 + 12, -5); c.stroke()
        else:
            c.set_source_rgb(*DARK); ellipse(c, sx * 34, -6, 12, 15); c.fill()
            c.set_source_rgb(1, 1, 1); c.arc(sx * 34 + 4, -11, 4.5, 0, 6.3); c.fill()
    # cheeks
    c.set_source_rgba(1, 0.5, 0.55, 0.45); c.arc(-58, 22, 13, 0, 6.3); c.fill(); c.arc(58, 22, 13, 0, 6.3); c.fill()
    # nose + smile
    c.set_source_rgb(*DARK); ellipse(c, 0, 26, 12, 9); c.fill()
    c.set_line_width(5); c.arc(-11, 38, 11, 0.2, math.pi - 0.4); c.stroke(); c.arc(11, 38, 11, 0.4, math.pi - 0.2); c.stroke()
    c.restore()

def star(c, x, y, r, t, face=True, glow=1.0, sad=False):
    gl = cairo.RadialGradient(x, y, 0, x, y, r * 3.2)
    gl.add_color_stop_rgba(0, 1, 0.95, 0.5, 0.65 * glow); gl.add_color_stop_rgba(1, 1, 0.9, 0.4, 0)
    c.set_source(gl); c.arc(x, y, r * 3.2, 0, 6.3); c.fill()
    c.save(); c.translate(x, y); c.rotate(0.12 * math.sin(t * 3))
    c.move_to(0, -r)
    for k in range(1, 10):
        rr = r if k % 2 == 0 else r * 0.48; a = -math.pi / 2 + k * math.pi / 5
        c.line_to(rr * math.cos(a), rr * math.sin(a))
    c.close_path(); c.set_source_rgb(1, 0.86, 0.25); c.fill_preserve()
    c.set_source_rgb(0.95, 0.65, 0.1); c.set_line_width(r * 0.06); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    if face:
        c.set_source_rgb(*DARK); c.arc(-r * 0.18, -r * 0.05, r * 0.07, 0, 6.3); c.fill(); c.arc(r * 0.18, -r * 0.05, r * 0.07, 0, 6.3); c.fill()
        c.set_line_width(r * 0.05)
        if sad: c.arc(0, r * 0.30, r * 0.14, math.pi + 0.4, 2 * math.pi - 0.4); c.stroke()
        else: c.arc(0, r * 0.08, r * 0.14, 0.3, math.pi - 0.3); c.stroke()
        c.set_source_rgba(1, 0.5, 0.5, 0.5); c.arc(-r * 0.3, r * 0.12, r * 0.07, 0, 6.3); c.fill(); c.arc(r * 0.3, r * 0.12, r * 0.07, 0, 6.3); c.fill()
    c.restore()

def caption(c, text, alpha, rise):
    lines = text.split("\n")
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(64)
    widths = [c.text_extents(l)[4] for l in lines]
    bw = max(widths) + 100; lh = 86; bh = lh * len(lines) + 60
    x0 = (W - bw) / 2; y0 = 210 + rise
    c.set_source_rgba(1, 1, 1, 0.92 * alpha)
    r = 40; c.new_path()
    c.arc(x0 + bw - r, y0 + r, r, -math.pi / 2, 0); c.arc(x0 + bw - r, y0 + bh - r, r, 0, math.pi / 2)
    c.arc(x0 + r, y0 + bh - r, r, math.pi / 2, math.pi); c.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi); c.close_path(); c.fill()
    c.set_source_rgba(0.25, 0.18, 0.40, alpha)
    for i, l in enumerate(lines):
        c.move_to((W - widths[i]) / 2, y0 + 30 + lh * (i + 1) - 22); c.show_text(l)


def pop_scale(t, s, e):
    if not (s <= t < e): return 0
    a = (t - s) / 0.25
    if a < 1: return 1.25 * math.sin(a * math.pi / 2) if a < 0.8 else 1.0 + 0.25 * (1 - a) / 0.2
    return min(1, (e - t) / 0.2)

def exclaim(c, x, y, k):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    c.set_source_rgb(1, 1, 1); c.arc(0, 0, 46, 0, 6.3); c.fill()
    c.set_source_rgb(0.95, 0.35, 0.3); c.rectangle(-8, -30, 16, 38); c.fill(); c.arc(0, 22, 9, 0, 6.3); c.fill()
    c.restore()

def bulb(c, x, y, k, t):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    gl = cairo.RadialGradient(0, 0, 0, 0, 0, 120); gl.add_color_stop_rgba(0, 1, 0.95, 0.5, 0.6); gl.add_color_stop_rgba(1, 1, 0.95, 0.5, 0)
    c.set_source(gl); c.arc(0, 0, 120, 0, 6.3); c.fill()
    c.set_source_rgb(1, 0.93, 0.35); c.arc(0, -10, 42, 0, 6.3); c.fill()
    c.set_source_rgb(0.6, 0.6, 0.68); c.rectangle(-20, 28, 40, 28); c.fill()
    c.set_source_rgb(1, 0.85, 0.3); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k2 in range(7):
        a = -math.pi + k2 * math.pi / 6; r1 = 62 + 6 * math.sin(t * 10); r2 = r1 + 26
        c.move_to(r1 * math.cos(a), -10 + r1 * math.sin(a)); c.line_to(r2 * math.cos(a), -10 + r2 * math.sin(a)); c.stroke()
    c.restore()

def heart(c, x, y, r, a):
    c.save(); c.translate(x, y); c.set_source_rgba(1, 0.42, 0.55, a)
    c.move_to(0, r * 0.9)
    c.curve_to(-r * 1.6, -r * 0.2, -r * 0.6, -r * 1.3, 0, -r * 0.4)
    c.curve_to(r * 0.6, -r * 1.3, r * 1.6, -r * 0.2, 0, r * 0.9); c.fill(); c.restore()

def thought(c, x, y, k, t):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    c.set_source_rgba(1, 1, 1, 0.95)
    c.arc(-55, 95, 12, 0, 6.3); c.fill(); c.arc(-30, 60, 18, 0, 6.3); c.fill()
    c.arc(0, -40, 95, 0, 6.3); c.fill()
    c.set_source_rgb(0.16, 0.18, 0.42); c.arc(0, -40, 78, 0, 6.3); c.fill()
    c.set_source_rgb(1, 0.96, 0.78); c.arc(30, -70, 20, 0, 6.3); c.fill()
    c.set_source_rgb(0.16, 0.18, 0.42); c.arc(40, -78, 17, 0, 6.3); c.fill()
    for (sx, sy) in [(-40, -60), (-10, -10), (-45, 0), (20, -20), (45, 5)]:
        a = 0.5 + 0.5 * math.sin(t * 4 + sx)
        c.set_source_rgba(1, 1, 0.85, a); c.arc(sx, sy - 20, 4, 0, 6.3); c.fill()
    c.restore()

# ---------- positions over time ----------
FOX0 = (560, 1500); HILL = (330, 1205)
def fox_pos(t):
    if t < 20: return FOX0, 0
    if t < 24.5:
        p = ease((t - 20) / 4.5); hop = abs(math.sin((t - 20) * 7)) * 35 * (1 - p * 0.3)
        return (lerp(FOX0[0], HILL[0], p), lerp(FOX0[1], HILL[1], p) - hop), hop
    if 24.5 <= t < 25.3:
        h = math.sin((t - 24.5) / 0.8 * math.pi) * 60; return (HILL[0], HILL[1] - h), h
    return HILL, 0

STAR_END = (720, 640)
def star_state(t):
    if t < 4: return None
    if t < 8.5:  # appears in grass, small glow
        return (880, 1470), 34, ease((t - 4) / 1.2) * 0.8, False
    if t < 20:
        bounce = abs(math.sin(t * 3)) * 25 if t < 12.5 else 0
        return (880, 1440 - bounce), 46, 1.0, True
    if t < 24.5:  # carried
        (fx, fy), _ = fox_pos(t); return (fx + 95, fy - 150), 46, 1.0, True
    if t < 28.5:  # toss arc
        p = ease((t - 24.5) / 4.0); sx, sy = HILL[0] + 95, HILL[1] - 150
        return (lerp(sx, 560, p), lerp(sy, 950, p) - math.sin(p * math.pi) * 120), 46, 1.0, True
    if t < 32:
        p = ease((t - 28.5) / 3.5)
        return (lerp(560, STAR_END[0], p), lerp(950, STAR_END[1], p)), lerp(46, 60, p), 1.0 + p * 0.4, True
    return STAR_END, 60 + 4 * math.sin(t * 4), 1.4 + 0.3 * math.sin(t * 5), True

# ---------- music: soft music-box lullaby ----------
SR = 44100
notes = [72, 76, 79, 76, 74, 77, 81, 77, 72, 76, 79, 84, 79, 76, 74, 72]
audio = np.zeros(int(SR * TOTAL), np.float32)
beat = 0.5; tt = 0.0; i = 0
while tt < TOTAL - 1:
    f = 440 * 2 ** ((notes[i % len(notes)] - 69) / 12)
    n = int(SR * 1.6); x = np.arange(n) / SR
    tone = (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(4 * np.pi * f * x)) * np.exp(-x * 3.2) * 0.16
    s = int(tt * SR); e = min(len(audio), s + n); audio[s:e] += tone[: e - s]
    if i % 4 == 0:  # soft bass
        fb = f / 4; xb = x[: int(SR * 1.9)] if len(x) > SR * 1.9 else x
        bass = np.sin(2 * np.pi * fb * x) * np.exp(-x * 1.5) * 0.10
        audio[s:e] += bass[: e - s]
    tt += beat; i += 1

def add(sig, at, gain=1.0):
    st_ = int(at * SR); en_ = min(len(audio), st_ + len(sig)); audio[st_:en_] += sig[: en_ - st_] * gain
def tone(f, d, decay=6, harm=0.3):
    x = np.arange(int(SR * d)) / SR
    return (np.sin(2 * np.pi * f * x) + harm * np.sin(4 * np.pi * f * x)) * np.exp(-x * decay)
def chime(at, base=1046, n=4, step=0.07, gain=0.22):
    for k in range(n): add(tone(base * 2 ** (k * 4 / 12), 1.2, 5), at + k * step, gain)
def boing(at, gain=0.25):
    x = np.arange(int(SR * 0.25)) / SR; f = 300 + 500 * x / 0.25
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 12), at, gain)
def whoosh(at, d=0.9, gain=0.35):
    n_ = int(SR * d); nz = np.random.default_rng(1).normal(0, 1, n_).astype(np.float32)
    k_ = np.ones(40) / 40; nz = np.convolve(nz, k_, "same"); env = np.sin(np.linspace(0, np.pi, n_)) ** 2
    add(nz * env, at, gain)
def pop(at, gain=0.3):
    x = np.arange(int(SR * 0.12)) / SR; add(np.sin(2 * np.pi * (600 - 3000 * x) * x) * np.exp(-x * 40), at, gain)
pop(4.3); chime(4.35, 1318, 5)
for k in range(5): add(tone(1568 + 200 * (k % 2), 0.4, 9), 8.6 + k * 0.6, 0.12)   # star bounce twinkles
add(tone(392, 1.6, 2.5, 0.1), 13.0, 0.18); add(tone(370, 1.6, 2.5, 0.1), 14.4, 0.18)  # sad little notes
pop(16.7); chime(16.75, 1568, 3, 0.05, 0.28)          # ding! idea
for k in range(10): boing(20.05 + k * 0.449, 0.18)    # hops up the hill
boing(24.55, 0.25); whoosh(24.9, 1.1)                 # jump + toss
for k in range(12): add(tone(880 * 2 ** (k / 6), 0.7, 6), 28.5 + k * 0.28, 0.13)  # rising sparkle
chime(32.0, 1046, 6, 0.09, 0.2)                       # star reaches home
for k in range(5): add(tone(1318, 0.5, 7), 33.4 + k * 0.9, 0.08)  # little heart plinks

fade = np.ones_like(audio); fl = int(SR * 2); fade[-fl:] = np.linspace(1, 0, fl); fade[:int(SR*0.5)] = np.linspace(0, 1, int(SR*0.5))
audio = np.clip(audio * fade, -1, 1)
with wave.open("music.wav", "wb") as wv:
    wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR)
    wv.writeframes((audio * 32767).astype(np.int16).tobytes())

# ---------- render ----------
out = "maple_raw.mp4"
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-i", "music.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out],
                      stdin=subprocess.PIPE)
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cx = cairo.Context(surf)
for n in range(int(TOTAL * FPS)):
    t = n / FPS
    cx.set_source_surface(bg, 0, 0); cx.paint()
    for (sx, sy, sr, ph) in STARS:
        a = 0.45 + 0.45 * math.sin(t * 2 + ph)
        cx.set_source_rgba(1, 1, 0.9, a); cx.arc(sx, sy, sr, 0, 6.3); cx.fill()
    (fx, fy), hop = fox_pos(t)
    blink = (t % 3.3) < 0.12
    look = 0.0
    st = star_state(t)
    if st and t < 20: look = 0.8
    if 16.7 <= t < 19.8: look = 0.0
    if t >= 28.5: look = 0.6
    fox(cx, fx, fy, 1.15, t, blink=blink, wag=0.25 * math.sin(t * 4), look=look)
    if st:
        (sx, sy), r, glow, face = st
        star(cx, sx, sy, r, t, face=face, glow=glow, sad=(12.5 <= t < 16.7))
    # discovery "!"
    exclaim(cx, fx, fy - 470, pop_scale(t, 4.3, 6.0))
    # star dreams of home
    if st: thought(cx, st[0][0] - 40, st[0][1] - 230, pop_scale(t, 13.0, 16.6), t)
    # idea!
    bulb(cx, fx, fy - 500, pop_scale(t, 16.7, 19.8), t)
    # sparkle trail while rising
    if 28.5 <= t < 33 and st:
        for k in range(10):
            tk = t - k * 0.07
            s2 = star_state(max(28.5, tk))
            if s2:
                (tx, ty) = s2[0]; a = (1 - k / 10) * 0.8
                cx.set_source_rgba(1, 0.95, 0.6, a); cx.arc(tx + 6 * math.sin(k * 2.1), ty + 20, 9 - k * 0.6, 0, 6.3); cx.fill()
    # hearts at the end
    if t >= 33:
        for k in range(5):
            ph = (t - 33 - k * 0.9)
            if ph > 0:
                hy = fy - 420 - ph * 120; hx = fx + 60 * math.sin(ph * 2 + k)
                heart(cx, hx, hy, 28, max(0, 1 - ph / 3.2))
    # fade out
    if t > TOTAL - 1.0:
        cx.set_source_rgba(0.05, 0.05, 0.15, (t - (TOTAL - 1.0))); cx.paint()
    surf.flush()
    ff.stdin.write(bytes(surf.get_data()))
ff.stdin.close(); ff.wait()
print("done")
