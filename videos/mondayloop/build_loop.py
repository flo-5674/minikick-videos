#!/usr/bin/env python3
"""Build 'Maple's Monday Loop' from raw clips L1-L6 + clock stills.
Output: /tmp/ml_edit.mp4 (no label/text yet) and prints timing JSON for overlays."""
import subprocess, json, os
D = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(D, "raw")
FPS = 24
loops = [  # file, start, end, saturation
    ("L1.mp4", 1.0, 6.5, 0.95),
    ("L2.mp4", 2.0, 7.5, 0.85),
    ("L3.mp4", 0.0, 5.0, 0.75),
    ("L4.mp4", 1.5, 7.5, 0.65),
    ("L5.mp4", 2.0, 7.5, 0.55),
    ("L6.mp4", 1.5, 8.0, None),
]
CLOCK0, CLOCKN, REW, END = 1.4, 0.6, 0.36, 2.4
inputs, fc, vlabels, alabels = [], [], [], []
idx = 0
t = 0.0
timing = {"loops": []}
V = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=24"


def add_input(args):
    global idx
    inputs.extend(args); i = idx; idx += 1; return i


def clock(img, dur, shake=True, lab="c"):
    i = add_input(["-loop", "1", "-t", f"{dur}", "-i", os.path.join(D, img)])
    if shake:
        z = "1.05+0.10*exp(-14*mod(on/24\\,0.35))"
        x = "iw/2-(iw/zoom/2)+6*sin(on*2.7)"
    else:
        z = "1.0+0.05*on/(24*" + str(dur) + ")"
        x = "iw/2-(iw/zoom/2)"
    fc.append(f"[{i}:v]scale=1080:-2,crop=1080:1920,setsar=1,fps=24,zoompan=z='{z}':x='{x}':y='ih*0.58-(ih/zoom/2)':d=1:s=1080x1920:fps=24,format=yuv420p[{lab}]")
    # alarm beeps (square-ish) or silence
    if shake:
        fc.append(f"aevalsrc='0.18*sgn(sin(2*PI*1050*t))*lt(mod(t\\,0.35)\\,0.16)':s=44100:d={dur},aformat=channel_layouts=stereo[{lab}a]")
    else:
        fc.append(f"aevalsrc='0.10*sin(2*PI*784*t)*exp(-3*t)+0.08*sin(2*PI*1175*t)*exp(-3*t)':s=44100:d={dur},aformat=channel_layouts=stereo[{lab}a]")
    vlabels.append(f"[{lab}]"); alabels.append(f"[{lab}a]")


# opening clock
clock("clock_mon.png", CLOCK0, True, "c0"); t += CLOCK0
for n, (f, s, e, sat) in enumerate(loops, 1):
    i = add_input(["-i", os.path.join(R, f)])
    dur = e - s
    if sat is None:
        grade = "eq=saturation='0.55+0.65*min(t/4\\,1)':eval=frame,colorbalance=rm=0.06:bm=-0.06"
    else:
        grade = f"eq=saturation={sat}:contrast={1 + (1 - sat) * 0.15:.3f}"
    fc.append(f"[{i}:v]trim={s}:{e},setpts=PTS-STARTPTS,{V},{grade},format=yuv420p,split[l{n}][lr{n}]")
    fc.append(f"[{i}:a]atrim={s}:{e},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo,volume=-8dB,afade=t=in:d=0.08,afade=t=out:st={dur-0.08}:d=0.08[l{n}a]")
    vlabels.append(f"[l{n}]"); alabels.append(f"[l{n}a]")
    timing["loops"].append({"n": n, "start": round(t, 3), "end": round(t + dur, 3)})
    t += dur
    if n < 6:
        # rewind: last 0.9s reversed, 2.5x speed, noisy, RGB shift, white flash at end
        fc.append(f"[lr{n}]trim={dur-0.9}:{dur},setpts=PTS-STARTPTS,reverse,setpts=PTS/2.5,fps=24,noise=alls=30:allf=t,"
                  f"rgbashift=rh=-8:bh=8,eq=saturation=0.4:brightness=0.05,fade=t=out:st={REW-0.1}:d=0.1:color=white,format=yuv420p[rw{n}]")
        fc.append(f"aevalsrc='0.22*sin(2*PI*(1400-3200*t)*t)*exp(-2*t)':s=44100:d={REW},aformat=channel_layouts=stereo[rw{n}a]")
        vlabels.append(f"[rw{n}]"); alabels.append(f"[rw{n}a]"); t += REW
        clock("clock_mon.png", CLOCKN, True, f"c{n}"); t += CLOCKN
    else:
        fc.append(f"[lr{n}]nullsink")
timing["tue_start"] = round(t, 3)
clock("clock_tue.png", END, False, "ce"); t += END
timing["total"] = round(t, 3)
seq = "".join(v + a for v, a in zip(vlabels, alabels))
fc.append(f"{seq}concat=n={len(vlabels)}:v=1:a=1[v][au]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[au]",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "/tmp/ml_edit.mp4"], check=True)
print(json.dumps(timing))
