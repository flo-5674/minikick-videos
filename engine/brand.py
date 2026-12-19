import sys, math, random
sys.path.insert(0, "/home/claude/shorts/engine")
import minikick as m, animals as a, cairocffi as cairo
PI = math.pi
FONT = "Fredoka"
LETTER_COLS = [(1, 0.45, 0.25), (1, 0.75, 0.15), (0.35, 0.78, 0.35), (0.25, 0.62, 0.95),
               (0.70, 0.45, 0.92), (1, 0.42, 0.60), (1, 0.62, 0.15), (0.20, 0.75, 0.75)]

def logo(c, cx, cy, size, text="Minikick"):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    adv = [c.text_extents(ch)[4] * 0.97 for ch in text]
    x = cx - sum(adv) / 2
    for pas in range(3):
        xx = x
        for i, ch in enumerate(text):
            c.save(); c.translate(xx + adv[i] / 2, cy + math.sin(i * 1.3) * size * 0.06)
            c.rotate(0.07 * math.sin(i * 2.1 + 0.5))
            e = c.text_extents(ch); c.move_to(-e[4] / 2, size * 0.35); c.text_path(ch)
            c.set_line_join(cairo.LINE_JOIN_ROUND)
            if pas == 0:   # shadow + dark rim
                c.save(); c.translate(0, size * 0.06); c.set_source_rgba(0.1, 0.1, 0.25, 0.35)
                c.set_line_width(size * 0.26); c.stroke(); c.restore()
                c.move_to(-e[4] / 2, size * 0.35); c.text_path(ch)
                c.set_source_rgb(0.18, 0.16, 0.35); c.set_line_width(size * 0.22); c.stroke()
            elif pas == 1:
                c.set_source_rgb(1, 1, 1); c.set_line_width(size * 0.13); c.stroke()
            else:
                g = cairo.LinearGradient(0, -size * 0.4, 0, size * 0.4)
                col = LETTER_COLS[i % len(LETTER_COLS)]
                g.add_color_stop_rgb(0, *[min(1, v * 1.15 + 0.08) for v in col]); g.add_color_stop_rgb(1, *[v * 0.85 for v in col])
                c.set_source(g); c.fill()
                c.set_source_rgba(1, 1, 1, 0.55); m.ellipse(c, -e[4] * 0.12, -size * 0.12, size * 0.07, size * 0.035); c.fill()
            c.restore(); xx += adv[i]

def pill_text(c, cx, cy, txt, size, bg=(1, 1, 1, 0.92), fg=(0.22, 0.2, 0.42)):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    e = c.text_extents(txt); w, h = e[4] + size * 1.2, size * 1.6
    c.set_source_rgba(0.1, 0.1, 0.3, 0.18); m.rrect(c, cx - w / 2, cy - h / 2 + 7, w, h, h / 2); c.fill()
    c.set_source_rgba(*bg); m.rrect(c, cx - w / 2, cy - h / 2, w, h, h / 2); c.fill()
    c.set_source_rgb(*fg); c.move_to(cx - e[4] / 2 - e[0], cy + size * 0.36); c.show_text(txt)

def sky(c, W, H, top=(0.42, 0.76, 1.0), bot=(0.80, 0.93, 1.0)):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    c.set_source(g); c.paint()

def sun(c, x, y, r, rays=16):
    c.save(); c.translate(x, y)
    for k in range(rays):
        c.save(); c.rotate(k * 2 * PI / rays)
        c.set_source_rgba(1, 0.92, 0.45, 0.35); c.move_to(r * 1.15, -r * 0.18); c.line_to(r * 2.2, 0); c.line_to(r * 1.15, r * 0.18); c.close_path(); c.fill()
        c.restore()
    m.circle(c, 0, 0, r, (1, 0.86, 0.3)); m.circle(c, 0, 0, r * 0.8, (1, 0.92, 0.45))
    c.restore()

def hill(c, cx, cy, rx, ry, col):
    c.save(); c.translate(cx, cy); c.scale(rx, ry); c.arc(0, 0, 1, PI, 2 * PI); c.restore(); c.close_path(); c.set_source_rgb(*col); c.fill()

