#!/usr/bin/env python3
"""Wochenzusammenschnitt 16:9 aus ROHEN 9:16-KI-Clips (ohne Label): Clip mittig, unscharfer Hintergrund,
kurze Blenden, ein KI-Label unten rechts, Ton normalisiert.
Aufruf: python3 compile_ki.py out.mp4 roh1.mp4 roh2.mp4 ...
NOLABEL=1 wenn die Clips schon fertig sind (KI-Label + Overlays drin), dann kein zweites Label."""
import sys, subprocess, os, tempfile
out, clips = sys.argv[1], sys.argv[2:]
font = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "Poppins-Bold.ttf")
tmp = tempfile.mkdtemp()
parts = []
for i, c in enumerate(clips):
    p = os.path.join(tmp, f"p{i}.mp4")
    d = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",c],capture_output=True,text=True).stdout)
    vf = ("[0:v]fps=30,split[a][b];[a]scale=1920:-2,crop=1920:1080,boxblur=30:3,eq=brightness=-0.08[bg];"
          "[b]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0,setsar=1,"
          f"fade=t=in:st=0:d=0.35,fade=t=out:st={d-0.35:.2f}:d=0.35[v]")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",c,"-filter_complex",vf,"-map","[v]","-map","0:a",
                    "-af",f"aresample=48000,afade=t=in:d=0.3,afade=t=out:st={d-0.35:.2f}:d=0.35",
                    "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k",
                    "-ac","2",p],check=True)
    parts.append(p)
lst = os.path.join(tmp, "l.txt"); open(lst,"w").write("".join(f"file '{p}'\n" for p in parts))
cat = os.path.join(tmp, "cat.mp4")
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",lst,"-c","copy",cat],check=True)
lab = (f"drawtext=fontfile='{font}':text='KI-generiert':fontcolor=white:fontsize=30:"
       "shadowcolor=black@0.55:shadowx=2:shadowy=2:x=w-tw-36:y=h-th-28")
vf_args = [] if os.environ.get("NOLABEL") else ["-vf",lab]
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",cat,*vf_args,"-c:v","libx264","-preset","veryfast","-crf","20",
                "-pix_fmt","yuv420p","-af","loudnorm=I=-16:TP=-2,alimiter=limit=0.8:level=false","-c:a","aac","-b:a","160k",
                "-movflags","+faststart",out],check=True)
print("ok", out)
