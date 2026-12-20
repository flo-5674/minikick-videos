import sys, cairocffi as cairo
from PIL import Image
sys.path.insert(0, "/home/claude/shorts/kids"); sys.path.insert(0, "/home/claude/shorts/engine")
from brand import logo, pill_text
W, H = 2560, 1440
bg = Image.open("/home/claude/dl/bn/c1.png").convert("RGB").resize((2816, 1584), Image.LANCZOS).crop((128, 144, 128 + W, 144 + H))
bg.save("/tmp/bg.png")
s = cairo.ImageSurface.create_from_png("/tmp/bg.png"); c = cairo.Context(s)
logo(c, 1318, 595, 160)
pill_text(c, 1318, 728, "Wordless animated shorts · New every day", 29)
s.write_to_png("/tmp/banner.png")
Image.open("/tmp/banner.png").convert("RGB").save("Minikick_Banner_3D.jpg", quality=92, optimize=True)
