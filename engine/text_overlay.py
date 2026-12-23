#!/usr/bin/env python3
"""Add a clean text overlay (upper area) to a finished 1080x1920 video.

Usage: python3 engine/text_overlay.py in.mp4 out.mp4 "Line one|Line two|..." [--start 0.4]
Lines are separated by '|'. Text fades in at --start and stays to the end.
"""
import argparse, subprocess, os, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

p = argparse.ArgumentParser()
p.add_argument("inp"); p.add_argument("out"); p.add_argument("text")
p.add_argument("--start", type=float, default=0.4)
p.add_argument("--y", type=float, default=0.13, help="top of text block as fraction of height")
a = p.parse_args()

W, H = 1080, 1920
font_b = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
font_r = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
if not os.path.exists(font_r):
    font_r = font_b
lines = a.text.split("|")
img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
y = int(H * a.y)
blocks = []
for i, ln in enumerate(lines):
    f = ImageFont.truetype(font_b if i == 0 else font_r, 50 if i == 0 else 56)
    bb = d.textbbox((0, 0), ln, font=f)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    blocks.append((ln, f, (W - w) // 2 - bb[0], y - bb[1]))
    y += h + (34 if i == 0 else 22)
# soft shadow
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ds = ImageDraw.Draw(sh)
for ln, f, x, yy in blocks:
    ds.text((x, yy + 4), ln, font=f, fill=(0, 0, 0, 200))
sh = sh.filter(ImageFilter.GaussianBlur(9))
img = Image.alpha_composite(img, sh)
d = ImageDraw.Draw(img)
for i, (ln, f, x, yy) in enumerate(blocks):
    d.text((x, yy), ln, font=f, fill=(255, 236, 179, 255) if i == 0 else (255, 255, 255, 255))
tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False).name
img.save(tmp)
fc = (f"[1:v]format=rgba,fade=t=in:st={a.start}:d=0.6:alpha=1[t];"
      f"[0:v][t]overlay=0:0:format=auto[v]")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", a.inp, "-loop", "1", "-i", tmp,
                "-filter_complex", fc, "-map", "[v]", "-map", "0:a?", "-shortest",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "copy", a.out], check=True)
os.unlink(tmp)