def flowers(c, W, y0, y1, n, seed):
    random.seed(seed)
    for i in range(n):
        x, y = random.uniform(0, W), random.uniform(y0, y1)
        c.set_source_rgb(*[(1, .7, .82), (1, .95, .55), (.85, .9, 1), (1, 1, 1)][i % 4])
        r = random.uniform(6, 10)
        for k in range(5):
            an = k * 2 * PI / 5; c.arc(x + r * 1.4 * math.cos(an), y + r * 1.4 * math.sin(an), r, 0, 6.3); c.fill()
        c.set_source_rgb(1, .72, .25); c.arc(x, y, r * 0.8, 0, 6.3); c.fill()

# ------------------------------------------------------------- BANNER 2560x1440
def banner(out):
    W, H = 2560, 1440
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    sky(c, W, H)
    sun(c, 2250, 260, 110)
    for (x, y, sc) in [(250, 300, 1.3), (700, 170, 0.9), (1650, 230, 1.1), (2000, 520, 0.8), (380, 620, 0.7)]:
        m.cloud(c, x, y, sc)
    hill(c, 420, 1080, 1000, 330, (0.55, 0.82, 0.45)); hill(c, 2200, 1090, 1100, 340, (0.50, 0.78, 0.42))
    hill(c, 1280, 1150, 1500, 260, (0.62, 0.86, 0.48))
    c.set_source_rgb(0.56, 0.82, 0.44); c.rectangle(0, 1080, W, H); c.fill()
    flowers(c, W, 1000, H - 20, 90, 3)
    # outer decoration (visible on TV/desktop only)
    m.tree(c, 150, 1120, 1.3); m.tree(c, 2420, 1130, 1.2)
    a.bush(c, 380, 1110, 1.1)
    # ---- safe area x 507-2053, y 508-931
    logo(c, 1280, 640, 185)
    pill_text(c, 1280, 815, "Funny cartoon stories without words", 40)
    # left: Maple & Hoot
    m.fox(c, 655, 928, 0.80, 0.0, mood="happy", blink=False, wag=0.25, look=0.5, flip=True)
    m.owl(c, 860, 928, 0.60, 0.0, mood="happy", blink=False, flap=0.45, look=0.4)
    m.star(c, 760, 560, 32, 0.4, face=True, glow=1.2)
    # right: Pip on mushroom, Fips frog with a fly
    a.mushroom(c, 1760, 930, 0.72)
    a.chameleon(c, 1745, 930 - 0.72 * 282, 0.52, 0.0, col=(0.40, 0.78, 0.35), blink=False, flip=True, look=-0.6)
    a.frog(c, 1965, 930, 0.70, 0.0, mood="happy", blink=False, flip=True)
    a.fly(c, 2000, 700, 0.8, 0.3)
    s.write_to_png(out)
    return s

# ------------------------------------------------------------- AVATAR 800x800
def avatar(out, S=800):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(s)
    g = cairo.RadialGradient(S / 2, S * 0.45, 20, S / 2, S / 2, S * 0.72)
    g.add_color_stop_rgb(0, 0.62, 0.86, 1.0); g.add_color_stop_rgb(1, 0.25, 0.55, 0.95)
    c.set_source(g); c.paint()
    c.save(); c.translate(S / 2, S * 0.55)
    for k in range(18):   # sunburst
        c.save(); c.rotate(k * 2 * PI / 18)
        c.set_source_rgba(1, 1, 1, 0.10); c.move_to(0, 0); c.line_to(S, -S * 0.09); c.line_to(S, S * 0.09); c.close_path(); c.fill()
        c.restore()
    c.restore()
    hill(c, S / 2, S * 1.0, S * 0.75, S * 0.17, (0.56, 0.82, 0.44))
    sc = S / 500
    fs = sc * 1.55
    m.fox(c, S * 0.50, S * 0.53 + 175 * fs, fs, 0.0, mood="happy", blink=False, wag=0.3, look=0.0)
    m.star(c, S * 0.83, S * 0.19, S * 0.065, 0.4, face=True, glow=1.1)
    s.write_to_png(out)

if __name__ == "__main__":
    banner("/home/claude/shorts/kids/Minikick_Banner_2.png")
    avatar("/home/claude/shorts/kids/Minikick_Profilbild_2.png")
