"""Thumbnail (1280x720) + Beitrag (1080x1080) für Zusammenschnitt 2 aus 3D-Standbildern. Dynamisch: schräge Karten, Strahlen, Funken, kein Text."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
D="/home/claude/dl/"
def bg(W,H):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        t=y/H; d.line([(0,y),(W,y)],fill=(int(255-20*t),int(170+40*t),int(60+90*t)))
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov); cx,cy=W/2,H*0.55
    for i in range(24):
        if i%2: continue
        a0=i*2*math.pi/24; a1=a0+2*math.pi/24; R=3*max(W,H)
        od.polygon([(cx,cy),(cx+R*math.cos(a0),cy+R*math.sin(a0)),(cx+R*math.cos(a1),cy+R*math.sin(a1))],fill=(255,255,255,45))
    im.paste(ov,(0,0),ov); return im
def card(path,h,ang):
    s=Image.open(D+path).convert("RGB"); w=int(h*s.width/s.height); s=s.resize((w,h),Image.LANCZOS)
    b=int(h*0.035); c=Image.new("RGBA",(w+2*b,h+2*b),(255,255,255,255)); c.paste(s,(b,b))
    m=Image.new("L",c.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,c.size[0]-1,c.size[1]-1],radius=b*2,fill=255); c.putalpha(m)
    return c.rotate(ang,expand=True,resample=Image.BICUBIC)
def put(im,c,x,y):
    sh=Image.new("RGBA",c.size,(0,0,0,0)); sh.putalpha(c.getchannel("A").point(lambda v:int(v*0.35)))
    sh=sh.filter(ImageFilter.GaussianBlur(14)); im.paste(sh,(x-c.size[0]//2+12,y-c.size[1]//2+18),sh); im.paste(c,(x-c.size[0]//2,y-c.size[1]//2),c)
def sparkles(im,n,seed):
    d=ImageDraw.Draw(im); random.seed(seed); W,H=im.size
    for _ in range(n):
        x,y,r=random.uniform(0,W),random.uniform(0,H),random.uniform(8,22)*W/2560
        d.polygon([(x,y-r),(x+r*.2,y-r*.2),(x+r,y),(x+r*.2,y+r*.2),(x,y+r),(x-r*.2,y+r*.2),(x-r,y),(x-r*.2,y-r*.2)],fill=(255,248,200))
def play(im,x,y,r):
    d=ImageDraw.Draw(im); d.ellipse([x-r,y-r+8,x+r,y+r+8],fill=(0,0,0)); d.ellipse([x-r,y-r,x+r,y+r],fill=(255,255,255))
    q=int(r*.86); d.ellipse([x-q,y-q,x+q,y+q],fill=(255,158,38)); d.polygon([(x-r*.26,y-r*.46),(x+r*.52,y),(x-r*.26,y+r*.46)],fill=(255,255,255))
W,H=2560,1440; im=bg(W,H)
put(im,card("st_bush_duck.png",1050,9),560,760); put(im,card("st_cookie.png",1050,-8),2000,760); put(im,card("st_pip_hide.png",1200,2),1280,720)
sparkles(im,40,3); im.resize((1280,720),Image.LANCZOS).save("/home/claude/minikick-videos/thumbnails/week52/Thumbnail_Rueckblick_2.png")
S=2160; im=bg(S,S)
put(im,card("st_hedge_pig.png",1000,-10),560,620); put(im,card("st_bush_duck.png",1000,9),1600,620)
put(im,card("st_cookie.png",1000,7),620,1560); put(im,card("st_pip_hide.png",1080,-5),1560,1540)
sparkles(im,40,8); play(im,S//2,S//2,170)
im.resize((1080,1080),Image.LANCZOS).save("/home/claude/minikick-videos/thumbnails/week52/Beitrag_Rueckblick_2.png")
