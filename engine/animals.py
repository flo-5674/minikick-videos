"""New characters: bush, cow, duck, frog + synthesized animal sounds."""
import math
import numpy as np
from minikick import *

GREEN_D = (0.20, 0.52, 0.28); GREEN_L = (0.33, 0.68, 0.35)

def bush(c, x, y, s=1.0, shake=0.0, t=0.0):
    c.save(); c.translate(x, y); c.rotate(shake * 0.06 * math.sin(t * 40)); c.scale(s * (1 + shake * 0.03 * math.sin(t * 33)), s)
    for dx, dy, r, col in [(-130, -60, 85, GREEN_D), (130, -60, 85, GREEN_D), (-70, -130, 95, GREEN_L), (60, -140, 100, GREEN_L),
                           (0, -70, 110, GREEN_L), (-150, -20, 60, GREEN_L), (150, -20, 60, GREEN_L)]:
        circle(c, dx, dy, r, col)
    for dx, dy in [(-60, -150), (40, -90), (100, -160), (-110, -70)]: circle(c, dx, dy, 9, (1, 0.6, 0.7))
    c.restore()

def cow(c, x, y, s, t, mood="happy", blink=None):
    if blink is None: blink = (t % 3.1) < 0.12
    c.save(); c.translate(x, y); c.scale(s, s)
    for sx in (-1, 1):   # horns + ears
        src(c, (0.95, 0.9, 0.75)); c.move_to(sx * 50, -150); c.curve_to(sx * 70, -200, sx * 95, -200, sx * 100, -175); c.line_to(sx * 70, -140); c.close_path(); c.fill()
        c.save(); c.translate(sx * 105, -115); c.rotate(sx * 0.4); src(c, (0.25, 0.22, 0.25)); ellipse(c, 0, 0, 42, 20); c.fill(); src(c, (1, 0.7, 0.75)); ellipse(c, 0, 0, 26, 10); c.fill(); c.restore()
    src(c, (1, 1, 1)); ellipse(c, 0, -90, 100, 95); c.fill()
    src(c, (0.2, 0.18, 0.2)); ellipse(c, -45, -140, 38, 30); c.fill(); ellipse(c, 60, -70, 26, 22); c.fill()
    src(c, (1, 0.72, 0.75)); ellipse(c, 0, -30, 80, 50); c.fill()
    src(c, (0.75, 0.4, 0.45)); ellipse(c, -28, -32, 10, 13); c.fill(); ellipse(c, 28, -32, 10, 13); c.fill()
    c.save(); c.translate(0, -105); from minikick import _eyes; _eyes(c, 40, 0, 14, mood, blink); c.restore()
    c.restore()

def duck(c, x, y, s, t, mood="happy", blink=None, flip=False, quack=0.0):
    if blink is None: blink = ((t + 1.1) % 3.4) < 0.12
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    src(c, (1, 0.85, 0.2)); ellipse(c, 0, -60, 85, 60); c.fill()                 # body
    src(c, (1, 0.78, 0.15)); ellipse(c, -20, -65, 45, 28); c.fill()               # wing
    src(c, (0.95, 0.55, 0.1)); ellipse(c, -25, -5, 20, 8); c.fill(); ellipse(c, 25, -5, 20, 8); c.fill()   # feet
    src(c, (1, 0.88, 0.25)); circle(c, 55, -150, 58, (1, 0.88, 0.25))           # head
    c.save(); c.translate(100, -140); c.rotate(-0.1)
    src(c, (0.98, 0.55, 0.1)); ellipse(c, 25, -6 - quack * 8, 38, 12); c.fill(); ellipse(c, 25, 8 + quack * 8, 34, 10); c.fill(); c.restore()
    c.save(); c.translate(62, -170); from minikick import _eyes; _eyes(c, 18, 0, 11, mood, blink); c.restore()
    circle(c, 40, -128, 10, (1, 0.5, 0.5, 0.45))
    c.restore()

