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
