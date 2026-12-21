#!/usr/bin/env python3
"""Optionen: --end T (Zahlen ausblenden), --x 0.2 (waagrechte Mitte der Zahl als Anteil der Breite).
Blendet große Zahlen 1..n in einen fertigen 1080x1920-Short ein.
Aufruf: python3 count_overlay.py in.mp4 out.mp4 t1 t2 t3 ... [--end T]
Jede Zahl erscheint zum Zeitpunkt ti (Sekunden) und bleibt bis zur nächsten (letzte bis --end oder Videoende)."""
import sys, subprocess, os
args = sys.argv[1:]
end = None
xpos = "(w-tw)/2"
if "--x" in args:
    i = args.index("--x"); xpos = f"w*{float(args[i+1])}-tw/2"; del args[i:i+2]
if "--end" in args:
    i = args.index("--end"); end = float(args[i+1]); del args[i:i+2]
src, out, times = args[0], args[1], [float(x) for x in args[2:]]
font = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "Poppins-Bold.ttf")
dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src],capture_output=True,text=True).stdout)
end = end or dur
f = []
for k, t in enumerate(times):
    t2 = times[k+1] if k+1 < len(times) else end
    # kleiner "Pop": in den ersten 0.15 s größer
    f.append(f"drawtext=fontfile='{font}':text='{k+1}':fontcolor=white:borderw=12:bordercolor=0x3a2a1a:"
             f"fontsize='if(lt(t-{t},0.15),300+120*(1-(t-{t})/0.15),300)':x={xpos}:y=300-th/2+80:"
             f"enable='between(t,{t},{t2})'")
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",src,"-vf",",".join(f),"-c:v","libx264","-preset","veryfast",
                "-crf","19","-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",out],check=True)
print("ok", out)
