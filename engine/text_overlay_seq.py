#!/usr/bin/env python3
"""Timed text overlays for a finished 1080x1920 video.

Usage:
  python3 engine/text_overlay_seq.py in.mp4 out.mp4 --banner "NEW YEAR RESET · PART 1/3" \
      --seg 0.3 4.0 "Monday, Jan 4 –|still in holiday mode?" \
      --seg 4.0 9.0 "Pick 3 priorities.|Not 30." \
      --seg 9.0 99 "Part 2 on Wednesday →"
The banner stays the whole video; each segment fades in/out in its time window.
Lines are separated by '|'.
"""
import argparse, subprocess, os, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

p = argparse.ArgumentParser()
p.add_argument("inp"); p.add_argument("out")
p.add_argument("--banner", default="")
p.add_argument("--seg", nargs=3, action="append", default=[], metavar=("START", "END", "TEXT"))
a = p.parse_args()

W, H = 1080, 1920
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FM = "/usr/share/fonts/truetype/google-fonts/Poppins-SemiBold.ttf"
if not os.path.exists(FM):
    FM = FB


def layer(lines, y0, sizes, colors, pill=False):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    blocks, y = [], y0
    for i, ln in enumerate(lines):
        f = ImageFont.truetype(sizes[i][0], sizes[i][1])
        bb = d.textbbox((0, 0), ln, font=f)
        w, h = bb[2] - bb[0], bb[3] - bb[1]
        blocks.append((ln, f, (W - w) // 2 - bb[0], y - bb[1], w, h, (W - w) // 2, y))
        y += h + 20
    if pill:
        for ln, f, x, yy, w, h, bx, by in blocks:
            d.rounded_rectangle((bx - 28, by - 16, bx + w + 28, by + h + 18), radius=(h + 34) // 2,
                                fill=(255, 255, 255, 215))
    else:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sh)
        for ln, f, x, yy, *_ in blocks:
            ds.text((x, yy + 4), ln, font=f, fill=(0, 0, 0, 210))
        img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(9)))
        d = ImageDraw.Draw(img)
    for i, (ln, f, x, yy, *_r) in enumerate(blocks):
        d.text((x, yy), ln, font=f, fill=colors[i], stroke_width=0 if pill else 4, stroke_fill=(40, 25, 15, 190))
    return img


tmp = tempfile.mkdtemp()
inputs, filters, last = [], [], "[0:v]"
idx = 1
if a.banner:
    pth = os.path.join(tmp, "banner.png")
    layer([a.banner], 120, [(FB, 40)], [(120, 70, 40, 255)], pill=True).save(pth)
    inputs += ["-loop", "1", "-i", pth]
    filters.append(f"[{idx}:v]format=rgba[b{idx}];{last}[b{idx}]overlay=0:0:format=auto:shortest=1[v{idx}]")
    last = f"[v{idx}]"; idx += 1
for st, en, txt in a.seg:
    st, en = float(st), float(en)
    lines = txt.split("|")
    pth = os.path.join(tmp, f"s{idx}.png")
    layer(lines, 250, [(FB, 64)] * len(lines), [(255, 255, 255, 255)] * len(lines)).save(pth)
    inputs += ["-loop", "1", "-i", pth]
    fade = f"fade=t=in:st={st}:d=0.35:alpha=1"
    if en < 90:
        fade += f",fade=t=out:st={en - 0.3}:d=0.3:alpha=1"
    filters.append(f"[{idx}:v]format=rgba,{fade}[s{idx}];{last}[s{idx}]overlay=0:0:format=auto:shortest=1:enable='between(t,{st},{en})'[v{idx}]")
    last = f"[v{idx}]"; idx += 1
fc = ";".join(filters)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", a.inp, *inputs,
                "-filter_complex", fc, "-map", last, "-map", "0:a?",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "copy", "-shortest", a.out], check=True)
