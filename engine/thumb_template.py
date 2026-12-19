"""Thumbnail (1280x720) + community post image (1080x1080) for weekly compilation 2 (26.12.2026):
Busch 1-3, Pip 1-2, Cookie Thief. Dynamic style: things jump, fly, pop."""
import sys, math, random
sys.path.insert(0, "/home/claude/shorts/engine"); sys.path.insert(0, "/home/claude/shorts/kids")
import minikick as m, animals as a, animals2 as a2, cairocffi as cairo
from brand import hill
from PIL import Image
PI = math.pi

def sparkle(c, x, y, r, col=(1, 0.95, 0.5)):
    c.save(); c.translate(x, y); c.set_source_rgb(*col)
    c.move_to(0, -r); c.curve_to(r*.15, -r*.15, r*.15, -r*.15, r, 0); c.curve_to(r*.15, r*.15, r*.15, r*.15, 0, r)
    c.curve_to(-r*.15, r*.15, -r*.15, r*.15, -r, 0); c.curve_to(-r*.15, -r*.15, -r*.15, -r*.15, 0, -r); c.fill(); c.restore()

def lines(c, x0, y0, ang, n, L, sp, w=9):
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(w)
    for i in range(n):
        off = (i - (n - 1) / 2) * sp; sx = x0 - math.sin(ang) * off; sy = y0 + math.cos(ang) * off
        l = L * (0.6 + 0.4 * ((i * 37) % 10) / 10); c.move_to(sx, sy); c.line_to(sx - math.cos(ang) * l, sy - math.sin(ang) * l); c.stroke()
    c.restore()