def frog(c, x, y, s, t, mood="happy", blink=None, flip=False):
    if blink is None: blink = ((t + 0.6) % 2.9) < 0.12
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    src(c, (0.35, 0.72, 0.30)); ellipse(c, -55, -10, 35, 16); c.fill(); ellipse(c, 55, -10, 35, 16); c.fill()   # feet
    src(c, (0.40, 0.78, 0.35)); ellipse(c, 0, -60, 80, 60); c.fill()
    src(c, (0.80, 0.95, 0.65)); ellipse(c, 0, -45, 50, 35); c.fill()
    for sx in (-1, 1):
        circle(c, sx * 42, -118, 32, (0.40, 0.78, 0.35)); circle(c, sx * 42, -120, 22, (1, 1, 1))
        if blink or mood == "sleepy":
            src(c, DARK); c.set_line_width(5); c.arc(sx * 42, -122, 14, 0.2 * PI, 0.8 * PI); c.stroke()
        elif mood == "happy2":
            src(c, DARK); c.set_line_width(5); c.arc(sx * 42, -112, 13, 1.2 * PI, 1.8 * PI); c.stroke()
        else:
            circle(c, sx * 42, -118, 11, DARK); circle(c, sx * 42 + 4, -123, 4, (1, 1, 1))
    src(c, DARK); c.set_line_width(5); c.arc(0, -82, 32, 0.25, PI - 0.25); c.stroke()
    circle(c, -55, -72, 9, (1, 0.5, 0.55, 0.45)); circle(c, 55, -72, 9, (1, 0.5, 0.55, 0.45))
    c.restore()

# ------------------------------------------------------------------ animal sounds
def _harm(f, x, n=12, tilt=1.0):
    ph = 2 * PI * np.cumsum(f) / SR; out = np.zeros_like(x)
    for k in range(1, n + 1): out += np.sin(k * ph) / (k ** tilt)
    return out

def _formant(sig, centre, width=200):
    """crude band emphasis by mixing a smoothed and a differentiated copy"""
    k = max(3, int(SR / centre / 2)); lp = np.convolve(sig, np.ones(k) / k, "same")
    return lp - np.convolve(lp, np.ones(k * 3) / (k * 3), "same")

def moo(d=1.4):
    x = np.arange(int(SR * d)) / SR; f = 150 - 30 * (x / d) + 6 * np.sin(2 * PI * 5 * x)
    s = _harm(f, x, 14, 1.1); env = np.minimum(1, x / 0.15) * np.minimum(1, (d - x) / 0.35)
    s = s * (0.6 + 0.4 * np.minimum(1, x / 0.4)); s = 0.6 * s + 0.6 * _formant(s, 600)
    return (s * env / np.abs(s).max()).astype(np.float32)

def quack(d=0.32):
    x = np.arange(int(SR * d)) / SR; f = 560 - 180 * (x / d)
    s = _harm(f, x, 18, 0.6); s = _formant(s, 1300) * 1.5 + 0.3 * s
    env = np.minimum(1, x / 0.02) * np.exp(-x * 5)
    return (s * env / np.abs(s).max()).astype(np.float32)

def ribbit(d=0.45):
    x = np.arange(int(SR * d)) / SR; f = 330 + 40 * np.sin(2 * PI * 2 * x)
    s = _harm(f, x, 10, 0.9) * (0.5 + 0.5 * np.sign(np.sin(2 * PI * 32 * x)))
    env = np.minimum(1, x / 0.02) * np.minimum(1, (d - x) / 0.08)
    return (s * env / np.abs(s).max()).astype(np.float32)

def rumble(d=1.6):
    x = np.arange(int(SR * d)) / SR; f = 55 + 10 * np.sin(2 * PI * 3 * x)
    s = _harm(f, x, 20, 0.8); nz = np.convolve(np.random.default_rng(3).normal(0, 1, len(x)), np.ones(60) / 60, "same")
    s = s / np.abs(s).max() + 0.8 * nz / np.abs(nz).max()
    env = np.minimum(1, x / 0.3) * np.minimum(1, (d - x) / 0.3)
    return (s * env / np.abs(s).max()).astype(np.float32)

def giggle(S, at, base=900, gain=0.15):
    for k in range(5): S.add(S.tone(base + (k % 2) * 120, 0.12, 20, 0.2), at + k * 0.13, gain)

