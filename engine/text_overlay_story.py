#!/usr/bin/env python3
"""Text overlays for mini-story episodes (1080x1920 finished video).

Usage:
  python3 engine/text_overlay_story.py in.mp4 out.mp4 \
      --banner 0 1.6 "PART 1/6" \
      --text 0.2 2.6 250 64 "This wasn't here|last night." \
      --pop 8.2 12.4 1450 62 "Clue #1: Where the water sleeps." \
      --text 12.6 99 1560 70 "To be continued..."
--banner START END TEXT          white pill at the top, only in its time window
--text   START END Y SIZE TEXT    block fades in/out ('|' = new line)
--pop    START END Y SIZE TEXT    words pop in one after another (0.16 s apart), then stay until END
"""
import argparse, subprocess, os, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

p = argparse.ArgumentParser()
p.add_argument("inp"); p.add_argument("out")
p.add_argument("--banner", nargs=3, action="append", default=[])
p.add_argument("--text", nargs=5, action="append", default=[])
p.add_argument("--pop", nargs=5, action="append", default=[])
a = p.parse_args()

W, H = 1080, 1920
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
GOLD = (255, 205, 90, 255)


def shadowed(img, draws):
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for x, y, t, f, c in draws:
        ds.text((x, y + 5), t, font=f, fill=(0, 0, 0, 200))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(img)
    for x, y, t, f, c in draws:
        d.text((x, y), t, font=f, fill=c, stroke_width=4, stroke_fill=(40, 25, 15, 200))
    return img


def wrap(words, f, d, maxw=960):
    lines, cur = [], []
    for w in words:
        test = " ".join(cur + [w])
        if cur and d.textlength(test, font=f) > maxw:
            lines.append(cur); cur = [w]
        else:
            cur.append(w)
    if cur: lines.append(cur)
    return lines


tmp = tempfile.mkdtemp(); inputs, filters = [], []
last, idx = "[0:v]", 1


def add(png, st, en, fade_in=0.3, fade_out=0.3):
    global last, idx
    inputs.extend(["-loop", "1", "-i", png])
    fd = f"fade=t=in:st={st}:d={fade_in}:alpha=1"
    if en < 90: fd += f",fade=t=out:st={en - fade_out}:d={fade_out}:alpha=1"
    filters.append(f"[{idx}:v]format=rgba,{fd}[l{idx}];{last}[l{idx}]overlay=0:0:format=auto:shortest=1:enable='between(t,{st},{en})'[v{idx}]")
    last = f"[v{idx}]"; idx += 1


for st, en, txt in a.banner:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FB, 40); bb = d.textbbox((0, 0), txt, font=f); w, h = bb[2] - bb[0], bb[3] - bb[1]
    x, y = (W - w) // 2, 120
    d.rounded_rectangle((x - 30, y - 16, x + w + 30, y + h + 20), radius=(h + 36) // 2, fill=(255, 255, 255, 220))
    d.text((x - bb[0], y - bb[1]), txt, font=f, fill=(120, 70, 40, 255))
    pth = os.path.join(tmp, f"b{idx}.png"); img.save(pth); add(pth, float(st), float(en), 0.2, 0.3)

for st, en, y0, size, txt in a.text:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FB, int(size)); y = int(y0); draws = []
    for ln in txt.split("|"):
        bb = d.textbbox((0, 0), ln, font=f); w, h = bb[2] - bb[0], bb[3] - bb[1]
        draws.append(((W - w) // 2 - bb[0], y - bb[1], ln, f, (255, 255, 255, 255))); y += h + 22
    pth = os.path.join(tmp, f"t{idx}.png"); shadowed(img, draws).save(pth); add(pth, float(st), float(en))

for st, en, y0, size, txt in a.pop:
    st, en = float(st), float(en)
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10))); f = ImageFont.truetype(FB, int(size))
    words = txt.split(); lines = wrap(words, f, probe)
    sp = probe.textlength(" ", font=f); y = int(y0); k = 0; gold_until = 2 if words[0].lower() == "clue" else 0
    for ln in lines:
        lw = probe.textlength(" ".join(ln), font=f); x = (W - lw) / 2
        for wd in ln:
            img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            col = GOLD if k < gold_until else (255, 255, 255, 255)
            pth = os.path.join(tmp, f"p{idx}.png")
            shadowed(img, [(int(x), y, wd, f, col)]).save(pth)
            add(pth, round(st + 0.16 * k, 2), en, 0.12, 0.3)
            x += probe.textlength(wd, font=f) + sp; k += 1
        y += int(int(size) * 1.35)

subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", a.inp, *inputs, "-filter_complex", ";".join(filters),
                "-map", last, "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", a.out], check=True)
print("ok", a.out)
