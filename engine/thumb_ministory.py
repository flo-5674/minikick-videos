"""Thumbnail 1280x720 fuer Mini-Story-Zusammenschnitte: unscharfer Hintergrund aus einem Clip,
schraege Karten aus Standbildern, Titel + 'FULL STORY'-Pille (Englisch).
Aufruf: python3 thumb_ministory.py out.png "TITLE" "SUBTITLE" bg.png img1.png img2.png [img3.png ...]"""
import sys, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont
out, title, sub, bgp, imgs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")
W, H = 1280, 720
bg = Image.open(bgp).convert("RGB")
s = max(W / bg.width, H / bg.height); bg = bg.resize((int(bg.width * s) + 1, int(bg.height * s) + 1))
bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
im = bg.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * 0.72)).convert("RGBA")
def card(p, h, ang):
    c0 = Image.open(p).convert("RGB"); w = int(h * c0.width / c0.height); c0 = c0.resize((w, h), Image.LANCZOS)
    b = 10; c = Image.new("RGBA", (w + 2 * b, h + 2 * b), (255, 255, 255, 255)); c.paste(c0, (b, b))
    m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, c.size[0] - 1, c.size[1] - 1], radius=22, fill=255)
    c.putalpha(m); return c.rotate(ang, expand=True, resample=Image.BICUBIC)
def put(c, x, y):
    sh = Image.new("RGBA", c.size, (0, 0, 0, 0)); sh.putalpha(c.getchannel("A").point(lambda v: int(v * 0.45)))
    sh = sh.filter(ImageFilter.GaussianBlur(16)); im.alpha_composite(sh, (x - c.size[0] // 2 + 10, y - c.size[1] // 2 + 16))
    im.alpha_composite(c, (x - c.size[0] // 2, y - c.size[1] // 2))
n = len(imgs); angs = {2: [-6, 6], 3: [-8, 0, 8], 4: [-9, -3, 3, 9]}[n]
xs = [int(W * (i + 0.5) / n) for i in range(n)]
for i, (p, a) in enumerate(zip(imgs, angs)):
    put(card(p, 430 if n < 4 else 390, a), xs[i], 455 + (0 if i in (0, n - 1) else -12))
d = ImageDraw.Draw(im)
ft = ImageFont.truetype(os.path.join(F, "Poppins-Bold.ttf"), 78)
tw = d.textlength(title, font=ft)
d.text(((W - tw) / 2, 34), title, font=ft, fill="white", stroke_width=6, stroke_fill=(45, 25, 15))
fs = ImageFont.truetype(os.path.join(F, "Poppins-Bold.ttf"), 34)
sw = d.textlength(sub, font=fs); px, py = (W - sw) / 2, 140
d.rounded_rectangle([px - 26, py - 6, px + sw + 26, py + 50], radius=30, fill=(255, 196, 70))
d.text((px, py), sub, font=fs, fill=(60, 35, 15))
im.convert("RGB").save(out); print("ok", out)
