"""30-minute bedtime video: 'Good Night with Maple & Hoot'.
Calm, wordless, no sudden sounds, slowly getting darker. 16:9, rendered per segment.
Usage: python3 sleep.py SEG   (SEG = 1..5)  -> /home/claude/shorts/out/sleep/segN.mp4
       python3 sleep.py still SEG t1 t2 ...
"""
import sys, math, wave, subprocess, os
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *

FPS = 20
OUT = "/home/claude/shorts/out/sleep"; os.makedirs(OUT, exist_ok=True)
SEGS = {1: 300, 2: 300, 3: 300, 4: 300, 5: 600}
SEG_START = {1: 0, 2: 300, 3: 600, 4: 900, 5: 1200}
TOTAL_ALL = 1800

def screen_bg(kind, trees=(), sky_only=False):
    """Pre-render the wide background at screen resolution once."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, WH); c = cairo.Context(s)
    if sky_only:
        g = cairo.LinearGradient(0, 0, 0, WH)
        g.add_color_stop_rgb(0, 0.05, 0.06, 0.22); g.add_color_stop_rgb(1, 0.20, 0.14, 0.40)
        c.set_source(g); c.paint()
    else:
        bw = make_bg(kind, trees=trees, wide=True)
        c.scale(WS, WS); c.translate(-WXL, -WY0); c.set_source_surface(bw, WXL, 0); c.paint()
    return s

def world(c):
    c.scale(WS, WS); c.translate(-WXL, -WY0)

# ---------------------------------------------------------------- shared pieces
def firefly_field(c, t, n=24, seed=1, area=(WXL + 100, 700, WXR - 100, 1700), bright=1.0, settle=None):
    r_ = np.random.default_rng(seed)
    base = r_.uniform(0, 1, (n, 2)); ph = r_.uniform(0, 6.28, (n, 4)); sp = r_.uniform(0.05, 0.12, n)
    x0, y0, x1, y1 = area
    for i in range(n):
        x = x0 + (x1 - x0) * (base[i, 0] + 0.08 * math.sin(t * sp[i] + ph[i, 0]) + 0.05 * math.sin(t * sp[i] * 2.3 + ph[i, 1]))
        y = y0 + (y1 - y0) * (base[i, 1] + 0.06 * math.sin(t * sp[i] * 1.7 + ph[i, 2]))
        if settle is not None:
            k, tx, ty = settle[i] if i < len(settle) else (0, x, y)
            x, y = lerp(x, tx, k), lerp(y, ty, k)
        a = bright * (0.55 + 0.45 * math.sin(t * 1.1 + ph[i, 3]))
        gl = cairo.RadialGradient(x, y, 0, x, y, 38); gl.add_color_stop_rgba(0, 1, 0.95, 0.5, 0.55 * a); gl.add_color_stop_rgba(1, 1, 0.95, 0.5, 0)
        c.set_source(gl); c.arc(x, y, 38, 0, 2 * PI); c.fill(); circle(c, x, y, 6, (1, 1, 0.75, a))

def sheep_cloud(c, x, y, s, a):
    cloud(c, x, y, s, (1, 1, 1, 0.9 * a))
    src(c, (0.35, 0.33, 0.40, a)); ellipse(c, x - 115 * s, y - 10 * s, 32 * s, 26 * s); c.fill()
    for dx in (-50, -15, 25, 60): c.rectangle(x + dx * s, y + 50 * s, 10 * s, 34 * s); c.fill()
    circle(c, x - 125 * s, y - 15 * s, 4 * s, (1, 1, 1, a))

def heart_cloud(c, x, y, s, a):
    c.save(); c.translate(x, y); c.scale(s, s); src(c, (1, 0.92, 0.95, 0.85 * a))
    c.move_to(0, 90); c.curve_to(-150, -10, -70, -120, 0, -45); c.curve_to(70, -120, 150, -10, 0, 90); c.fill(); c.restore()

def fish_cloud(c, x, y, s, a):
    c.save(); c.translate(x, y); c.scale(s, s); src(c, (0.92, 0.96, 1, 0.85 * a))
    ellipse(c, 0, 0, 120, 60); c.fill(); c.move_to(100, 0); c.line_to(190, -55); c.line_to(190, 55); c.close_path(); c.fill()
    circle(c, -70, -12, 9, (0.4, 0.4, 0.55, a)); c.restore()

def moon_boat(c, x, y, s, rock):
    c.save(); c.translate(x, y); c.rotate(rock); c.scale(s, s)
    gl = cairo.RadialGradient(0, 0, 50, 0, 0, 330); gl.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.25); gl.add_color_stop_rgba(1, 1, 0.95, 0.7, 0)
    c.set_source(gl); c.arc(0, 0, 330, 0, 2 * PI); c.fill()
    src(c, (1, 0.94, 0.70)); c.move_to(-280, -40); c.curve_to(-250, 170, 250, 170, 280, -40); c.curve_to(150, 70, -150, 70, -280, -40); c.fill()
    c.restore()

def lullaby_sound(total, seed, notes_list, beat=0.95, pad_root=48, gain=1.0, fade_to=1.0):
    """Soft music box + warm pad + very quiet night air. Returns Sound."""
    S = Sound(total)
    r_ = np.random.default_rng(seed)
    t = 0.6; i = 0
    while t < total - 1.5:
        mel = notes_list[(i // 16) % len(notes_list)]; m = mel[i % 16]
        if m is not None:
            f = 440 * 2 ** ((m - 69) / 12); sig = S.tone(f, 2.6, 1.6, 0.15)
            S.add(sig, t, 0.11); S.add(sig, t + 0.33, 0.035)          # little echo
        t += beat * (1.0 + 0.04 * r_.uniform(-1, 1)); i += 1
    # pad: chord changes every 8 s (I - vi - IV - V)
    prog = [[0, 4, 7], [-3, 0, 4], [-7, -3, 0], [-5, -1, 2]]
    n = int(SR * 8); x = np.arange(n) / SR; env = np.sin(np.linspace(0, PI, n)) ** 1.5
    for k in range(int(total // 8) + 1):
        ch = prog[k % 4]; sig = np.zeros(n, np.float32)
        for st in ch:
            f = 440 * 2 ** ((pad_root + 12 + st - 69) / 12)
            sig += (np.sin(2 * PI * f * x) + 0.2 * np.sin(2 * PI * 2 * f * x)).astype(np.float32)
        S.add(sig * env / 3, k * 8 - 1, 0.035)
    # night air: very soft filtered noise
    m_ = int(SR * total); nz = np.random.default_rng(seed + 9).normal(0, 1, m_).astype(np.float32)
    nz = np.convolve(nz, np.ones(200) / 200, "same"); S.add(nz * 0.9, 0, 0.6)
    # overall slow volume curve (gets quieter towards the end of the video)
    S.a[: m_] *= np.linspace(1.0, fade_to, m_).astype(np.float32)
    S.a *= gain
    return S

def soft_chime(S, at, base=1046, gain=0.06):
    for k in range(3): S.add(S.tone(base * 2 ** (k * 4 / 12), 2.0, 2.5, 0.1), at + k * 0.25, gain)

# ---------------------------------------------------------------- segment 1: fireflies on the hill
BG1 = None
def seg1(c, t):
    world(c); sky_twinkle(c, t, "night", wide=True)
    sway = 0.02 * math.sin(t * 0.4)
    fox(c, 450, GROUND, 1.05, t, mood=("happy" if t < 250 else "sleepy"), wag=0.12 * math.sin(t * 0.6), look=-0.4, flip=True,
        blink=((t % 6.0) < 0.25))
    owl(c, 690, GROUND, 0.85, t, mood=("happy" if t < 260 else "sleepy"), flip=True, blink=(((t + 2) % 7.0) < 0.25), look=0.3)
    n_vis = int(clamp((t - 8) / 90) * 26)
    settle = None
    if t > 170:   # fireflies slowly gather into a soft circle around the friends
        k = seg(t, 170, 230); settle = [(k, 570 + 330 * math.cos(i / 26 * 2 * PI + t * 0.03), 1250 + 200 * math.sin(i / 26 * 2 * PI + t * 0.03)) for i in range(26)]
    firefly_field(c, t, n=max(n_vis, 0), seed=2, settle=settle)

# ---------------------------------------------------------------- segment 2: cloud pictures
def seg2(c, t):
    world(c); sky_twinkle(c, t, "night", wide=True)
    shapes = [(sheep_cloud, 0), (fish_cloud, 75), (heart_cloud, 150), (sheep_cloud, 225)]
    for fn, start in shapes:
        lt = t - start
        if -5 < lt < 95:
            x = lerp(WXR + 300, WXL - 300, lt / 90); a = clamp(min(lt + 5, 95 - lt) / 10)
            fn(c, x, 620 + 30 * math.sin(lt * 0.1), 1.3, a)
    for i in range(4):   # soft background clouds
        x = (WXR + 400) - ((t * 6 + i * 800) % (WXR - WXL + 800))
        cloud(c, x, 520 + i * 70, 0.9, (0.75, 0.75, 0.9, 0.25))
    look = 0.5 * math.sin(t * 0.15)
    fox(c, 480, GROUND, 1.05, t, mood=("happy2" if (t % 75) > 40 and (t % 75) < 55 else "happy"), wag=0.1 * math.sin(t * 0.5), look=-look, flip=True, blink=((t % 6.5) < 0.25))
    owl(c, 700, GROUND, 0.85, t, mood="happy", look=look, blink=(((t + 3) % 7.5) < 0.25), flip=True)
    firefly_field(c, t, n=10, seed=3, bright=0.8)

# ---------------------------------------------------------------- segment 3: the moon boat
SKYSTARS = [(np.random.default_rng(5).uniform(0, 1), np.random.default_rng(6 + i).uniform(0, 1), i) for i in range(160)]
def seg3(c, t):
    # sky only, stars drift slowly past (two layers)
    for (u, v, i) in SKYSTARS:
        rr = np.random.default_rng(i + 100); u = rr.uniform(0, 1); v = rr.uniform(0, 1); depth = 0.4 + 0.6 * (i % 3) / 2
        x = (u * (WW + 200) - t * 8 * depth) % (WW + 200) - 100; y = v * WH
        a = 0.4 + 0.4 * math.sin(t * 1.3 + i)
        circle(c, x, y, 1.5 + 2 * depth, (1, 1, 0.9, a))
    c.save(); c.translate(WW / 2, WH / 2 + 60)
    rock = 0.05 * math.sin(t * 0.5); bob = 18 * math.sin(t * 0.35)
    c.translate(0, bob); c.rotate(rock); c.scale(1.45, 1.45)
    fox(c, -80, 40, 0.55, t, mood=("happy" if t < 220 else "sleepy"), wag=0.1 * math.sin(t * 0.5), flip=True, look=0.2, blink=((t % 6.0) < 0.25))
    owl(c, 95, 40, 0.48, t, mood=("happy" if t < 240 else "sleepy"), flip=True, blink=(((t + 2) % 7.0) < 0.25))
    moon_boat(c, 0, 40, 1.0, 0)
    c.restore()
    # the little star swims along beside the boat
    sx = WW / 2 + 560 + 40 * math.sin(t * 0.3); sy = WH / 2 - 120 + 30 * math.sin(t * 0.45)
    star(c, sx, sy, 30, t * 0.5, face=True, glow=1.2)
    if t > 230:
        zzz(c, WW / 2 - 60, WH / 2 - 160, t, 230)

# ---------------------------------------------------------------- segment 4: the little star's song
def seg4(c, t):
    world(c); sky_twinkle(c, t, "night", wide=True)
    # extra rhythm-twinkle stars in a gentle wave
    for k in range(12):
        x = WXL + 200 + k * (WXR - WXL - 400) / 11; y = 520 + 60 * math.sin(k * 0.8)
        a = 0.35 + 0.65 * max(0, math.sin(t * 0.9 - k * 0.5)); star(c, x, y, 14 + 6 * a, t, face=False, glow=0.5 * a)
    sx, sy = 560 + 120 * math.sin(t * 0.12), 760 + 40 * math.sin(t * 0.3)
    star(c, sx, sy, 48, t * 0.5, face=True, glow=1.3 + 0.2 * math.sin(t))
    notes(c, sx + 40, sy - 40, t, 0, (1, 0.95, 0.7))
    sleepy = t > 160
    fox(c, 450, GROUND, 1.05, t, mood=("sleepy" if sleepy else "happy"), wag=0.08 * math.sin(t * 0.5), flip=True, look=-0.3, blink=((t % 6.0) < 0.25))
    owl(c, 690, GROUND, 0.85, t, mood=("sleepy" if t > 140 else "happy"), flip=True, blink=(((t + 2) % 7.0) < 0.25),
        flap=0.15 + 0.15 * math.sin(t * 0.9) if t < 140 else 0)
    if t > 200: zzz(c, 470, GROUND - 330, t, 200)
    firefly_field(c, t, n=12, seed=4, bright=0.7)

# ---------------------------------------------------------------- segment 5: falling asleep (10 min)
def seg5(c, t):
    world(c); sky_twinkle(c, t, "night", wide=True)
    nest(c, 930, 1122)
    owl(c, 930, 1112, 0.62, t, mood=("happy" if t < 40 else "sleepy"), blink=(((t + 2) % 8.0) < 0.3))
    bed(c, 430, GROUND - 20, 1.0)
    fox(c, 390, GROUND - 60, 0.9, t, mood=("happy" if t < 25 else "sleepy"), wag=0, flip=True, blink=((t % 6.0) < 0.3))
    blanket(c, 390, GROUND - 25, 1.0)
    sx, sy = 170 + 10 * math.sin(t * 0.2), GROUND - 330 + 12 * math.sin(t * 0.25)
    star(c, sx, sy, 34, t * 0.4, face=True, glow=1.1 + 0.25 * math.sin(t * 0.6))
    firefly_field(c, t, n=8, seed=6, bright=0.6 * (1 - clamp((t - 300) / 300)))
    if t > 60: zzz(c, 420, GROUND - 330, t, 60)
    if t > 90: zzz(c, 960, 860, t, 90)

SEGFN = {1: (seg1, "night", (), False), 2: (seg2, "night", (), False), 3: (seg3, "night", (), True),
         4: (seg4, "night", (), False), 5: (seg5, "night", ((820, GROUND, 1.0),), False)}
MELODIES = [
    [72, None, 76, None, 79, None, 76, None, 74, None, 77, None, 76, None, 72, None],
    [76, None, 74, None, 72, None, 69, None, 71, None, 72, None, 74, None, None, None],
    [67, None, 72, None, 76, None, 74, None, 72, None, 71, None, 72, None, None, None],
    [79, None, 77, None, 76, None, 74, None, 72, None, 74, None, 76, None, None, None],
]

def darkness(T):    # global time -> extra darkness 0..0.75
    return 0.75 * clamp((T - 900) / 900) ** 1.3

def render_seg(n):
    fn, kind, trees, sky_only = SEGFN[n]; dur = SEGS[n]; T0 = SEG_START[n]
    bg = screen_bg(kind, trees, sky_only)
    S = lullaby_sound(dur, n, MELODIES[(n - 1) % 4:] + MELODIES[:(n - 1) % 4], beat=0.95 + 0.05 * n,
                      gain=1.0, fade_to=1.0 if n < 5 else 0.45)
    if n == 1: soft_chime(S, 8.0)
    if n == 4:
        for k in range(6): soft_chime(S, 10 + k * 40, 1318, 0.04)
    out = f"{OUT}/seg{n}.mp4"; S.write(out + ".wav")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{WW}x{WH}",
                           "-r", str(FPS), "-i", "-", "-i", out + ".wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26",
                           "-tune", "animation", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", out], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, WH); c = cairo.Context(surf)
    for i in range(int(dur * FPS)):
        t = i / FPS; T = T0 + t
        c.set_source_surface(bg, 0, 0); c.paint()
        c.save(); fn(c, t); c.restore()
        d = darkness(T)
        if d > 0: c.set_source_rgba(0.01, 0.01, 0.06, d); c.paint()
        fade(c, t, dur, inn=3.0, out=3.0) if 1 < n < 5 else fade(c, t, dur, inn=(1.5 if n == 1 else 3.0), out=(3.0 if n < 5 else 8.0))
        ki_label(c, screen_h=WH, k=0.9)
        surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait(); print("seg", n, "done", flush=True)

def stills(n, times, out):
    from PIL import Image
    fn, kind, trees, sky_only = SEGFN[n]; bg = screen_bg(kind, trees, sky_only)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, WH); c = cairo.Context(surf); frames = []
    for t in times:
        c.set_source_surface(bg, 0, 0); c.paint(); c.save(); fn(c, t); c.restore()
        d = darkness(SEG_START[n] + t)
        if d > 0: c.set_source_rgba(0.01, 0.01, 0.06, d); c.paint()
        surf.flush(); im = Image.frombuffer("RGBA", (WW, WH), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB")
        frames.append(im.resize((480, 270)))
    sheet = Image.new("RGB", (960, 270 * ((len(frames) + 1) // 2)))
    for i, f in enumerate(frames): sheet.paste(f, ((i % 2) * 480, (i // 2) * 270))
    sheet.save(out)

if __name__ == "__main__":
    if sys.argv[1] == "still":
        n = int(sys.argv[2]); stills(n, [float(x) for x in sys.argv[3:]], f"{OUT}/still{n}.png")
    else:
        render_seg(int(sys.argv[1]))