def scene(W, H, out, play=False):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.28, 0.60, 1.0); g.add_color_stop_rgb(1, 0.78, 0.91, 1.0)
    c.set_source(g); c.paint()
    # everything is laid out on a 1000-unit-high stage, centred horizontally
    k = min(H / 1000.0, W / 1400.0); cx = W / 2; oy = (H - 1000 * k) * 0.55
    def X(u): return cx + u * k
    def Y(v): return oy + v * k
    c.save(); c.translate(X(-60), Y(560))
    for i in range(24):
        c.save(); c.rotate(i * 2 * PI / 24 + 0.1); c.set_source_rgba(1, 1, 1, 0.14 if i % 2 else 0)
        c.move_to(0, 0); c.line_to(3000, -400); c.line_to(3000, 400); c.close_path(); c.fill(); c.restore()
    c.restore()
    random.seed(5)
    for i in range(90): c.set_source_rgba(1, 1, 1, 0.8); c.arc(random.uniform(0, W), random.uniform(0, H * 0.8), random.uniform(2, 6) * k, 0, 2 * PI); c.fill()
    c.save(); c.translate(W / 2, H / 2); c.rotate(-0.06); c.translate(-W / 2, -H / 2)
    m.cloud(c, X(-640), Y(170), 1.0 * k); m.cloud(c, X(380), Y(120), 0.8 * k)
    hill(c, X(-400), Y(900), 900 * k, 260 * k, (0.93, 0.96, 1.0)); hill(c, X(500), Y(910), 900 * k, 250 * k, (0.90, 0.94, 1.0))
    c.set_source_rgb(0.95, 0.97, 1.0); c.rectangle(-300, Y(880), W + 600, H); c.fill()
    c.restore()
    # LEFT: shaking bush, sheep pops out, chick flies up
    for v in range(3): c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(7 * k); c.arc(X(-500), Y(760), (230 + v * 30) * k, PI * 1.12, PI * 1.32); c.stroke()
    a2.sheep(c, X(-470), Y(745), 0.85 * k, 0.4, mood="surprised", blink=False, flip=True)
    a.bush(c, X(-500), Y(915), 1.05 * k, 1.0, 0.3)
    a2.chick(c, X(-330), Y(330), 1.2 * k, 0.3, mood="happy2", blink=False)
    lines(c, X(-330), Y(345), PI / 2, 3, 60 * k, 34 * k, 6 * k)
    # CENTER: Maple jumps, cookie flies
    c.set_source_rgba(0, 0, 0, 0.12); m.ellipse(c, X(-40), Y(960), 150 * k, 22 * k); c.fill()
    lines(c, X(-40), Y(880), -PI / 2, 5, 70 * k, 50 * k, 7 * k)
    c.save(); c.translate(X(-30), Y(840)); c.rotate(-0.14); m.fox(c, 0, 0, 1.75 * k, 0.0, mood="happy", blink=False, wag=0.9, look=0.6, scarf=True); c.restore()
    c.save(); c.translate(X(180), Y(300)); c.rotate(0.4)
    m.circle(c, 0, 0, 48 * k, (0.80, 0.58, 0.32)); m.circle(c, 0, 0, 41 * k, (0.90, 0.68, 0.40))
    for dx, dy in [(-0.35, -0.3), (0.3, -0.4), (0.4, 0.25), (-0.25, 0.35), (0, 0)]: m.circle(c, dx * 48 * k, dy * 48 * k, 6 * k, (0.35, 0.2, 0.1))
    c.restore(); lines(c, X(130), Y(330), -0.6, 3, 80 * k, 30 * k, 6 * k)
    # RIGHT: Pip leaps off a pink bauble with a rainbow trail, Hoot flies
    c.save(); c.translate(X(460), Y(900))
    m.circle(c, 0, -120 * k, 120 * k, (1.0, 0.45, 0.68)); c.set_source_rgba(1, 1, 1, 0.4); m.ellipse(c, -45 * k, -170 * k, 30 * k, 20 * k); c.fill()
    c.set_source_rgba(1, 1, 1, 0.85); c.rectangle(-125 * k, -132 * k, 250 * k, 12 * k); c.fill()
    c.set_source_rgb(0.85, 0.72, 0.3); c.rectangle(-28 * k, -262 * k, 56 * k, 30 * k); c.fill()
    c.restore()
    for i, col in enumerate([(1, .3, .3), (1, .65, .2), (1, .9, .3), (.4, .8, .4), (.35, .6, 1), (.65, .45, .95)]):
        c.set_source_rgba(*col, 0.85); c.set_line_width(14 * k); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.arc(X(560), Y(700), (150 - i * 14) * k, PI * 1.05, PI * 1.55); c.stroke()
    c.save(); c.translate(X(600), Y(560)); c.rotate(-0.35); a.chameleon(c, 0, 0, 0.75 * k, 0.0, col=(0.42, 0.78, 0.36), mood="happy2", blink=False, flip=True); c.restore()
    c.save(); c.translate(X(300), Y(560)); c.rotate(0.15); m.owl(c, 0, 0, 1.25 * k, 0.0, mood="surprised", blink=False, flap=1.0, look=0.5); c.restore()
    lines(c, X(150), Y(420), 0.3, 3, 90 * k, 40 * k, 7 * k)
    for (u, v, r) in [(-600, 400, 18), (-200, 220, 14), (700, 380, 20), (520, 250, 14), (40, 150, 16)]: sparkle(c, X(u), Y(v), r * k)
    if play:
        c.save(); c.translate(X(560), Y(150)) if oy == 0 else c.translate(W * 0.80, H * 0.14)
        c.set_source_rgba(0, 0, 0, 0.18); c.arc(0, 10 * k, 100 * k, 0, 2 * PI); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(0, 0, 100 * k, 0, 2 * PI); c.fill()
        c.set_source_rgb(1, 0.62, 0.15); c.arc(0, 0, 86 * k, 0, 2 * PI); c.fill()
        c.set_source_rgb(1, 1, 1); c.move_to(-26 * k, -46 * k); c.line_to(52 * k, 0); c.line_to(-26 * k, 46 * k); c.close_path(); c.fill()
        c.restore()
    s.write_to_png("/tmp/_t.png")
    im = Image.open("/tmp/_t.png").convert("RGB"); im.resize((W // 2, H // 2), Image.LANCZOS).save(out)

scene(2560, 1440, "Thumbnail_Rueckblick_2.png")
scene(2160, 2160, "Beitrag_Rueckblick_2.png", play=True)
