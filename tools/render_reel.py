"""Render the portfolio's silent motion reel. Requires Pillow and PyAV."""
from pathlib import Path
import math
import av
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "media" / "motion-reel-original.mp4"
U, V, FPS, SECONDS = 72, 12, 24, 14
TAU = math.tau
PROJECTS = [
    ("Intelligence in motion", "Sasmitha / Portfolio"),
    ("EVA", "Desktop applications"),
    ("PathSeeker", "Travel technology"),
    ("Fake News Detection", "Machine learning"),
    ("Hand Exo", "Rehabilitation robotics"),
    ("AGCR", "Autonomous robotics"),
    ("NeuroTraffic", "Selected project"),
]


def font(name, size):
    try:
        return ImageFont.truetype("C:/Windows/Fonts/" + name, size)
    except OSError:
        return ImageFont.truetype("DejaVuSans.ttf", size)


def shape(m, u, v):
    if m == 0:
        r = 1.65 + .55*math.cos(3*u) + .16*math.cos(v)
        return r*math.cos(2*u), r*math.sin(2*u), .55*math.sin(3*u)+.16*math.sin(v)
    if m in (1, 2):
        lat = (v/TAU-.5)*math.pi
        return (2.05*math.cos(lat)*math.cos(u), 2.05*math.sin(lat),
                2.05*math.cos(lat)*math.sin(u))
    if m == 4:
        x, along = (u/TAU-.5)*2.6, v/TAU
        tips = max(length*math.exp(-((x-center)/.20)**4)
                   for center,length in zip([-1.04,-.52,0,.52,1.04],[.8,1.45,1.7,1.5,1.05]))
        return x, -1.65+along*(1.7+tips), .32*math.cos(x*1.1)*math.sin(along*math.pi)
    x, z = (u/TAU-.5)*4.4, (v/TAU-.5)*3.5
    y = .65*math.sin(2*x+z)*math.cos(z*1.3) if m == 3 else .42*math.cos(2.5*z)+.24*math.sin(2*x-z)
    return x, y, z


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    meshes = [[shape(m,TAU*i/U,TAU*j/V) for j in range(V) for i in range(U)] for m in range(7)]
    base = Image.new("RGB",(960,540),"#0a101b")
    d = ImageDraw.Draw(base)
    for x in range(0,960,36): d.line((x,0,x,540), fill="#142031")
    for y in range(0,540,36): d.line((0,y,960,y), fill="#142031")
    d.rectangle((0,0,960,57),fill="#0d1725")
    d.text((28,17),"SASMITHA / MOTION STUDY",font=font("consola.ttf",19),fill="#83d7e5")
    d.rectangle((0,451,960,540),fill="#0d1725")
    title_font, small_font = font("seguisb.ttf",29), font("segoeui.ttf",18)
    with av.open(str(OUT),"w") as container:
        stream = container.add_stream("libx264",rate=FPS)
        stream.width, stream.height, stream.pix_fmt = 960,540,"yuv420p"
        stream.options = {"crf":"22","preset":"fast"}
        for frame_index in range(FPS*SECONDS):
            time = frame_index/FPS
            chapter = min(6,int(time/2))
            nxt = min(6,chapter+1)
            blend = min(1,max(0,(time%2-1.35)/.65)) if chapter < 6 else 0
            blend = blend*blend*(3-2*blend)
            angle, tilt = time*.65, .35
            ca, sa, ct, st = math.cos(angle),math.sin(angle),math.cos(tilt),math.sin(tilt)
            points = []
            for p,q in zip(meshes[chapter],meshes[nxt]):
                x,y,z = [p[k]+(q[k]-p[k])*blend for k in range(3)]
                rx, rz = x*ca-z*sa, x*sa+z*ca
                ry, depth = y*ct-rz*st, y*st+rz*ct
                scale = 78*7/(7-depth)
                points.append((480+rx*scale,252+ry*scale,depth))
            im = base.copy()
            draw = ImageDraw.Draw(im)
            for j in range(V):
                row = points[j*U:(j+1)*U]
                if chapter < 3 and nxt < 3: row = row + [row[0]]
                draw.line([(p[0],p[1]) for p in row],fill="#397887",width=1)
            for i in range(0,U,3):
                col = [points[j*U+i] for j in range(V)]
                draw.line([(p[0],p[1]) for p in col],fill="#65b5c6",width=1)
            title, category = PROJECTS[chapter]
            draw.text((28,459),title,font=title_font,fill="#eef3fb")
            draw.text((29,502),category,font=small_font,fill="#a7b5c9")
            draw.line((730,516,730+195*(frame_index+1)/(FPS*SECONDS),516),fill="#83d7e5",width=2)
            for packet in stream.encode(av.VideoFrame.from_image(im)):
                container.mux(packet)
        for packet in stream.encode():
            container.mux(packet)
    print(OUT)


if __name__ == "__main__":
    main()
