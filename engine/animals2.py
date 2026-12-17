"""More farm friends for Minikick: sheep, pig, chick, dog, kitten + their synthesized sounds.
All drawn feet-at-(x, y), facing right, same style as animals.py."""
import math
import numpy as np
from minikick import *
from minikick import _eyes
from animals import _harm, _formant

def _blink(t, off, per): return ((t + off) % per) < 0.12

def sheep(c, x, y, s, t, mood="happy", blink=None, flip=False):
    if blink is None: blink = _blink(t, 0.3, 3.3)
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    src(c, (0.30, 0.26, 0.28))
    for lx in (-45, -15, 20, 50): c.rectangle(lx - 9, -45, 18, 45); c.fill()
    for dx, dy, r in [(-60, -80, 45), (-20, -105, 50), (25, -100, 50), (60, -78, 44), (0, -70, 55), (-40, -60, 40), (40, -60, 40)]:
        circle(c, dx, dy, r, (0.98, 0.97, 0.93))
    for dx, dy, r in [(-30, -120, 18), (20, -125, 16), (55, -95, 14)]: circle(c, dx, dy, r, (1, 1, 1))
    c.save(); c.translate(85, -120)
    src(c, (0.30, 0.26, 0.28)); ellipse(c, -38, -8, 26, 12); c.fill(); ellipse(c, 38, -8, 26, 12); c.fill()   # ears
    src(c, (0.36, 0.31, 0.33)); ellipse(c, 0, 0, 42, 50); c.fill()
    for dx in (-20, 0, 20): circle(c, dx, -46, 16, (0.98, 0.97, 0.93))
    _eyes(c, 17, -6, 9, mood, blink)
    src(c, (1, 0.8, 0.85)); c.set_line_width(4); c.arc(0, 22, 10, 0.3, PI - 0.3); c.stroke()
    c.restore(); c.restore()

def pig(c, x, y, s, t, mood="happy", blink=None, flip=False):
    if blink is None: blink = _blink(t, 0.9, 3.0)
    PINK, PINK_D = (1, 0.72, 0.78), (0.92, 0.55, 0.64)
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    src(c, PINK_D)
    for lx in (-45, -15, 25, 52): c.rectangle(lx - 10, -40, 20, 40); c.fill()
    src(c, PINK); ellipse(c, 0, -75, 85, 60); c.fill()
    src(c, PINK_D); c.set_line_width(5); c.move_to(-82, -85); c.curve_to(-110, -100, -95, -125, -105, -110); c.stroke()   # curly tail
    c.save(); c.translate(70, -115)
    src(c, PINK_D)
    for sx in (-1, 1): c.move_to(sx * 20, -40); c.line_to(sx * 45, -70); c.line_to(sx * 42, -30); c.close_path(); c.fill()
    src(c, PINK); circle(c, 0, 0, 52, PINK)
    src(c, PINK_D); ellipse(c, 18, 14, 26, 18); c.fill()
    circle(c, 10, 14, 5, (0.6, 0.3, 0.38)); circle(c, 26, 14, 5, (0.6, 0.3, 0.38))
    _eyes(c, 18, -14, 9, mood, blink)
    circle(c, -28, 8, 8, (1, 0.45, 0.55, 0.45))
    c.restore(); c.restore()

def chick(c, x, y, s, t, mood="happy", blink=None, flip=False, peep=0.0):
    if blink is None: blink = _blink(t, 0.5, 2.7)
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    src(c, (0.98, 0.6, 0.15)); c.set_line_width(5)
    for lx in (-14, 14): c.move_to(lx, -22); c.line_to(lx, 0); c.stroke()
    circle(c, 0, -62, 46, (1, 0.9, 0.35))
    src(c, (1, 0.83, 0.25)); ellipse(c, -22, -55, 20, 12); c.fill()
    src(c, (1, 0.9, 0.35)); c.move_to(-6, -106); c.curve_to(-14, -126, 6, -128, 4, -108); c.fill()   # tuft
    c.save(); c.translate(10, -70)
    src(c, (0.98, 0.55, 0.1)); c.move_to(22, -4 - peep * 6); c.line_to(42, 2); c.line_to(22, 6 + peep * 6); c.close_path(); c.fill()
    _eyes(c, 12, -10, 7, mood, blink)
    c.restore(); c.restore()

def dog(c, x, y, s, t, mood="happy", blink=None, flip=False, wag=None):
    if blink is None: blink = _blink(t, 1.4, 3.6)
    if wag is None: wag = math.sin(t * 12) * 0.4
    BR, BR_D, CR = (0.78, 0.55, 0.32), (0.55, 0.36, 0.20), (1, 0.93, 0.80)
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    c.save(); c.translate(-70, -80); c.rotate(-0.8 + wag); src(c, BR); ellipse(c, -25, 0, 30, 11); c.fill(); c.restore()
    src(c, BR)
    for lx in (-42, 42): ellipse(c, lx, -12, 20, 14); c.fill()
    ellipse(c, 0, -65, 70, 55); c.fill()
    src(c, CR); ellipse(c, 15, -55, 35, 35); c.fill()
    c.save(); c.translate(35, -140)
    src(c, BR_D)
    for sx in (-1, 1):
        c.save(); c.translate(sx * 48, -15); c.rotate(sx * 0.25); ellipse(c, 0, 25, 20, 42); c.fill(); c.restore()
    circle(c, 0, 0, 58, BR)
    src(c, CR); ellipse(c, 10, 25, 34, 26); c.fill()
    circle(c, 12, 10, 12, DARK)
    _eyes(c, 24, -16, 10, mood, blink)
    src(c, (1, 0.5, 0.55)); ellipse(c, 12, 46, 10, 12); c.fill()   # tongue
    c.restore(); c.restore()

# ------------------------------------------------------------------ sounds
def baa(d=0.9):
    x = np.arange(int(SR * d)) / SR; f = 330 + 25 * np.sin(2 * PI * 7 * x) * np.minimum(1, x / 0.2)
    s = _harm(f, x, 14, 0.9); s = 0.5 * s + 0.9 * _formant(s, 900)
    env = np.minimum(1, x / 0.05) * np.minimum(1, (d - x) / 0.25) * (0.7 + 0.3 * np.sin(2 * PI * 7 * x))
    return (s * env / np.abs(s).max()).astype(np.float32)

def oink(d=0.28):
    x = np.arange(int(SR * d)) / SR; f = 210 + 60 * np.sin(PI * x / d)
    s = _harm(f, x, 16, 0.7) * (0.6 + 0.4 * np.sign(np.sin(2 * PI * 45 * x)))
    s = _formant(s, 700) * 1.4 + 0.3 * s
    env = np.minimum(1, x / 0.02) * np.minimum(1, (d - x) / 0.06)
    return (s * env / np.abs(s).max()).astype(np.float32)

def peep(d=0.16):
    x = np.arange(int(SR * d)) / SR; f = 2600 + 900 * (x / d)
    s = np.sin(2 * PI * np.cumsum(f) / SR); env = np.minimum(1, x / 0.01) * np.minimum(1, (d - x) / 0.04)
    return (s * env).astype(np.float32)

def woof(d=0.3):
    x = np.arange(int(SR * d)) / SR; f = 260 - 120 * (x / d)
    s = _harm(f, x, 20, 0.6); nz = np.random.default_rng(5).normal(0, 1, len(x)) * 0.25
    s = _formant(s + nz, 800) * 1.5 + 0.4 * s
    env = np.minimum(1, x / 0.015) * np.exp(-x * 9)
    return (s * env / np.abs(s).max()).astype(np.float32)
