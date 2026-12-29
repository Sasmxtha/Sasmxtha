"""Render the profile banner and project artwork. Requires Pillow."""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)
FONTS = Path("C:/Windows/Fonts")
S = 2


def font(name, size):
    try:
        return ImageFont.truetype(str(FONTS / name), size*S)
    except OSError:
        return ImageFont.truetype("DejaVuSans.ttf", size*S)


def line(draw, points, fill, width=1):
    draw.line([(round(x*S), round(y*S)) for x,y in points],
              fill=fill, width=width*S, joint="curve")


def text(draw, xy, value, face, size, fill):
    draw.text((xy[0]*S, xy[1]*S), value, font=font(face,size), fill=fill)


def diagram(draw, phase):
    # A slowly rotating wireframe torus.
    def project(u,v):
        x = (1.8 + .65*math.cos(v))*math.cos(u)
        y = (1.8 + .65*math.cos(v))*math.sin(u)
        z = .65*math.sin(v)
        a = phase
        x,y = x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a)
        y,z = y*math.cos(.85)-z*math.sin(.85), y*math.sin(.85)+z*math.cos(.85)
        x,z = x*math.cos(.28)+z*math.sin(.28), -x*math.sin(.28)+z*math.cos(.28)
        scale = 47/(1+z*.025)
        return (862+x*scale, 150+y*scale)
    for j in range(16):
        v = math.tau*j/16
        pts = [project(math.tau*k/128,v) for k in range(129)]
        line(draw,pts,"#38536b")
    for i in range(48):
        u = math.tau*i/48
        pts = [project(u,math.tau*k/32) for k in range(33)]
        line(draw,pts,"#57798d")


def banner():
    frames = []
    for i in range(48):
        im = Image.new("RGB",(1120*S,300*S),"#101c2a")
        d = ImageDraw.Draw(im)
        for x in range(648,1120,24):
            line(d,[(x,0),(x,300)],"#192838")
        for y in range(6,300,24):
            line(d,[(648,y),(1120,y)],"#192838")
        line(d,[(54,64),(91,64)],"#73b9ca",2)
        text(d,(52,78),"Sasmitha","seguisb.ttf",62,"#f0f4f7")
        text(d,(55,159),"AI & Data Science","segoeui.ttf",28,"#b7cedb")
        text(d,(55,213),"Machine learning   /   Robotics   /   Software","segoeui.ttf",21,"#92aabd")
        diagram(d,math.tau*i/48)
        frames.append(im.resize((1120,300),Image.Resampling.LANCZOS))
    palette = frames[0].quantize(colors=128)
    indexed = [im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames]
    indexed[0].save(ASSETS/"profile-banner.gif",save_all=True,append_images=indexed[1:],
                    duration=110,loop=0,optimize=True,disposal=1)
    frames[0].save(ASSETS/"profile-banner.png",optimize=True)


PROJECTS = [
    ("eva","EVA","Desktop applications"),
    ("pathseeker","PathSeeker","Travel technology"),
    ("fake-news","Fake News Detection","Machine learning"),
    ("hand-exo","Hand Exo","Rehabilitation robotics"),
    ("agcr","AGCR","Autonomous robotics"),
    ("neurotraffic","NeuroTraffic","Project"),
]


def card(key,title,category,index):
    im = Image.new("RGB",(540*S,130*S),"#142333")
    d = ImageDraw.Draw(im)
    line(d,[(0,0),(539,0),(539,129),(0,129),(0,0)],"#35495a")
    line(d,[(20,31),(20,98)],"#73b9ca",2)
    text(d,(33,31),title,"seguisb.ttf",24,"#edf3f7")
    text(d,(34,69),category,"segoeui.ttf",17,"#a6bfce")
    # Restrained geometric linework varies by project.
    for j in range(6):
        points = []
        for k in range(65):
            t = k/64
            x = 395 + 121*t
            y = 31+j*12 + 9*math.sin(t*math.tau + index*.8+j*.35)
            points.append((x,y))
        line(d,points,"#45677b")
    im.resize((540,130),Image.Resampling.LANCZOS).save(ASSETS/(key+".png"),optimize=True)


if __name__ == "__main__":
    banner()
    for i, project in enumerate(PROJECTS):
        card(*project,i)
