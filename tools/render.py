"""Render the profile artwork locally. Requires Pillow and Windows fonts."""
from pathlib import Path
import math
import random
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)
FONTS = Path("C:/Windows/Fonts")


def font(name, size):
    try:
        return ImageFont.truetype(str(FONTS / name), size)
    except OSError:
        return ImageFont.truetype("DejaVuSans.ttf", size)


def star(draw, x, y, r, color):
    draw.polygon([(x, y-r), (x+r*.24, y-r*.24), (x+r, y),
                  (x+r*.24, y+r*.24), (x, y+r), (x-r*.24, y+r*.24),
                  (x-r, y), (x-r*.24, y-r*.24)], fill=color)


def banner():
    w, h = 1120, 360
    kitten = Image.open(ASSETS / "eva-kitten.png").convert("RGBA")
    kitten = kitten.crop(kitten.getbbox())
    kitten.thumbnail((184, 245), Image.Resampling.LANCZOS)
    rng = random.Random(17)
    stars = [(rng.randrange(20,w-20), rng.randrange(12,h-12), rng.uniform(.5,1.7),
              rng.uniform(0,6.28)) for _ in range(100)]
    base = Image.new("RGB", (w,h))
    px = base.load()
    for y in range(h):
        for x in range(w):
            glow = math.exp(-((x-875)/235)**2-((y-172)/170)**2)
            px[x,y] = (int(17+23*glow+5*y/h), int(19+14*glow+3*y/h),
                       int(38+43*glow+6*y/h))
    frames = []
    for i in range(48):
        t = i * math.tau / 48
        im = base.copy()
        d = ImageDraw.Draw(im)
        for x in range(22,w-20,28):
            d.line((x,10,x,h-10), fill=(35,37,61))
        for y in range(20,h-10,28):
            d.line((12,y,w-12,y), fill=(35,37,61))
        for x,y,r,p in stars:
            b = int(115+65*(1+math.sin(t+p))/2)
            d.ellipse((x-r,y-r,x+r,y+r), fill=(b,b-8,min(255,b+45)))
        d.rounded_rectangle((1,1,w-2,h-2), radius=22, outline="#494364", width=2)
        d.ellipse((755,29,1043,317), outline="#564c83", width=2)
        d.ellipse((771,45,1027,301), outline="#7664a3", width=1)
        d.ellipse((728,103,1068,250), outline="#62578a", width=2)
        for phase, col in ((0,"#d5a9ff"),(2.5,"#74ddd6")):
            x = 899+170*math.cos(t+phase)
            y = 176+73*math.sin(t+phase)
            d.ellipse((x-4,y-4,x+4,y+4), fill=col)
        d.rounded_rectangle((48,40,242,68), radius=14, fill="#292442", outline="#66558c")
        d.text((61,44), "CREATIVE PORTFOLIO", font=font("consolab.ttf",15), fill="#d8baff")
        d.text((44,79), "Sasmxtha", font=font("georgiai.ttf",72), fill="#f8ecff")
        d.text((49,174), "AI & Data Science student", font=font("segoeuib.ttf",29), fill="#e5d9ff")
        d.text((50,220), "Exploring intelligent systems, robotics", font=font("segoeui.ttf",23), fill="#c3bddb")
        d.text((50,250), "and playful human–computer experiences.", font=font("segoeui.ttf",23), fill="#c3bddb")
        d.line((50,308,635,308), fill="#544775", width=2)
        end = 50 + int(585*((i % 24)/23))
        d.line((50,308,end,308), fill="#bd91ff", width=2)
        star(d, end, 308, 5, "#e6c4ff")
        y = int(55 + 3*math.sin(t))
        im.paste(kitten, (899-kitten.width//2,y), kitten)
        star(d, 1048, 57, 7+2*math.sin(t), "#e5bcff")
        star(d, 748, 260, 5+math.sin(t+1), "#8ee3dd")
        frames.append(im)
    palette = frames[0].quantize(colors=192)
    indexed = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in frames]
    indexed[0].save(ASSETS/"profile-banner.gif", save_all=True, append_images=indexed[1:],
                    duration=85, loop=0, optimize=True, disposal=1)
    frames[0].save(ASSETS/"profile-banner.png", optimize=True)


PROJECTS = [
    ("eva","EVA","Desktop companion","#c39aff","cat"),
    ("pathseeker","PathSeeker","Travel discovery","#ffba83","map"),
    ("fake-news","Fake News Detection","Machine learning","#80dcd4","news"),
    ("hand-exo","Hand Exo","Rehabilitation robotics","#f5a2c6","hand"),
    ("agcr","AGCR","Autonomous robotics","#b5d990","robot"),
    ("neurotraffic","NeuroTraffic","Project exploration","#9ebaff","traffic"),
]


def card(key, title, subtitle, color, icon):
    im = Image.new("RGB", (540, 154), "#17192e")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,538,152), radius=18, fill="#20223b", outline="#494362", width=2)
    for x in range(390,530,16):
        d.line((x,12,x,140), fill="#292b45")
    d.rounded_rectangle((19,28,111,120), radius=22, fill="#302b49", outline=color, width=2)
    def line(points, width=3):
        d.line(points, fill=color, width=width, joint="curve")
    def circle(box):
        d.ellipse(box, outline=color, width=3)
    if icon == "cat":
        line([(35,73),(39,47),(55,60),(76,60),(92,47),(96,75)])
        d.arc((35,55,96,102), 0,180, fill=color,width=3)
        circle((48,70,54,76)); circle((77,70,83,76))
        line([(61,81),(66,85),(71,81)])
    elif icon == "map":
        circle((48,45,82,79)); circle((60,57,70,67))
        line([(49,72),(65,103),(81,72)])
    elif icon == "news":
        d.rounded_rectangle((39,47,91,100), radius=5, outline=color,width=3)
        for y in (60,70,80,90): line([(49,y),(80,y)],2)
    elif icon == "hand":
        line([(45,83),(38,70),(43,66),(52,77),(52,51),(58,50),(61,70),
              (64,44),(70,44),(71,69),(77,49),(83,51),(81,72),(88,58),
              (94,62),(88,88),(77,101),(57,101),(45,83)])
    elif icon == "robot":
        d.rounded_rectangle((39,60,91,93),radius=8,outline=color,width=3)
        circle((43,86,59,102)); circle((72,86,88,102))
        line([(65,60),(65,48)]); circle((61,43,69,51))
    else:
        d.rounded_rectangle((51,42,79,104),radius=8,outline=color,width=3)
        for y in (48,66,84): circle((58,y,72,y+13))
    d.text((128,40), title, font=font("segoeuib.ttf",27), fill="#f4eaff")
    d.text((129,82), subtitle, font=font("segoeui.ttf",20), fill=color)
    star(d, 503, 28, 6, color)
    im.save(ASSETS / (key+".png"), optimize=True)


if __name__ == "__main__":
    banner()
    for project in PROJECTS:
        card(*project)
