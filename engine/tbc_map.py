#!/usr/bin/env python3
"""'To be continued' ending, treasure-map style (series 'The Locked Box').
Video plays until --at, then freezes. Over --hold seconds: the frame warms up and desaturates slightly,
a dark gradient rises at the bottom, a dashed treasure-map trail draws itself left to right, a red X pops
in at its end and 'To be continued...' fades in above. Default: silent ending (--sound chime for a soft chime).
Usage: python3 engine/tbc_map.py in.mp4 out.mp4 --at 17.0 --hold 3.8
"""
import argparse, subprocess, tempfile, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

p = argparse.ArgumentParser(); p.add_argument("inp"); p.add_argument("out")
p.add_argument("--at", type=float, required=True); p.add_argument("--hold", type=float, default=3.8)
p.add_argument("--text", default="To be continued...")
p.add_argument("--sound", default="none", choices=["none","chime"])
a = p.parse_args()
W, H, FPS = 1080, 1920, 24
LORA = "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"
tmp = tempfile.mkdtemp()
fr = os.path.join(tmp, "freeze.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a.at}", "-i", a.inp, "-frames:v", "1", "-vf",
                "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", fr], check=True)
base = Image.open(fr).convert("RGB")


def warm(im, k):  # k 0..1
    im = ImageEnhance.Color(im).enhance(1 - 0.4 * k)
    r, g, b = im.split()
    r = r.point(lambda v: min(255, int(v * (1 + 0.06 * k)))); b = b.point(lambda v: int(v * (1 - 0.08 * k)))
    return Image.merge("RGB", (r, g, b))


f = ImageFont.truetype(LORA, 86)
try: f.set_variation_by_axes([700])
except Exception: pass
probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
tw = probe.textlength(a.text, font=f)
# trail below the text, gentle wave, ends right with X
pts = [(110 + i * 6.6, 1790 - 38 * math.sin(i / 13.0) - i * 0.55) for i in range(121)]
X_END = (pts[-1][0] + 46, pts[-1][1] - 6)

n = int(round(a.hold * FPS))
fdir = os.path.join(tmp, "f"); os.makedirs(fdir)
ease = lambda t: 1 - (1 - min(max(t, 0), 1)) ** 3
for i in range(n):
    t = i / FPS
    k = ease(t / 0.9)
    img = warm(base, k).convert("RGBA")
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for y in range(1250, H):
        gd.line([(0, y), (W, y)], fill=(15, 8, 0, int(185 * k * (y - 1250) / (H - 1250))))
    img = Image.alpha_composite(img, g)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    prog = ease((t - 0.5) / 1.5)  # trail grows 0.5s..2.0s
    upto = int(prog * (len(pts) - 1))
    for kk in range(0, upto - 2, 6):
        d.line([pts[kk], pts[min(kk + 3, upto)]], fill=(244, 210, 145, 255), width=9)
    if t >= 2.0:  # X pops in with a small overshoot
        s = min(1.0, (t - 2.0) / 0.18); s = s * (1 + 0.35 * math.sin(math.pi * s)) if s < 1 else 1.0
        L = 36 * s; xe, ye = X_END
        d.line([(xe - L, ye - L), (xe + L, ye + L)], fill=(210, 45, 40, 255), width=15)
        d.line([(xe - L, ye + L), (xe + L, ye - L)], fill=(210, 45, 40, 255), width=15)
    ta = ease((t - 0.8) / 0.6)
    if ta > 0:
        tx, ty = (W - tw) / 2, 1560 + 18 * (1 - ta)
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((tx, ty + 5), a.text, font=f, fill=(0, 0, 0, int(170 * ta)))
        lay = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), lay)
        ImageDraw.Draw(lay).text((tx, ty), a.text, font=f, fill=(255, 230, 170, int(255 * ta)))
    img = Image.alpha_composite(img, lay)
    img.convert("RGB").save(os.path.join(fdir, f"{i:04d}.png"))

seg = os.path.join(tmp, "seg.mp4")
# soft chime: two sine notes with decay + gentle shimmer when the X appears
chime = ("0.22*sin(2*PI*659*t)*exp(-2.2*t)+0.16*sin(2*PI*988*t)*exp(-2.6*t)"
         f"+if(gt(t,2.0),0.20*sin(2*PI*1319*(t-2.0))*exp(-4*(t-2.0))+0.12*sin(2*PI*1760*(t-2.0))*exp(-5*(t-2.0)),0)")
asrc = f"aevalsrc='{chime}':s=44100:d={a.hold}" if a.sound == "chime" else f"anullsrc=r=44100:cl=stereo:d={a.hold}"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(fdir, "%04d.png"),
                "-f", "lavfi", "-i", asrc,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-ac", "2",
                "-c:a", "aac", "-b:a", "192k", "-shortest", seg], check=True)
fc = (f"[0:v]trim=0:{a.at},setpts=PTS-STARTPTS,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps={FPS},format=yuv420p[m];"
      f"[0:a]atrim=0:{a.at},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo,afade=t=out:st={a.at - 0.25}:d=0.25[ma];"
      f"[1:v]setsar=1,fps={FPS},format=yuv420p[s];[1:a]aresample=44100,aformat=channel_layouts=stereo[sa];"
      f"[m][ma][s][sa]concat=n=2:v=1:a=1[v][au]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.inp, "-i", seg, "-filter_complex", fc, "-map", "[v]", "-map", "[au]",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", a.out], check=True)
print("ok", a.out)
