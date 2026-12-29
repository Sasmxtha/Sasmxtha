"""Render the terminal-inspired profile artwork. Requires Pillow."""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)
FONTS = Path("C:/Windows/Fonts")
S = 2
BG = "#0b1411"
GREEN = "#8ad7a1"
TEXT = "#e0ebe4"
MUTED = "#94ae9e"


def font(size, mono=True):
    name = "consola.ttf" if mono else "segoeui.ttf"
    try:
        return ImageFont.truetype(str(FONTS / name), size*S)
    except OSError:
        return ImageFont.truetype("DejaVuSansMono.ttf" if mono else "DejaVuSans.ttf", size*S)


def line(d, points, fill, width=1):
    d.line([(round(x*S), round(y*S)) for x,y in points],
           fill=fill, width=width*S, joint="curve")


def text(d, xy, value, size, fill, mono=True):
    d.text((xy[0]*S,xy[1]*S),value,font=font(size,mono),fill=fill)


def field(d, phase):
    # A decorative, animated surface plot with a moving highlight.
    def point(u, v):
        wave = math.sin(u*7 + phase + v*2) * math.cos(v*4 - phase*.5)
        height = (0.5 + 0.5*math.sin(math.pi*u)) * wave
        return (680 + u*398 + v*30, 195 + v*64 - height*40)
    for j in range(17):
        v = j/16
        line(d,[point(k/100,v) for k in range(101)],"#28553b")
    for k in range(31):
        u = k/30
        line(d,[point(u,j/30) for j in range(31)],"#38714d")
    u = (phase/math.tau) % 1
    line(d,[point(u,j/40) for j in range(41)],GREEN,2)


def banner():
    frames = []
    for i in range(48):
        phase = math.tau*i/48
        im = Image.new("RGB",(1120*S,320*S),BG)
        d = ImageDraw.Draw(im)
        line(d,[(0,36),(1120,36)],"#253b30")
        for x in (19,32,45):
            d.ellipse(((x-3)*S,15*S,(x+3)*S,21*S),fill="#456251")
        text(d,(66,8),"sasmxtha / profile",15,MUTED)
        text(d,(54,66),">_",23,GREEN)
        text(d,(53,98),"Sasmitha",64,TEXT)
        if i % 24 < 16:
            line(d,[(340,153),(364,153)],GREEN,2)
        text(d,(56,184),"AI & Data Science student",26,GREEN,False)
        text(d,(56,230),"Machine learning / Robotics / Software",18,MUTED)
        for x in range(672,1100,28):
            line(d,[(x,49),(x,300)],"#14251b")
        for y in range(52,301,25):
            line(d,[(656,y),(1100,y)],"#14251b")
        # Use a periodic phase so the loop joins smoothly.
        field(d,phase*2)
        frames.append(im.resize((1120,320),Image.Resampling.LANCZOS))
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
    im = Image.new("RGB",(540*S,130*S),"#101d16")
    d = ImageDraw.Draw(im)
    line(d,[(0,0),(539,0),(539,129),(0,129),(0,0)],"#314a39")
    text(d,(20,19),f"{index+1:02d} / {category}",15,MUTED)
    text(d,(20,51),title,26,TEXT)
    line(d,[(20,104),(64,104)],GREEN,2)
    for j in range(4):
        pts = []
        for k in range(81):
            t = k/80
            x = 373 + 145*t
            y = 38 + j*15 + 8*math.sin(t*math.tau*1.5 + index + j*.5)
            pts.append((x,y))
        line(d,pts,"#426d50")
    im.resize((540,130),Image.Resampling.LANCZOS).save(ASSETS/(key+".png"),optimize=True)


if __name__ == "__main__":
    banner()
    for i, project in enumerate(PROJECTS):
        card(*project,i)
