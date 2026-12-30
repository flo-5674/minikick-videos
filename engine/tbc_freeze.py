#!/usr/bin/env python3
"""'To Be Continued' freeze-frame ending (1080x1920).
The video plays until --at, then freezes on that frame for --hold seconds: a sepia filter washes over the
picture and an arrow graphic with 'TO BE CONTINUED' slides in at the bottom left. A short synthetic
stop/scratch sound marks the freeze; the original audio is cut there.
Usage: python3 engine/tbc_freeze.py in.mp4 out.mp4 --at 26.5 --hold 3.0
"""
import argparse, subprocess, tempfile, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

p = argparse.ArgumentParser(); p.add_argument("inp"); p.add_argument("out")
p.add_argument("--at", type=float, required=True); p.add_argument("--hold", type=float, default=3.0)
p.add_argument("--text", default="To Be Continued")
p.add_argument("--fade", type=float, default=1.2)
p.add_argument("--look", default="warm", choices=["warm","sepia"])
a = p.parse_args()
W, H = 1080, 1920
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-BoldItalic.ttf"
tmp = tempfile.mkdtemp()

# arrow graphic (points left, text inside), own design
f = ImageFont.truetype(FB, 64)
probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
tw = probe.textlength(a.text, font=f)
aw, ah, tip = int(tw + 170), 140, 80
art = Image.new("RGBA", (aw + 40, ah + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(art)
ox, oy = 20, 20
poly = [(ox, oy + ah / 2), (ox + tip, oy), (ox + aw, oy), (ox + aw - 30, oy + ah / 2), (ox + aw, oy + ah), (ox + tip, oy + ah)]
sh = Image.new("RGBA", art.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(x + 6, y + 8) for x, y in poly], fill=(0, 0, 0, 150))
art = Image.alpha_composite(art, sh.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(art)
d.polygon(poly, fill=(92, 58, 26, 250), outline=(30, 18, 8, 255), width=10)
inner=[(x*0.0+x, y) for x,y in poly]
d.polygon(poly, outline=(236, 205, 140, 255), width=4)
bb = d.textbbox((0, 0), a.text, font=f)
d.text((ox + tip + (aw - tip - 30 - tw) / 2, oy + (ah - (bb[3] - bb[1])) / 2 - bb[1]), a.text, font=f, fill=(250, 232, 190, 255))
arrow_png = os.path.join(tmp, "arrow.png"); art.save(arrow_png)

# freeze frame
frame = os.path.join(tmp, "frame.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a.at}", "-i", a.inp, "-frames:v", "1", "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", frame], check=True)

# sound: short downward 'stop' sweep + noise scratch
sfx = os.path.join(tmp, "sfx.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                "aevalsrc='0.55*sin(2*PI*(900-700*t/0.35)*t)*exp(-6*t)':s=44100:d=0.6",
                "-f", "lavfi", "-i", "anoisesrc=d=0.25:c=pink:a=0.35",
                "-filter_complex", "[1:a]bandpass=f=2500:w=1800,afade=t=out:st=0.05:d=0.2[n];[0:a][n]amix=inputs=2:normalize=0,apad=whole_dur=" + str(a.hold),
                "-ac", "2", sfx], check=True)

ax_end, ay = 40, H - 420
LOOKS = {
    "warm": f"eq=saturation=0.55:contrast=1.08:brightness=0.01,colorbalance=rs=0.10:gs=0.03:bs=-0.10:rm=0.06:bm=-0.06,noise=alls=5:allf=t,vignette=PI/5",
    "sepia": f"colorchannelmixer=.43:.80:.20:0:.36:.70:.17:0:.24:.47:.11,eq=contrast=1.22:brightness=-0.07:saturation=1.1:gamma=0.92,noise=alls=14:allf=t,vignette=PI/4",
}
T0 = a.fade * 0.7
fc = (f"[0:v]trim=0:{a.at},setpts=PTS-STARTPTS,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=24,format=yuv420p[main];"
      f"[1:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=24,format=yuv420p,split[f1][f2];"
      f"[f2]{LOOKS[a.look]},format=yuva420p,fade=t=in:st=0:d={a.fade}:alpha=1[sep];"
      f"[f1][sep]overlay=0:0[fz];"
      f"[2:v]format=rgba,fade=t=in:st={T0}:d=0.18:alpha=1[arw];"
      f"[fz][arw]overlay=x={ax_end}:y='{ay}-if(lt(t,{T0}),0,70*exp(-7*(t-{T0}))*cos(14*(t-{T0})))':format=auto[frz];"
      f"[0:a]atrim=0:{a.at},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo,afade=t=out:st={max(a.at - 0.08, 0)}:d=0.08[ma];"
      f"[3:a]aresample=44100,aformat=channel_layouts=stereo[sa];"
      f"[main][ma][frz][sa]concat=n=2:v=1:a=1[v][au]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.inp, "-loop", "1", "-t", f"{a.hold}", "-i", frame,
                "-loop", "1", "-t", f"{a.hold}", "-i", arrow_png, "-i", sfx, "-filter_complex", fc,
                "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out], check=True)
print("ok", a.out)
