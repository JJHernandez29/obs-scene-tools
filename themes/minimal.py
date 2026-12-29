"""Build an in-memory frame renderer without touching the OBS profile."""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps


W, H, FPS = 1920, 1080, 24
HOLD, COUNT = 72, 11
FRAMES = HOLD * COUNT
PAPER, INK, ACCENT = (232, 226, 214), (40, 54, 47), (164, 79, 64)


def make_renderer(media: Path):
    """Read the selected local photos once, then return a frame function."""
    TITLE = ImageFont.truetype("georgiai.ttf", 131)
    BRAND = ImageFont.truetype("bahnschrift.ttf", 30)

    def photo(n):
        im = ImageOps.exif_transpose(Image.open(media / f"{n}.jpg")).convert('RGB')
        im = ImageEnhance.Color(im).enhance(.75)
        im = ImageEnhance.Contrast(im).enhance(.96)
        im = ImageEnhance.Brightness(im).enhance(1.15 if n in (2,7,10) else 1.03)
        focus = {1:(.5,.45),2:(.65,.5),3:(.5,.48),4:(.5,.16),5:(.5,.5),6:(.5,.48),7:(.55,.48),8:(.5,.5),9:(.5,.43),10:(.5,.43),11:(.5,.47)}[n]
        im = ImageOps.fit(im,(1032,864),Image.Resampling.LANCZOS,centering=focus)
        card = Image.new('RGBA',(1056,888),(247,243,234,255))
        card.paste(im,(12,12))
        return card

    CARDS = [photo(n) for n in range(1,12)]
    BASE = Image.new('RGBA',(W,H),(*PAPER,255))
    # A very fine paper texture gives the negative space a printed finish.
    noise = Image.effect_noise((W,H),25).convert('L')
    texture = Image.new('RGBA',(W,H),(80,65,45,0))
    texture.putalpha(noise.point(lambda p: max(0,min(12,(p-85)//8))))
    BASE = Image.alpha_composite(BASE,texture)
    d = ImageDraw.Draw(BASE)
    d.text((140,205),'O N   A I R',font=BRAND,fill=INK)
    d.line((143,267,218,267),fill=ACCENT,width=3)
    d.text((127,345),'Starting',font=TITLE,fill=INK)
    d.text((127,492),'soon.',font=TITLE,fill=INK)
    SHADOW = Image.new('RGBA',(1120,952),(0,0,0,0))
    ImageDraw.Draw(SHADOW).rectangle((32,32,1087,919),fill=(44,38,28,38))
    SHADOW = SHADOW.filter(ImageFilter.GaussianBlur(25))

    def frame(i):
        phase = 2*math.pi*i/FRAMES
        slot, local = divmod(i,HOLD)
        fade = max(0,min(1,(local-52)/19))
        # Smoothstep slows the beginning and end of each dissolve.
        fade = fade*fade*(3-2*fade)
        card = Image.blend(CARDS[slot],CARDS[(slot+1)%COUNT],fade)
        im = BASE.copy()
        x = 779+round(5*math.sin(phase))
        y = 94+round(4*math.cos(phase))
        im.alpha_composite(SHADOW,(x-22,y-17))
        im.alpha_composite(card,(x,y))
        dots=Image.new('RGBA',(W,H),(0,0,0,0))
        d=ImageDraw.Draw(dots)
        for n in range(3):
            alpha=80+round(140*(1+math.sin(phase*3-n*1.1))/2)
            d.ellipse((145+n*23,708,151+n*23,714),fill=(*ACCENT,alpha))
        im=Image.alpha_composite(im,dots)
        return im.convert('RGB')

    return frame
