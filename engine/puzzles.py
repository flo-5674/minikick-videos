"""Puzzle Shorts for ages 8-12: strong hook in second 1, countdown, reveal, loop-friendly ending.
Usage: python3 puzzles.py N [--still]   N = 1 odd one out, 2 paths, 3 math riddle
"""
import sys, math
sys.path.insert(0, "/home/claude/shorts/engine")
from minikick import *

def text(c, s, x, y, size, col=(1, 1, 1), outline=(0.12, 0.10, 0.25), k=1.0, align="c"):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    e = c.text_extents(s); ox = -e[4] / 2 - e[0] if align == "c" else 0
    c.move_to(ox, e[3] / 2); c.text_path(s)
    src(c, outline); c.set_line_width(size * 0.16); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    src(c, col); c.fill(); c.restore()

def bg_grad(c, top, bot):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot); c.set_source(g); c.paint()
    for i in range(14):   # soft confetti dots
        r_ = np.random.default_rng(i); circle(c, r_.uniform(0, W), r_.uniform(0, H), r_.uniform(6, 16), (1, 1, 1, 0.08))

def timer_bar(c, t, start, dur, y=395):
    if not (start <= t < start + dur + 0.3): return
    p = clamp((t - start) / dur); w = 760
    rrect(c, 160, y, w, 34, 17); src(c, (1, 1, 1, 0.35)); c.fill()
    col = (0.30, 0.80, 0.40) if p < 0.6 else ((1, 0.75, 0.2) if p < 0.85 else (0.95, 0.3, 0.3))
    rrect(c, 160, y, max(34, w * (1 - p)), 34, 17); src(c, col); c.fill()
    n = max(1, int(math.ceil(dur - (t - start))))
    if t < start + dur: text(c, str(n), 540, y + 110, 120, (1, 1, 1), k=pop_scale(t, start + (dur - n), start + dur - n + 1))

def ticks(S, start, dur):
    for k in range(int(dur)):
        S.add(S.tone(1200 if k < dur - 2 else 1600, 0.08, 40, 0.1), start + k, 0.25)
        S.add(S.tone(800, 0.08, 40, 0.1), start + k + 0.5, 0.12)

def beat(S, total, notes, bpm_beat=0.3, gain=0.5):
    S.music(notes, beat=bpm_beat, style="pluck", gain=gain)
    for k in range(int(total / (bpm_beat * 2))):   # soft kick
        x = np.arange(int(SR * 0.15)) / SR; S.add(np.sin(2 * PI * (90 - 200 * x) * x) * np.exp(-x * 25), k * bpm_beat * 2, 0.18)

def render_screen(total, draw, S, out):
    S.write(out + ".wav")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", out + ".wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                           "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-15:TP=-2,alimiter=limit=0.8:level=false", "-c:a", "aac", "-b:a", "160k",
                           "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    for n in range(int(total * FPS)):
        t = n / FPS; draw(c, t); ki_label_safe(c); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()

def stills_screen(draw, times, out):
    from PIL import Image, ImageDraw
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf); fr = []
    for t in times:
        draw(c, t); ki_label_safe(c); surf.flush()
        im = Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB")
        d = ImageDraw.Draw(im, "RGBA"); d.rectangle((0, H - 480, W, H), fill=(255, 0, 0, 50)); d.rectangle((W - 150, 1350, W, H), fill=(255, 0, 0, 50))
        fr.append(im.resize((270, 480)))
    s = Image.new("RGB", (270 * len(fr), 480))
    for i, f in enumerate(fr): s.paste(f, (i * 270, 0))
    s.save(out)

# ======================================================== 1: find the odd one out
P1_TOTAL = 11.0; ODD = (3, 4)
def p1(c, t):
    bg_grad(c, (0.35, 0.30, 0.75), (0.85, 0.45, 0.70))
    text(c, "Find the odd one out!", 540, 300, 74, (1, 0.9, 0.3))
    reveal = t >= 6.2
    for r in range(6):
        for q in range(5):
            x = 115 + q * 170; y = 640 + r * 150
            k = pop_scale(t, 0.05 * (r * 5 + q) * 0.25, 99)
            if k <= 0: continue
            odd = (q, r) == ODD
            c.save(); c.translate(x, y); c.scale(k, k)
            owl(c, 0, 72, 0.5, 0.0, mood="happy", blink=odd, flap=0)
            c.restore()
            if reveal and not odd: rrect(c, x - 80, y - 75, 160, 145, 20); c.set_source_rgba(0.1, 0.05, 0.2, 0.55 * seg(t, 6.2, 6.6)); c.fill()
    if reveal:
        x = 115 + ODD[0] * 170; y = 640 + ODD[1] * 150
        a = seg(t, 6.2, 6.6); c.set_line_width(12); src(c, (1, 0.25, 0.3, a)); c.arc(x, y - 5, 82 + 6 * math.sin(t * 8), 0, 2 * PI); c.stroke()
        text(c, "Eyes closed!", 540, 470, 66, (1, 1, 1), k=pop_scale(t, 6.5, 99))
        text(c, "Did you find it in time?", 540, 395, 50, (1, 0.9, 0.3), k=pop_scale(t, 7.4, 99))
    timer_bar(c, t, 1.0, 5.0)
    if t > P1_TOTAL - 0.6:   # flash to the start for a smooth loop
        c.set_source_rgba(1, 1, 1, (t - (P1_TOTAL - 0.6)) / 0.6 * 0.8); c.paint()

