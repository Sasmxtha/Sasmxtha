"""Render the concise portfolio reel. Requires Pillow and PyAV."""
from pathlib import Path
import math
import av
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "docs/media/motion-study.mp4"
U, V, FPS = 96, 14, 24
TAU = math.tau
SLIDES = [
    ("Intelligence in motion", "Sasmitha / Applied AI, robotics and software"),
    ("GTN · Dime Scan", "Digitizing dimensions from engineering drawings"),
    ("Beam Elasticity PINN", "Physics-informed models for structural mechanics"),
    ("Hand Exo", "Gesture-controlled rehabilitation with a robotic glove"),
    ("EVA", "A Windows companion for focus, voice and notes"),
]


def font(name, size):
    try:
        return ImageFont.truetype("C:/Windows/Fonts/" + name, size)
    except OSError:
        return ImageFont.truetype("DejaVuSans.ttf", size)


def shape(mode, i, j):
    u = TAU*i/(U-1 if mode in (2,3) else U)
    v = TAU*j/(V-1 if mode in (2,3) else V)
    if mode == 0:
        r = 1.65+.55*math.cos(3*u)+.16*math.cos(v)
        return r*math.cos(2*u), r*math.sin(2*u), .55*math.sin(3*u)+.16*math.sin(v)
    if mode == 1:
        s = lambda x: math.copysign(abs(x)**.32,x) if x else 0
        r = 1.35+.65*s(math.cos(v))
        return r*s(math.cos(u)), .74*r*s(math.sin(u)), .28*s(math.sin(v))
    if mode == 2:
        x,z = (u/TAU-.5)*4.4, (v/TAU-.5)*3.5
        return x,.7*math.exp(-.38*(x*x+z*z))*math.cos(2*x),z
    if mode == 3:
        x,a = (u/TAU-.5)*2.6,v/TAU
        tips = max(l*math.exp(-((x-c)/.20)**4)
                   for c,l in zip([-1.04,-.52,0,.52,1.04],[.8,1.45,1.7,1.5,1.05]))
        return x,-1.65+a*(1.7+tips),.32*math.cos(x*1.1)*math.sin(a*math.pi)
    lat = (v/TAU-.5)*math.pi
    return 2.05*math.cos(lat)*math.cos(u),2.05*math.sin(lat),2.05*math.cos(lat)*math.sin(u)


def main():
    OUT.parent.mkdir(parents=True,exist_ok=True)
    meshes = [[[shape(m,i,j) for j in range(V)] for i in range(U)] for m in range(5)]
    base = Image.new("RGB",(960,540),"#0a101b")
    d = ImageDraw.Draw(base)
    for x in range(0,960,36): d.line((x,0,x,540),fill="#142031")
    for y in range(0,540,36): d.line((0,y,960,y),fill="#142031")
    d.rectangle((0,0,960,54),fill="#0d1725")
    d.text((28,15),"SASMITHA / SELECTED WORK",font=font("consola.ttf",19),fill="#83d7e5")
    d.rectangle((0,448,960,540),fill="#0d1725")
    title_font, small_font = font("seguisb.ttf",30),font("segoeui.ttf",19)
    total = FPS*12
    with av.open(str(OUT),"w") as container:
        stream = container.add_stream("libx264",rate=FPS)
        stream.width,stream.height,stream.pix_fmt = 960,540,"yuv420p"
        stream.options = {"crf":"22","preset":"fast"}
        for f in range(total):
            t = f/FPS
            chapter = 0 if t < 2 else min(4,1+int((t-2)/2.5))
            local = t if chapter == 0 else (t-2-(chapter-1)*2.5)
            blend = min(1,max(0,local/.5)) if chapter else 1
            blend = blend*blend*(3-2*blend)
            previous = max(0,chapter-1)
            ca,sa = math.cos(t*.5),math.sin(t*.5)
            ct,st = math.cos(.35),math.sin(.35)
            points = []
            for i in range(U):
                row = []
                for j in range(V):
                    p,q = meshes[previous][i][j],meshes[chapter][i][j]
                    x,y,z = [p[k]+(q[k]-p[k])*blend for k in range(3)]
                    rx,rz = x*ca-z*sa,x*sa+z*ca
                    ry,depth = y*ct-rz*st,y*st+rz*ct
                    scale = 78*7/(7-depth)
                    row.append((480+rx*scale,250+ry*scale))
                points.append(row)
            im = base.copy()
            draw = ImageDraw.Draw(im)
            for j in range(V):
                row = [points[i][j] for i in range(U)]
                if chapter in (0,1,4): row.append(row[0])
                draw.line(row,fill="#397887",width=1)
            for i in range(0,U,3):
                draw.line(points[i],fill="#65b5c6",width=1)
            title,description = SLIDES[chapter]
            draw.text((28,456),title,font=title_font,fill="#eef3fb")
            draw.text((29,498),description,font=small_font,fill="#a7b5c9")
            draw.line((730,519,730+195*(f+1)/total,519),fill="#83d7e5",width=2)
            for packet in stream.encode(av.VideoFrame.from_image(im)):
                container.mux(packet)
        for packet in stream.encode():
            container.mux(packet)
    print(OUT)


if __name__ == "__main__":
    main()
