"""Build an in-memory frame renderer without touching the OBS profile."""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps


W, H = 1920, 1080
FPS, SECONDS = 30, 12
FRAMES = FPS * SECONDS
RED = (235, 4, 0)
WHITE = (247, 244, 238)
MUTED = (183, 184, 184)


def make_renderer(media: Path):
    """Read the selected local photos once, then return a frame function."""
    def font(name, size):
        return ImageFont.truetype(name, size)


    F_HUGE = font("impact.ttf", 224)
    F_SOON = font("impact.ttf", 290)
    F_BRAND = font("arialbd.ttf", 68)
    F_LABEL = font("arialbd.ttf", 30)
    F_SMALL = font("arialbd.ttf", 25)
    F_TINY = font("bahnschrift.ttf", 23)


    def gradient_background():
        im = Image.new("RGBA", (W, H), (13, 15, 18, 255))
        d = ImageDraw.Draw(im)
        for y in range(H):
            shade = int(14 + 12 * y / H)
            d.line((0, y, W, y), fill=(shade, shade + 1, shade + 3, 255))
        for x in range(0, W, 75):
            d.line((x, 0, x - 320, H), fill=(58, 60, 62, 55), width=1)
        for y in range(0, H, 75):
            d.line((0, y, W, y), fill=(59, 60, 62, 55), width=1)
        d.polygon([(0, 0), (1130, 0), (900, H), (0, H)], fill=(12, 14, 18, 238))
        d.polygon([(0, 0), (880, 0), (740, H), (0, H)], fill=(7, 8, 12, 245))
        return im


    def photo_setup():
        photo = Image.open(media / "cover.jpg").convert("RGB")
        photo = ImageEnhance.Contrast(photo).enhance(1.18)
        photo = ImageEnhance.Color(photo).enhance(.85)
        photo = ImageEnhance.Brightness(photo).enhance(.77)
        photo = photo.resize((1530, 1160), Image.Resampling.LANCZOS)
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).polygon([(1090, 0), (W, 0), (W, H), (925, H)], fill=255)
        return photo, mask


    def small_photo_card():
        photo = Image.open(media / "banner.jpg").convert("RGB")
        photo = ImageEnhance.Brightness(photo).enhance(1.45)
        photo = ImageEnhance.Contrast(photo).enhance(1.14)
        photo = ImageOps.fit(photo, (345, 245), method=Image.Resampling.LANCZOS)
        card = Image.new("RGBA", (377, 278), (241, 238, 229, 255))
        card.paste(photo, (16, 16))
        card = card.rotate(4, resample=Image.Resampling.BICUBIC, expand=True)
        return card


    def avatar_badge():
        im = Image.open(media / "avatar.png").convert("RGB")
        im = ImageOps.fit(im, (126, 126), method=Image.Resampling.LANCZOS)
        mask = Image.new("L", (126, 126), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 125, 125), fill=255)
        badge = Image.new("RGBA", (130, 130), (0, 0, 0, 0))
        badge.paste(im, (2, 2), mask)
        return badge


    def static_overlay():
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle((95, 70, 110, 144), fill=RED)
        d.text((134, 65), "STUDIO", font=F_BRAND, fill=WHITE, stroke_width=0)
        d.text((138, 147), "CHANNEL PREVIEW", font=F_TINY, fill=(212, 211, 208))
        d.line((95, 207, 866, 207), fill=(138, 35, 34), width=3)
        d.text((102, 252), "GOOD GAMES  /  GOOD FRIENDS  /  GOOD TIMES", font=F_SMALL, fill=RED)
        d.text((93, 325), "STARTING", font=F_HUGE, fill=WHITE, stroke_width=1, stroke_fill=WHITE)
        d.text((91, 530), "SOON", font=F_SOON, fill=WHITE, stroke_width=1, stroke_fill=WHITE)
        d.line((103, 832, 775, 832), fill=RED, width=6)
        d.text((255, 895), "STUDIO", font=F_LABEL, fill=WHITE)
        d.text((255, 940), "HANG OUT. WE'LL BE LIVE SHORTLY.", font=F_TINY, fill=MUTED)
        d.line((94, 1044, 1830, 1044), fill=(92, 93, 97), width=2)
        d.text((96, 1007), "THE SESSION IS ABOUT TO START", font=F_TINY, fill=(179, 181, 181))
        d.text((1660, 1007), "STANDBY", font=F_TINY, fill=WHITE)
        return im


    BG = gradient_background()
    PHOTO, PHOTO_MASK = photo_setup()
    CARD = small_photo_card()
    AVATAR = avatar_badge()
    OVERLAY = static_overlay()


    def frame(index):
        phase = 2 * math.pi * index / FRAMES
        im = BG.copy()
        px = 830 + round(20 * math.sin(phase))
        py = -32 + round(10 * math.cos(phase))
        photo_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        photo_layer.paste(PHOTO, (px, py))
        photo_layer.putalpha(PHOTO_MASK)
        im = Image.alpha_composite(im, photo_layer)

        moving = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        md = ImageDraw.Draw(moving)
        sweep = 1190 + round(520 * (1 + math.sin(phase - math.pi / 2)) / 2)
        md.polygon([(sweep - 210, 0), (sweep - 155, 0), (sweep + 90, H), (sweep + 30, H)], fill=(255, 85, 68, 24))
        md.polygon([(1095, 0), (1113, 0), (945, H), (927, H)], fill=(235, 4, 0, 236))
        md.polygon([(1120, 0), (1130, 0), (961, H), (951, H)], fill=(255, 232, 225, 80))
        md.rectangle((0, 0, W, 18), fill=(235, 4, 0, 230))
        md.rectangle((0, H - 17, W, H), fill=(235, 4, 0, 230))
        scan_y = round((index / FRAMES) * (H + 170)) - 100
        md.rectangle((1090, scan_y, W, scan_y + 2), fill=(255, 210, 200, 80))
        for n in range(32):
            x = 60 + ((n * 211) % 950)
            y = 36 + ((n * 331 + round(40 * math.sin(phase + n))) % 1000)
            r = 1 + n % 2
            md.ellipse((x - r, y - r, x + r, y + r), fill=(245, 100, 90, 85 + (n % 4) * 20))
        im = Image.alpha_composite(im, moving)

        card_y = 109 + round(9 * math.sin(phase))
        card_shadow = Image.new("RGBA", CARD.size, (0, 0, 0, 0))
        card_shadow.putalpha(CARD.getchannel("A").filter(ImageFilter.GaussianBlur(16)))
        im.alpha_composite(card_shadow, (1450, card_y + 13))
        im.alpha_composite(CARD, (1450, card_y))

        avatar_x, avatar_y = 103, 875
        d = ImageDraw.Draw(im)
        pulse = round(2 * math.sin(phase))
        d.ellipse((avatar_x - 5 - pulse, avatar_y - 5 - pulse, avatar_x + 135 + pulse, avatar_y + 135 + pulse), outline=RED, width=5)
        im.alpha_composite(AVATAR, (avatar_x, avatar_y))
        im = Image.alpha_composite(im, OVERLAY)
        d = ImageDraw.Draw(im)
        glow = 160 + round(80 * (1 + math.sin(phase)) / 2)
        d.ellipse((849, 95, 869, 115), fill=(235, 4, 0, glow))
        d.rectangle((95, 1053, 95 + round(650 * (1 + math.sin(phase - math.pi / 2)) / 2), 1060), fill=RED)
        return im.convert("RGB")

    return frame