# ------------------------------------------------------------------ Pip the chameleon
PIP = (0.20, 0.72, 0.78)   # Pip's own look since 19.12.2026: turquoise + yellow dots + orange flower (not green!)
def chameleon(c, x, y, s, t, col=PIP, mood="happy", blink=None, flip=False, rainbow=0.0, look=0.0, flower=True):
    """(x, y) = feet. col = body colour (camouflage). rainbow>0 cycles through colours.
    Yellow polka dots show only in his own turquoise colour; the orange flower always stays (a hint when he hides)."""
    if blink is None: blink = ((t + 0.3) % 3.2) < 0.13
    if rainbow > 0:
        cols = [(0.95, 0.3, 0.3), (1, 0.6, 0.2), (1, 0.88, 0.25), (0.35, 0.78, 0.35), (0.3, 0.6, 0.95), (0.65, 0.4, 0.9)]
        col = cols[int(t * 10) % 6]
    dk = tuple(v * 0.75 for v in col)
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    # curled tail
    src(c, col); c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-60, -60); c.curve_to(-130, -50, -150, -120, -110, -140); c.stroke()
    c.set_line_width(18); c.arc(-108, -120, 20, -PI / 2, 1.2 * PI); c.stroke()
    # legs
    src(c, dk)
    for lx in (-40, 30): c.rectangle(lx, -30, 16, 30); c.fill(); ellipse(c, lx + 8, 0, 16, 7); c.fill()
    # body + belly stripe + crest
    src(c, col); ellipse(c, 0, -65, 80, 48); c.fill()
    src(c, dk)
    for k in range(5): circle(c, -50 + k * 24, -110 + abs(k - 2) * 4, 11, dk)
    c.set_source_rgba(1, 1, 1, 0.25); ellipse(c, 0, -45, 55, 16); c.fill()
    # head
    src(c, col); c.move_to(55, -100); c.curve_to(110, -125, 150, -90, 140, -60); c.curve_to(120, -35, 70, -35, 55, -45); c.close_path(); c.fill()
    # turret eye
    circle(c, 100, -98, 26, dk); circle(c, 100, -98, 20, (1, 1, 1))
    if blink: src(c, DARK); c.set_line_width(5); c.move_to(85, -98); c.line_to(115, -98); c.stroke()
    elif mood == "happy2": src(c, DARK); c.set_line_width(5); c.arc(100, -92, 11, 1.2 * PI, 1.8 * PI); c.stroke()
    else: circle(c, 100 + look * 7, -98, 9 if mood != "surprised" else 12, DARK); circle(c, 103 + look * 7, -102, 3, (1, 1, 1))
    src(c, DARK); c.set_line_width(4)
    if mood == "sad": c.arc(125, -45, 12, 1.2 * PI, 1.8 * PI)
    else: c.arc(118, -62, 16, 0.2, PI - 0.6)
    c.stroke()
    circle(c, 96, -62, 8, (1, 0.5, 0.55, 0.5))
    if col == PIP and rainbow == 0:
        for (dx, dy, r) in [(-40, -70, 9), (-10, -88, 7), (20, -60, 8), (-60, -55, 6), (35, -85, 6), (75, -75, 5)]: circle(c, dx, dy, r, (1, 0.86, 0.25))
    if flower:
        c.save(); c.translate(108, -122)
        for k in range(8):
            a = k * PI / 4; circle(c, 15 * math.cos(a), 15 * math.sin(a) * 0.8, 10, (1, 0.55, 0.15))
        circle(c, 0, 0, 9, (1, 0.85, 0.25)); c.restore()
    c.restore()

