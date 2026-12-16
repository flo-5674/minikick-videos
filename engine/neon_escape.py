"""Neon physics Short: a glowing ball bounces inside rotating rings with gaps and breaks out ring by ring.
Real 2D physics (gravity + reflection), every bounce plays the next note, every escape shatters a ring.
Usage: python3 neon_escape.py [--still]
"""
import sys, math
import numpy as np, cairocffi as cairo, subprocess, wave
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import Sound, ki_label_safe, SR, W, H, FPS, PI, clamp, ease

CX, CY = 540, 900
RINGS = [150, 215, 280, 345, 410, 470]          # radii, inner -> outer
SPEEDS = [1.6, -1.25, 1.0, -0.8, 0.65, -0.5]    # rad/s
GAP0 = math.radians(38)
G = 1500.0                                     # gravity px/s^2
BALL_R0 = 16
HUES = [(0.25, 0.95, 1.0), (0.55, 0.45, 1.0), (1.0, 0.35, 0.85), (1.0, 0.55, 0.25), (1.0, 0.9, 0.3), (0.4, 1.0, 0.55)]
TAIL_END = 2.4

# ---------------------------------------------------------------- simulate
def simulate(max_t=40.0, dt=1 / 600):
    x, y = CX + 30.0, CY - 40.0; vx, vy = 420.0, -150.0
    r = BALL_R0; ring = 0; t = 0.0; stuck = 0.0
    frames, hits, breaks = [], [], []
    step = int(round(1 / FPS / dt)); n = 0
    rot0 = [0.0] * len(RINGS)
    while t < max_t:
        vy += G * dt; x += vx * dt; y += vy * dt
        if ring < len(RINGS):
            R = RINGS[ring]; dx, dy = x - CX, y - CY; d = math.hypot(dx, dy)
            gap = GAP0 + math.radians(4) * max(0, stuck - 3.5)        # slowly widen if a ring holds too long
            ang = (math.atan2(dy, dx) - (rot0[ring] + SPEEDS[ring] * t)) % (2 * PI)
            in_gap = ang < gap / 2 or ang > 2 * PI - gap / 2
            if d + r >= R and not in_gap:
                nx, ny = dx / d, dy / d; dot = vx * nx + vy * ny
                if dot > 0:
                    vx -= 2 * dot * nx; vy -= 2 * dot * ny
                    sp = math.hypot(vx, vy); target = max(sp * 1.0, 900)          # keep it lively
                    vx, vy = vx / sp * target, vy / sp * target
                    x, y = CX + nx * (R - r - 0.5), CY + ny * (R - r - 0.5)
                    hits.append((t, ring)); r = min(r + 0.6, 34)
            elif d - r > R:   # escaped this ring
                breaks.append((t, ring, math.atan2(dy, dx))); ring += 1; stuck = 0.0
                if ring == len(RINGS): break_t = t
        stuck += dt; t += dt; n += 1
        if n % step == 0: frames.append((x, y, r, ring))
        if ring == len(RINGS) and t > breaks[-1][0] + TAIL_END: break
    return frames, hits, breaks

FRAMES, HITS, BREAKS = simulate()
TOTAL = len(FRAMES) / FPS
BREAK_T = {b[1]: b[0] for b in BREAKS}
ESCAPE_T = BREAKS[-1][0] if len(BREAKS) == len(RINGS) else TOTAL

# ---------------------------------------------------------------- drawing
def glow_stroke(c, col, width, alpha=1.0):
    for w, a in [(width * 5, 0.06), (width * 3, 0.12), (width * 1.8, 0.25), (width, 1.0)]:
        c.set_source_rgba(*col, a * alpha); c.set_line_width(w); c.stroke_preserve()
    c.new_path()

