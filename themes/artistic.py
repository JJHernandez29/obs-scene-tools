"""Build an in-memory frame renderer without touching the OBS profile."""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps


W, H = 1920, 1080
FPS = 24
FRAMES_PER_PHOTO = 48
PHOTO_COUNT = 11
FRAMES = PHOTO_COUNT * FRAMES_PER_PHOTO
SECONDS = FRAMES / FPS
INK = (20, 24, 28)
CREAM = (246, 239, 225)
PAPER = (239, 230, 213)
CORAL = (217, 82, 68)
SAGE = (131, 161, 143)


def make_renderer(media: Path):
    """Read the selected local photos once, then return a frame function."""
    def font(name, size):
        return ImageFont.truetype(name, size)


    F_BRAND = font("bahnschrift.ttf", 66)
    F_KICKER = font("bahnschrift.ttf", 26)
    F_STARTING = font("impact.ttf", 139)
    F_SOON = font("georgiaz.ttf", 169)
    F_BODY = font("georgia.ttf", 31)
    F_HAND = font("segoepr.ttf", 30)
    F_CAPTION = font("bahnschrift.ttf", 27)
    F_SMALL = font("bahnschrift.ttf", 22)


    def load_photo(n):
        path = media / f"{n}.jpg"
        image = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
        image = ImageEnhance.Color(image).enhance(.82)
        image = ImageEnhance.Contrast(image).enhance(1.08)
        image = ImageEnhance.Brightness(image).enhance(1.21 if n in (2, 7, 10) else 1.06)
        return image


    def make_card(image, n):
        centering = {
            1: (.50, .45), 2: (.64, .48), 3: (.50, .50), 4: (.50, .22),
            5: (.50, .52), 6: (.51, .45), 7: (.54, .45), 8: (.50, .46),
            9: (.49, .45), 10: (.50, .42), 11: (.50, .51),
        }[n]
        picture = ImageOps.fit(image, (956, 600), method=Image.Resampling.LANCZOS, centering=centering)
        card = Image.new("RGBA", (1000, 722), (*CREAM, 255))
        card.paste(picture, (22, 22))
        d = ImageDraw.Draw(card)
        d.text((25, 646), "FRAMES BETWEEN STREAMS", font=F_CAPTION, fill=INK)
        d.text((843, 649), f"{n:02d} / 11", font=F_SMALL, fill=CORAL)
        d.line((25, 688, 975, 688), fill=(205, 193, 174), width=2)
        return card


    def make_thumb(image, n):
        picture = ImageOps.fit(image, (129, 99), method=Image.Resampling.LANCZOS)
        thumb = Image.new("RGBA", (139, 124), (*CREAM, 255))
        thumb.paste(picture, (5, 5))
        d = ImageDraw.Draw(thumb)
        d.text((7, 104), f"{n:02d}", font=font("bahnschrift.ttf", 15), fill=INK)
        return thumb


    def background():
        im = Image.new("RGBA", (W, H), (*INK, 255))
        d = ImageDraw.Draw(im)
        for y in range(H):
            c = 19 + round(12 * y / H)
            d.line((0, y, W, y), fill=(c, c + 3, c + 5, 255))
        d.ellipse((1180, -420, 2330, 760), fill=(35, 49, 51, 255))
        d.polygon([(0, 0), (1250, 0), (1470, H), (0, H)], fill=(20, 24, 28, 255))
        # Soft printed-paper grain makes the large dark areas less flat.
        noise = Image.effect_noise((W, H), 44).convert("L")
        grain = Image.new("RGBA", (W, H), (245, 224, 195, 0))
        grain.putalpha(noise.point(lambda p: max(0, min(23, (p - 105) // 5))))
        return Image.alpha_composite(im, grain)


    def left_panel():
        panel = Image.new("RGBA", (680, 730), (0, 0, 0, 0))
        d = ImageDraw.Draw(panel)
        d.rounded_rectangle((0, 0, 679, 729), radius=4, fill=(*PAPER, 255))
        d.rectangle((0, 0, 679, 13), fill=(*CORAL, 255))
        d.text((50, 45), "STUDIO", font=F_BRAND, fill=INK)
        d.text((51, 125), "CHANNEL PREVIEW  /  PERSONAL FREQUENCY", font=F_SMALL, fill=(95, 99, 97))
        d.line((50, 177, 626, 177), fill=(177, 164, 145), width=2)
        d.text((52, 213), "A LITTLE LIFE BETWEEN STREAMS", font=F_KICKER, fill=CORAL)
        d.text((47, 258), "STARTING", font=F_STARTING, fill=INK)
        d.text((42, 390), "Soon.", font=F_SOON, fill=CORAL)
        d.arc((75, 535, 572, 608), 10, 170, fill=(*CORAL, 255), width=4)
        d.text((51, 615), "Good games, good people, good times.", font=F_BODY, fill=INK)
        d.text((52, 675), "Pull up a chair. The stream is almost here.", font=F_SMALL, fill=(90, 94, 92))
        return panel


    PHOTOS_LOADED = [load_photo(i) for i in range(1, PHOTO_COUNT + 1)]
    CARDS = [make_card(im, i + 1) for i, im in enumerate(PHOTOS_LOADED)]
    THUMBS = [make_thumb(im, i + 1) for i, im in enumerate(PHOTOS_LOADED)]
    BASE = background()
    PANEL = left_panel()


    def shadow(size, blur=19, alpha=95):
        sh = Image.new("RGBA", size, (0, 0, 0, 0))
        d = ImageDraw.Draw(sh)
        d.rounded_rectangle((18, 18, size[0] - 18, size[1] - 18), radius=5, fill=(0, 0, 0, alpha))
        return sh.filter(ImageFilter.GaussianBlur(blur))


    CARD_SHADOW = shadow((1040, 760), 23, 145)
    PANEL_SHADOW = shadow((715, 765), 24, 105)
    THUMB_SHADOW = shadow((155, 140), 10, 100)


    def frame(index):
        phase = 2 * math.pi * index / FRAMES
        slot = index // FRAMES_PER_PHOTO
        local = index % FRAMES_PER_PHOTO
        next_slot = (slot + 1) % PHOTO_COUNT
        fade = max(0.0, min(1.0, (local - 36) / 11))
        im = BASE.copy()
        d = ImageDraw.Draw(im)
        # Moving registration lines and a hand-drawn orbit echo the travel photos.
        d.line((30, 44, 1890, 44), fill=(202, 116, 98, 160), width=2)
        d.ellipse((1745, 27, 1772, 54), fill=(*CORAL, 255))
        d.text((1791, 25), "ON DECK", font=F_SMALL, fill=CREAM)
        d.arc((617, 49, 1110, 540), 5 + 4 * math.sin(phase), 105 + 4 * math.sin(phase), fill=(*SAGE, 115), width=3)
        d.text((72, 25), "AN OPENING FRAME  /  STUDIO", font=F_SMALL, fill=CREAM)

        im.alpha_composite(PANEL_SHADOW, (61, 99))
        im.alpha_composite(PANEL, (70, 105))

        # Rear paper card gives depth; the front card cycles through all eleven photos.
        rear = CARDS[next_slot].copy()
        rear.putalpha(rear.getchannel("A").point(lambda a: int(a * .47)))
        im.alpha_composite(rear, (858, 103))
        hero = Image.blend(CARDS[slot], CARDS[next_slot], fade)
        angle = 1.05 * math.sin(phase)
        rotated = hero.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
        x = 827 + round(11 * math.sin(phase + .25)) - (rotated.width - hero.width) // 2
        y = 90 + round(8 * math.cos(phase)) - (rotated.height - hero.height) // 2
        im.alpha_composite(CARD_SHADOW, (x - 16, y - 13))
        im.alpha_composite(rotated, (x, y))

        d = ImageDraw.Draw(im)
        d.text((858, 824), "A PHOTO DIARY IN MOTION", font=F_HAND, fill=CREAM)
        d.line((855, 868, 1820, 868), fill=(183, 186, 176), width=2)
        d.text((1545, 822), "NEXT UP  /  LIVE", font=F_SMALL, fill=(225, 169, 150))

        # A contact sheet keeps every supplied image present throughout the loop.
        thumb_y = 902
        for i, thumb in enumerate(THUMBS):
            tx = 85 + i * 158
            im.alpha_composite(THUMB_SHADOW, (tx - 8, thumb_y - 5))
            im.alpha_composite(thumb, (tx, thumb_y))
            if i == slot:
                d.rectangle((tx - 3, thumb_y - 3, tx + 142, thumb_y + 127), outline=(*CORAL, 255), width=5)
                d.rectangle((tx + 7, thumb_y + 132, tx + 130, thumb_y + 138), fill=(*CORAL, 255))

        d.rectangle((0, H - 11, W, H), fill=(*CORAL, 255))
        # The little dot moves on a closed path so the final frame joins the first.
        dot_x = 1743 + round(13 * math.cos(phase))
        dot_y = 780 + round(13 * math.sin(phase))
        d.ellipse((dot_x - 5, dot_y - 5, dot_x + 5, dot_y + 5), fill=(*CORAL, 255))
        return im.convert("RGB")

    return frame
