"""Weekly 16:9 compilation for any mix of episode scripts.
Usage: python3 compile_week2.py OUT.mp4 sound01_bush pip01_hide bush_gen:busch02 ep09_cookies ...
  plain name  -> module with module-level draw, S, TOTAL, KIND
  bush_gen:X  -> 'Who's in the bush' episode X built from bush_gen.EPISODES
Counting videos and the pond/machine formats (own backgrounds/cameras) are not meant for this."""
import sys, importlib, subprocess, os
sys.path.insert(0, "/home/claude/shorts/engine")
import minikick as m

out = sys.argv[1]; items = sys.argv[2:]
work = "/home/claude/shorts/out/wide"; os.makedirs(work, exist_ok=True)
parts = []
for it in items:
    if it.startswith("bush_gen:"):
        import bush_gen; key = it.split(":")[1]; E = bush_gen.EPISODES[key]
        draw, S = bush_gen.build(E); total, kind, tag = bush_gen.TOTAL, E["kind"], key
    else:
        sys.argv = [it]; e = importlib.import_module(it)
        draw, S, total, kind, tag = e.draw, e.S, e.TOTAL, e.KIND, it
    bw = m.make_bg(kind, flowers=(kind == "day"), wide=True)
    p = f"{work}/{tag}.mp4"
    m.render_wide(total, bw, draw, S, p, kind)
    parts.append(p); print("rendered", tag, flush=True)
with open(f"{work}/list2.txt", "w") as f:
    for p in parts: f.write(f"file '{p}'\n")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{work}/list2.txt",
                "-c", "copy", "-movflags", "+faststart", out], check=True)
print("done", out)