def mushroom(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    src(c, (0.98, 0.94, 0.85)); rrect(c, -45, -150, 90, 150, 30); c.fill()
    src(c, (0.88, 0.18, 0.20)); c.move_to(-170, -140); c.curve_to(-160, -330, 160, -330, 170, -140); c.close_path(); c.fill()
    for dx, dy, r in [(-90, -200, 22), (0, -250, 26), (85, -195, 20), (-30, -170, 14), (50, -160, 12)]: circle(c, dx, dy, r, (1, 1, 1))
    c.restore()

def sunflower(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    src(c, (0.30, 0.60, 0.25)); c.set_line_width(16); c.move_to(0, 0); c.line_to(0, -300); c.stroke()
    src(c, (0.35, 0.68, 0.30)); ellipse(c, 40, -140, 45, 18); c.fill(); ellipse(c, -40, -200, 45, 18); c.fill()
    for k in range(14):
        a = k * 2 * PI / 14; c.save(); c.translate(0, -390); c.rotate(a); src(c, (1, 0.83, 0.15)); ellipse(c, 0, -110, 34, 62); c.fill(); c.restore()
    circle(c, 0, -390, 95, (1, 0.86, 0.20))
    c.restore()

# ------------------------------------------------------------------ pond
def fly(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    w = 0.6 + 0.4 * math.sin(t * 90)
    c.set_source_rgba(0.85, 0.95, 1, 0.75); ellipse(c, -14, -20 * w, 16, 24 * w); c.fill(); ellipse(c, 14, -20 * w, 16, 24 * w); c.fill()
    src(c, (0.18, 0.18, 0.22)); ellipse(c, 0, 0, 20, 15); c.fill()
    circle(c, 12, -6, 7, (0.85, 0.2, 0.2)); circle(c, 14, -8, 2.5, (1, 1, 1))
    c.restore()

def lily_pad(c, x, y, s=1.0, flower=False):
    c.save(); c.translate(x, y); c.scale(s, s * 0.45)
    src(c, (0.25, 0.62, 0.30)); c.move_to(0, 0); c.arc(0, 0, 110, 0.25, 2 * PI - 0.05); c.close_path(); c.fill()
    src(c, (0.32, 0.72, 0.36)); c.set_line_width(6)
    for a in (0.9, 2.0, 3.1, 4.2, 5.3): c.move_to(0, 0); c.line_to(95 * math.cos(a), 95 * math.sin(a)); c.stroke()
    c.restore()
    if flower:
        for k in range(8):
            a = k * PI / 4; src(c, (1, 0.7, 0.8)); ellipse(c, x + 30 * math.cos(a) * s, y - 20 * s + 12 * math.sin(a) * s, 20 * s, 12 * s); c.fill()
        circle(c, x, y - 20 * s, 12 * s, (1, 0.85, 0.3))

def make_pond_bg():
    """Day meadow with a large pond in the foreground (portrait world units)."""
    s = make_bg("day", flowers=False, wide=True)
    c = cairo.Context(s); c.translate(-WXL, 0)
    src(c, (0.30, 0.62, 0.85)); ellipse(c, 540, 1660, 900, 230); c.fill()
    src(c, (0.40, 0.72, 0.92)); ellipse(c, 540, 1640, 820, 190); c.fill()
    src(c, (0.55, 0.82, 0.97, 0.6)); ellipse(c, 300, 1600, 160, 22); c.fill(); ellipse(c, 800, 1700, 120, 18); c.fill()
    for rx in (-200, 1250, 1320):   # reeds
        src(c, (0.30, 0.55, 0.25)); c.set_line_width(10)
        for k in range(4): c.move_to(rx + k * 18, 1560); c.line_to(rx + k * 18 + 10, 1300 - k * 20); c.stroke()
        src(c, (0.50, 0.32, 0.18)); ellipse(c, rx + 28, 1330, 12, 45); c.fill()
    return s

def tongue(c, x0, y0, x1, y1, w=12):
    src(c, (0.95, 0.45, 0.55)); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x0, y0); c.line_to(x1, y1); c.stroke(); circle(c, x1, y1, w * 1.1, (0.95, 0.45, 0.55))

def buzz(d):
    x = np.arange(int(SR * d)) / SR; f = 210 + 25 * np.sin(2 * PI * 3 * x)
    s = _harm(f, x, 12, 0.7) * (0.75 + 0.25 * np.sin(2 * PI * 7 * x))
    env = np.minimum(1, x / 0.05) * np.minimum(1, (d - x) / 0.1)
    return (s * env / np.abs(s).max()).astype(np.float32)

def splash():
    n = int(SR * 0.9); x = np.arange(n) / SR
    nz = np.random.default_rng(5).normal(0, 1, n); nz = nz - np.convolve(nz, np.ones(8) / 8, "same")
    s = nz * np.exp(-x * 6) + 0.8 * np.sin(2 * PI * (300 - 200 * x) * x) * np.exp(-x * 8)
    return (s / np.abs(s).max()).astype(np.float32)

def sneeze_big(S, at):
    S.add(S.tone(600, 0.5, 3, 0.2) * np.linspace(0.2, 1, int(SR * 0.5)), at, 0.12)
    m = int(SR * 0.35); nz = np.random.default_rng(9).normal(0, 1, m).astype(np.float32) * np.exp(-np.arange(m) / SR * 10)
    S.add(nz, at + 0.55, 0.45)