def draw(c, i):
    t = i / FPS
    g = cairo.RadialGradient(CX, CY, 50, CX, CY, 1200); g.add_color_stop_rgb(0, 0.06, 0.05, 0.13); g.add_color_stop_rgb(1, 0.01, 0.01, 0.03)
    c.set_source(g); c.paint()
    # subtle star dust
    rng = np.random.default_rng(1)
    for k in range(80):
        x, y = rng.uniform(0, W), rng.uniform(0, H); c.set_source_rgba(1, 1, 1, 0.12 + 0.1 * math.sin(t * 2 + k)); c.arc(x, y, 1.6, 0, 2 * PI); c.fill()
    x, y, r, ring = FRAMES[min(i, len(FRAMES) - 1)]
    # rings
    for k, R in enumerate(RINGS):
        col = HUES[k]
        bt = BREAK_T.get(k)
        if bt is not None and t >= bt:
            p = (t - bt) / 1.2
            if p < 1:   # shatter: arc fragments fly outward, spin and fade
                for j in range(18):
                    a0 = j * 2 * PI / 18 + SPEEDS[k] * bt + p * (0.6 if j % 2 else -0.6)
                    rad = R + p * (180 + 70 * (j % 3))
                    c.arc(CX, CY, rad, a0, a0 + 2 * PI / 18 * 0.6 * (1 - 0.5 * p))
                    glow_stroke(c, col, 7 * (1 - 0.5 * p), 1 - p)
            continue
        rot = SPEEDS[k] * t; gap = GAP0
        hit_flash = max([0] + [1 - (t - ht) / 0.25 for (ht, hk) in HITS if hk == k and 0 <= t - ht < 0.25])
        c.arc(CX, CY, R, rot + gap / 2, rot + 2 * PI - gap / 2)
        glow_stroke(c, tuple(min(1, v + 0.5 * hit_flash) for v in col), 7 + 4 * hit_flash, 0.55 if k > ring else 1.0)
    # trail
    for j in range(1, 16):
        jj = max(0, i - j * 1); tx, ty, tr, _ = FRAMES[min(jj, len(FRAMES) - 1)]
        a = (1 - j / 16) * 0.35; col = HUES[min(ring, len(HUES) - 1)]
        c.set_source_rgba(*col, a); c.arc(tx, ty, tr * (1 - j / 22), 0, 2 * PI); c.fill()
    # ball with glow
    col = HUES[min(ring, len(HUES) - 1)]
    gl = cairo.RadialGradient(x, y, 0, x, y, r * 4); gl.add_color_stop_rgba(0, *col, 0.55); gl.add_color_stop_rgba(1, *col, 0)
    c.set_source(gl); c.arc(x, y, r * 4, 0, 2 * PI); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(x, y, r, 0, 2 * PI); c.fill()
    # ring counter: small dots at the top (how many rings are left)
    for k in range(len(RINGS)):
        alive = k >= ring
        c.set_source_rgba(*HUES[k], 0.9 if alive else 0.15); c.arc(CX - 125 + k * 50, 300, 11, 0, 2 * PI); c.fill()
    # final escape flash
    if t >= ESCAPE_T:
        p = (t - ESCAPE_T) / 0.6
        if p < 1: c.set_source_rgba(1, 1, 1, 0.5 * (1 - p)); c.paint()
        for j in range(40):
            a = j * 2 * PI / 40; d = (t - ESCAPE_T) * (500 + (j % 5) * 120)
            c.set_source_rgba(*HUES[j % 6], max(0, 1 - (t - ESCAPE_T) / 2.2)); c.arc(x + math.cos(a) * d, y + math.sin(a) * d, 5, 0, 2 * PI); c.fill()
    # seamless loop: fade to the start frame
    if t > TOTAL - 0.5: c.set_source_rgba(0.02, 0.02, 0.05, (t - (TOTAL - 0.5)) / 0.5 * 0.9); c.paint()

# ---------------------------------------------------------------- sound
def bell(f, d=1.4):
    x = np.arange(int(SR * d)) / SR
    s = (np.sin(2 * PI * f * x) + 0.4 * np.sin(2 * PI * 2.01 * f * x) + 0.15 * np.sin(2 * PI * 3.98 * f * x)) * np.exp(-x * 3.2)
    return s.astype(np.float32)

def build_sound():
    S = Sound(TOTAL)
    # chord progression C - Am - F - G, notes cycle through the current chord (pentatonic-ish arpeggio)
    prog = [[60, 64, 67, 72, 76], [57, 60, 64, 69, 72], [53, 57, 60, 65, 69], [55, 59, 62, 67, 71]]
    for n, (ht, k) in enumerate(HITS):
        ch = prog[(n // 8) % 4]; m = ch[n % 5] + 12
        S.add(bell(440 * 2 ** ((m - 69) / 12)), ht, 0.22)
    # soft pad underneath, follows the same progression every 4 s
    for b in range(int(TOTAL // 4) + 1):
        ch = prog[b % 4]; n_ = int(SR * 4.2); x = np.arange(n_) / SR; env = np.sin(np.linspace(0, PI, n_)) ** 1.5
        sig = sum(np.sin(2 * PI * 440 * 2 ** ((m - 69) / 12) * x) for m in ch[:3]) / 3
        S.add((sig * env).astype(np.float32), b * 4, 0.05)
    for (bt, k, a) in BREAKS:   # shatter: glassy noise burst + low thump
        m = int(SR * 0.6); nz = np.random.default_rng(k).normal(0, 1, m).astype(np.float32)
        nz = (nz - np.convolve(nz, np.ones(4) / 4, "same")) * np.exp(-np.arange(m) / SR * 7)
        S.add(nz, bt, 0.35); S.add(S.tone(70 + k * 8, 0.5, 7, 0.3), bt, 0.35)
        S.chime(bt + 0.02, 1046 * 2 ** (k / 6), 3, 0.04, 0.12)
    S.add(S.tone(55, 2.5, 1.2, 0.5), ESCAPE_T, 0.4); S.chime(ESCAPE_T, 1046, 8, 0.06, 0.25)
    return S

if __name__ == "__main__":
    print("sim length", round(TOTAL, 1), "s, hits", len(HITS), "breaks", [round(b[0], 1) for b in BREAKS])
    out = "/home/claude/shorts/out/Neon_Escape_Probe.mp4"
    if "--still" in sys.argv:
        from PIL import Image
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cc = cairo.Context(surf); fr = []
        for tt in [0.5] + [b[0] + 0.15 for b in BREAKS[:5]] + [ESCAPE_T + 0.4]:
            draw(cc, int(tt * FPS)); ki_label_safe(cc); surf.flush()
            fr.append(Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB").resize((216, 384)))
        s = Image.new("RGB", (216 * len(fr), 384))
        for k, f in enumerate(fr): s.paste(f, (k * 216, 0))
        s.save("/home/claude/shorts/out/neon_strip.png")
    else:
        S = build_sound(); S.write(out + ".wav")
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-i", out + ".wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                               "-af", "loudnorm=I=-14:TP=-2,alimiter=limit=0.8:level=false", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out],
                              stdin=subprocess.PIPE)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cc = cairo.Context(surf)
        for i in range(len(FRAMES)):
            draw(cc, i); ki_label_safe(cc); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
        ff.stdin.close(); ff.wait(); print("done")