def p1_sound():
    S = Sound(P1_TOTAL); beat(S, P1_TOTAL, [72, 76, 79, 76, 74, 77, 81, 77], 0.3, 0.45)
    S.pop(0.0, 0.35); S.chime(0.05, 1318, 3, 0.05, 0.2); ticks(S, 1.0, 5); S.ding(6.2, 0.35); S.chime(6.3, 1046, 6, 0.06, 0.25)
    S.whoosh(P1_TOTAL - 0.7, 0.7, 0.2); return S

# ======================================================== 2: who gets the star?
P2_TOTAL = 13.0
TOPS = [(220, 640), (540, 640), (860, 640)]
BOTS = [(220, 1300), (540, 1300), (860, 1300)]
# path control points: start -> end index; each is a list of cubic segments
PATHS = {
    0: [((220, 700), (220, 820), (720, 780), (700, 900)), ((700, 900), (680, 1040), (180, 980), (230, 1100)), ((230, 1100), (280, 1200), (860, 1150), (860, 1240))],
    1: [((540, 700), (540, 800), (900, 820), (840, 920)), ((840, 920), (760, 1020), (300, 1000), (380, 1110)), ((380, 1110), (450, 1200), (220, 1180), (220, 1240))],
    2: [((860, 700), (860, 800), (300, 830), (330, 930)), ((330, 930), (360, 1030), (880, 1020), (800, 1120)), ((800, 1120), (720, 1200), (540, 1170), (540, 1240))],
}
ANSWER = 0   # Maple gets the star

def bez(p0, p1, p2, p3, u):
    a = (1 - u) ** 3; b = 3 * (1 - u) ** 2 * u; cc = 3 * (1 - u) * u * u; d = u ** 3
    return (a * p0[0] + b * p1[0] + cc * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + cc * p2[1] + d * p3[1])

def path_point(segs, u):
    n = len(segs); i = min(n - 1, int(u * n)); return bez(*segs[i], u * n - i)

def p2(c, t):
    bg_grad(c, (0.25, 0.55, 0.85), (0.55, 0.85, 0.75))
    text(c, "Who gets the star?", 540, 300, 80, (1, 0.9, 0.3))
    for i, segs in PATHS.items():
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(16)
        hl = t >= 6.3 and i == ANSWER
        src(c, (1, 0.85, 0.2) if hl else (0.20, 0.20, 0.35, 0.85 if t < 6.3 or hl else 0.35))
        c.move_to(*segs[0][0])
        for (p0, a, b, p3) in segs: c.curve_to(*a, *b, *p3)
        c.stroke()
    # characters at the top
    fox(c, TOPS[0][0], TOPS[0][1] - 10, 0.42, t, mood=("happy2" if t >= 9 else "happy"))
    owl(c, TOPS[1][0], TOPS[1][1] - 10, 0.42, t, mood=("sad" if t >= 9 else "happy"))
    snowman(c, TOPS[2][0], TOPS[2][1] + 10, 0.36, smile=True, nose=True)
    # ends: puddle, rock, star
    src(c, (0.35, 0.55, 0.85)); ellipse(c, BOTS[0][0], BOTS[0][1] + 20, 80, 26); c.fill()
    src(c, (0.55, 0.52, 0.50)); ellipse(c, BOTS[1][0], BOTS[1][1] + 10, 70, 45); c.fill(); src(c, (0.65, 0.62, 0.60)); ellipse(c, BOTS[1][0] - 15, BOTS[1][1], 40, 22); c.fill()
    star(c, BOTS[2][0] - 320 if False else 540 + 320, BOTS[2][1] + 10, 55, t, face=True, glow=1.0)
    # traveller dot on the answer path
    if t >= 6.3:
        u = seg(t, 6.3, 8.8); x, y = path_point(PATHS[ANSWER], u)
        circle(c, x, y, 22, (1, 0.3, 0.3)); circle(c, x, y, 10, (1, 1, 1))
    if t >= 8.8:
        sparkle_burst(c, 860, 1310, t, 8.8, 1.2, 12, 150)
        text(c, "Maple the fox!", 540, 470, 66, (1, 1, 1), k=pop_scale(t, 8.9, 99))
    timer_bar(c, t, 1.0, 5.0, y=380)
    if t > P2_TOTAL - 0.6: c.set_source_rgba(1, 1, 1, (t - (P2_TOTAL - 0.6)) / 0.6 * 0.8); c.paint()

