import sys, math, random
sys.path.insert(0, "/home/claude/shorts/engine")
import minikick as m, animals as a, cairocffi as cairo
from brand import hill
from PIL import Image
PI = math.pi; W, H = 2560, 1440
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.28, 0.62, 1.0); g.add_color_stop_rgb(1, 0.75, 0.90, 1.0)
c.set_source(g); c.paint()
c.save(); c.translate(W * 0.42, H * 0.55)
for k in range(24):
    c.save(); c.rotate(k * 2 * PI / 24 + 0.1); c.set_source_rgba(1, 1, 1, 0.14 if k % 2 else 0.0)
    c.move_to(0, 0); c.line_to(2400, -320); c.line_to(2400, 320); c.close_path(); c.fill(); c.restore()
c.restore()
# tilted world (dynamic horizon)
c.save(); c.translate(W / 2, H / 2); c.rotate(-0.07); c.translate(-W / 2, -H / 2)
m.cloud(c, 300, 260, 1.5); m.cloud(c, 1900, 170, 1.1)
hill(c, 2150, 1300, 1000, 470, (0.93, 0.96, 1.0)); hill(c, 500, 1330, 1200, 320, (0.58, 0.84, 0.47))
c.set_source_rgb(0.52, 0.80, 0.42); c.rectangle(-400, 1300, W + 800, 600); c.fill()
hill(c, 1280, 1330, 1700, 90, (0.52, 0.80, 0.42))
m.snowman(c, 2330, 1250, 0.95, scarf=True, nose=True, hat=True)
c.restore()
def speed_lines(x0, y0, ang, n, length, spread, col=(1, 1, 1, 0.75), w=10):
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgba(*col); c.set_line_width(w)
    for i in range(n):
        off = (i - (n - 1) / 2) * spread
        sx = x0 - math.sin(ang) * off; sy = y0 + math.cos(ang) * off
        L = length * (0.6 + 0.4 * ((i * 37) % 10) / 10)
        c.move_to(sx, sy); c.line_to(sx - math.cos(ang) * L, sy - math.sin(ang) * L); c.stroke()
    c.restore()
# the star zooms in with a comet trail
for k in range(14):
    t = k / 14; c.set_source_rgba(1, 0.92, 0.45, 0.35 * (1 - t)); c.arc(1350 - 60 * k, 300 + 26 * k, 70 * (1 - t * 0.6), 0, 2 * PI); c.fill()
m.star(c, 1370, 290, 135, 0.4, face=True, glow=1.8)
# balloon blown away by the wind
c.save(); c.translate(520, 470); c.rotate(-0.35); m.balloon(c, 0, 0, 140, 180, 430, (0.95, 0.25, 0.30)); c.restore()
speed_lines(700, 430, PI - 0.25, 4, 170, 60, w=9)
# ground shadow under jumping Maple, speed lines, Maple mid-jump
c.set_source_rgba(0, 0, 0, 0.12); m.ellipse(c, 950, 1345, 210, 30); c.fill()
speed_lines(990, 1235, -PI / 2, 5, 100, 70, w=9)
c.save(); c.translate(980, 1180); c.rotate(-0.16); m.fox(c, 0, 0, 2.45, 0.0, mood="happy", blink=False, wag=0.9, look=0.5); c.restore()
# Hoot flying in, wings up
c.save(); c.translate(1720, 860); c.rotate(0.18); m.owl(c, 0, 0, 2.05, 0.0, mood="surprised", blink=False, flap=1.0, look=-0.5); c.restore()
speed_lines(1980, 620, PI + 0.5, 4, 220, 60)
# apple bouncing (arc trail) and gift popping open with sparkles
c.save(); c.set_line_width(8); c.set_dash([4, 26]); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgba(1, 1, 1, 0.9)
c.move_to(160, 1330); c.curve_to(220, 1000, 330, 980, 390, 1120); c.stroke(); c.restore()
m.apple(c, 420, 1170, 78)
m.gift(c, 2020, 1390, 1.55, lid_open=0.7)
for (x, y, r) in [(1930, 1010, 30), (2120, 970, 38), (2050, 900, 22), (2200, 1060, 24)]:
    c.save(); c.translate(x, y); c.set_source_rgba(1, 0.95, 0.5, 1)
    c.move_to(0, -r); c.curve_to(r*.15, -r*.15, r*.15, -r*.15, r, 0); c.curve_to(r*.15, r*.15, r*.15, r*.15, 0, r)
    c.curve_to(-r*.15, r*.15, -r*.15, r*.15, -r, 0); c.curve_to(-r*.15, -r*.15, -r*.15, -r*.15, 0, -r); c.fill(); c.restore()
# confetti
random.seed(3)
for i in range(60):
    x, y = random.uniform(0, W), random.uniform(0, H * 0.75)
    if 700 < x < 1250 and y > 350: continue
    c.save(); c.translate(x, y); c.rotate(random.uniform(0, PI))
    c.set_source_rgb(*[(1, .4, .45), (1, .85, .3), (.4, .7, 1), (.55, .85, .45), (.8, .5, 1)][i % 5]); c.rectangle(-12, -5, 24, 10); c.fill(); c.restore()
s.write_to_png("/tmp/thumb_big.png")
im = Image.open("/tmp/thumb_big.png").convert("RGB").resize((1280, 720), Image.LANCZOS)
im.save("Minikick_Thumbnail_Wochenrueckblick_1.jpg", quality=92)
im.resize((320, 180), Image.LANCZOS).save("/tmp/thumb_small.png")
