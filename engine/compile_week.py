"""Render episodes in 16:9 and join them into one weekly compilation.
Usage: python3 compile_week.py OUT.mp4 ep01_star ep02_hoot ...
"""
import sys, importlib, subprocess, os
sys.path.insert(0, "/home/claude/shorts/engine")
import minikick as m

out = sys.argv[1]; mods = sys.argv[2:]
work = "/home/claude/shorts/out/wide"; os.makedirs(work, exist_ok=True)
parts = []
for name in mods:
    e = importlib.import_module(name)
    trees = []
    # rebuild the episode background in wide format with the same props
    src = open(f"/home/claude/shorts/engine/{name}.py").read()
    import re
    mt = re.search(r"bg = make_bg\((.*)\)", src)
    bw = eval(f"make_bg({mt.group(1)}, wide=True)", vars(e))
    p = f"{work}/{name}.mp4"
    m.render_wide(e.TOTAL, bw, e.draw, e.S, p, e.KIND)
    parts.append(p); print("rendered", name, flush=True)
with open(f"{work}/list.txt", "w") as f:
    for p in parts: f.write(f"file '{p}'\n")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{work}/list.txt",
                "-c", "copy", "-movflags", "+faststart", out], check=True)
print("done", out)
