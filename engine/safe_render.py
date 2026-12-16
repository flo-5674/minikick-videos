"""Render a story episode in the Shorts-safe layout.  Usage: python3 safe_render.py ep05_rain [--still]"""
import sys, re, importlib
sys.path.insert(0, "/home/claude/shorts/engine")
import minikick as m
name = sys.argv[1]; e = importlib.import_module(name)
args = re.search(r"bg = make_bg\((.*)\)", open(f"/home/claude/shorts/engine/{name}.py").read()).group(1)
args = re.sub(r"wide=\w+,?\s*", "", args)
bs = eval(f"make_safe_bg({args})", vars(e) | {"make_safe_bg": m.make_safe_bg})
out = f"/home/claude/shorts/out/safe/{name}_safe"
import os; os.makedirs("/home/claude/shorts/out/safe", exist_ok=True)
if "--still" in sys.argv: m.still_safe(bs, e.draw, [5, 15, 25], out + ".png", e.KIND, ui=True, scale=0.3)
else: m.render_safe(e.TOTAL, bs, e.draw, e.S, out + ".mp4", e.KIND)
