"""Finish an OpenArt KI clip for YouTube Shorts: 1080x1920, 'KI-generiert' label bottom-right, loudness-normalised.
Usage: python3 ki_finish.py in.mp4 out.mp4"""
import sys, subprocess
sys.path.insert(0, "/home/claude/shorts/engine")
import minikick as m, cairocffi as cairo
src, out = sys.argv[1], sys.argv[2]
lab = "/tmp/ki_label_overlay.png"
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1080, 1920); c = cairo.Context(s); m.ki_label_safe(c); s.write_to_png(lab)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", lab, "-filter_complex",
                "[0:v]scale=-2:1920:flags=lanczos,crop=1080:1920,setsar=1,fps=30[v];[v][1:v]overlay=0:0[o]",
                "-map", "[o]", "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                "-af", "loudnorm=I=-16:TP=-2,alimiter=limit=0.8:level=false", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
print("ok", out)