def p2_sound():
    S = Sound(P2_TOTAL); beat(S, P2_TOTAL, [67, 71, 74, 79, 76, 74, 71, 74], 0.3, 0.45)
    S.pop(0.0, 0.35); S.chime(0.05, 1046, 3, 0.05, 0.2); ticks(S, 1.0, 5); S.whoosh(6.3, 2.5, 0.2)
    S.chime(8.8, 1046, 6, 0.06, 0.3); S.whoosh(P2_TOTAL - 0.7, 0.7, 0.2); return S

# ======================================================== 3: picture math riddle
P3_TOTAL = 18.0
def icon(c, kind, x, y, s=1.0):
    if kind == "apple": apple(c, x, y + 8 * s, 42 * s)
    elif kind == "star": star(c, x, y, 46 * s, 0.0, face=False, glow=0.3)
    else: owl(c, x, y + 58 * s, 0.33 * s, 0.0, blink=False)

def eq(c, items, result, y, k):
    if k <= 0: return
    c.save(); c.translate(540, y); c.scale(k, k); c.translate(-540, -y)
    rrect(c, 70, y - 80, 940, 160, 40); src(c, (1, 1, 1, 0.9)); c.fill()
    x = 160
    for i, it in enumerate(items):
        if it in ("+", "×", "="): text(c, it, x, y, 70, (0.25, 0.2, 0.45), outline=(1, 1, 1)); x += 95
        else: icon(c, it, x, y); x += 120
    text(c, result, 900, y, 80, (0.9, 0.25, 0.35) if result == "?" else (0.25, 0.2, 0.45), outline=(1, 1, 1))
    c.restore()

def p3(c, t):
    bg_grad(c, (0.95, 0.55, 0.35), (0.95, 0.35, 0.55))
    text(c, "Can you solve it?", 540, 300, 82, (1, 0.95, 0.4))
    eq(c, ["apple", "+", "apple", "+", "apple", "="], "30", 560, pop_scale(t, 0.15, 99))
    eq(c, ["apple", "+", "star", "+", "star", "="], "20", 760, pop_scale(t, 0.45, 99))
    eq(c, ["star", "+", "owl", "="], "13", 960, pop_scale(t, 0.75, 99))
    eq(c, ["owl", "+", "apple", "×", "star", "="], "?" if t < 11.5 else "58", 1160, pop_scale(t, 1.05, 99))
    timer_bar(c, t, 2.0, 8.0, y=380)
    if t >= 10.2:   # solution chips
        for i, (kind, val) in enumerate([("apple", "10"), ("star", "5"), ("owl", "8")]):
            k = pop_scale(t, 10.2 + i * 0.35, 99); x = 230 + i * 310
            if k <= 0: continue
            c.save(); c.translate(x, 450); c.scale(k, k)
            rrect(c, -120, -55, 240, 110, 30); src(c, (1, 1, 1, 0.95)); c.fill(); icon(c, kind, -45, 0, 0.8)
            text(c, "= " + val, 45, 0, 50, (0.25, 0.2, 0.45), outline=(1, 1, 1)); c.restore()
    if t >= 11.5:
        text(c, "× comes first!  8 + 50 = 58", 540, 1290, 50, (1, 1, 1), k=pop_scale(t, 12.0, 99))
        sparkle_burst(c, 900, 1160, t, 11.5, 1.2, 12, 140)
    if t > P3_TOTAL - 0.6: c.set_source_rgba(1, 1, 1, (t - (P3_TOTAL - 0.6)) / 0.6 * 0.8); c.paint()

def p3_sound():
    S = Sound(P3_TOTAL); beat(S, P3_TOTAL, [72, 74, 76, 79, 76, 74, 72, 67], 0.3, 0.42)
    for k in range(4): S.pop(0.15 + k * 0.3, 0.25)
    ticks(S, 2.0, 8); S.ding(10.2, 0.3)
    for i in range(3): S.pop(10.2 + i * 0.35, 0.2)
    S.chime(11.5, 1046, 6, 0.06, 0.3); S.whoosh(P3_TOTAL - 0.7, 0.7, 0.2); return S

EPS = {1: (P1_TOTAL, p1, p1_sound, "Puzzle_1_Odd_one_out"), 2: (P2_TOTAL, p2, p2_sound, "Puzzle_2_Who_gets_the_star"),
       3: (P3_TOTAL, p3, p3_sound, "Puzzle_3_Picture_math")}
if __name__ == "__main__":
    n = int(sys.argv[1]); total, fn, snd, name = EPS[n]
    import os; os.makedirs("/home/claude/shorts/out/puzzles", exist_ok=True)
    if "--still" in sys.argv:
        times = {1: [0.4, 3, 7.5], 2: [0.4, 3, 7.5, 10], 3: [0.6, 5, 10.8, 13]}[n]
        stills_screen(fn, times, f"/home/claude/shorts/out/puzzles/{name}.png")
    else:
        render_screen(total, fn, snd(), f"/home/claude/shorts/out/puzzles/{name}.mp4")
