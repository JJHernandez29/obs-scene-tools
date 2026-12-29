"""Render standalone OBS overlays. By default, print a plan and exit."""

import argparse
import importlib
from pathlib import Path


W, H = 2560, 1440
CREAM = "#F2EDE2"
GREEN = "#233D32"
SAGE = "#A6B49D"
MUTED = "#718076"
TITLES = {
    "starting": ("Starting", "soon."),
    "brb": ("Be right", "back."),
    "ending": ("Thanks for", "watching."),
}
STYLES = (
    "starting-chat.css",
    "streamlabs-chat.css",
    "streamlabs-alerts.css",
    "streamlabs-custom-alert.css",
)


def font(size, serif=False):
    from PIL import ImageFont

    name = "georgiai.ttf" if serif else "segoeui.ttf"
    try:
        return ImageFont.truetype(name, size)
    except OSError:
        return ImageFont.load_default(size=size)


def spaced(draw, xy, text, size, color, spacing=8):
    x, y = xy
    face = font(size)
    for ch in text:
        draw.text((x, y), ch, font=face, fill=color)
        x += draw.textlength(ch, font=face) + spacing


def browser_page(slug, lines):
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>{' '.join(lines)}</title>
<style>
html,body {{margin:0;width:100%;height:100%;overflow:hidden;background:#F2EDE2}}
img {{width:100%;height:100%;object-fit:contain;display:block}}
.dots {{position:absolute;left:6.4%;top:60%;display:flex;gap:17px}}
i {{width:8px;height:8px;background:#718076;border-radius:50%;animation:breathe 5s ease-in-out infinite}}
i:nth-child(2) {{animation-delay:.6s}}
i:nth-child(3) {{animation-delay:1.2s}}
@keyframes breathe {{
  0%,100% {{opacity:.25;transform:translateY(0)}}
  50% {{opacity:.85;transform:translateY(-3px)}}
}}
@media(prefers-reduced-motion:reduce) {{i {{animation:none}}}}
</style>
<img src="{slug}.png" alt="{' '.join(lines)}">
<div class="dots" aria-hidden="true"><i></i><i></i><i></i></div>
</html>
"""


def render_package(out, label):
    from PIL import Image, ImageDraw

    for slug, lines in TITLES.items():
        image = Image.new("RGB", (W, H), CREAM)
        draw = ImageDraw.Draw(image)
        draw.rectangle((1632, 0, W, H), fill=GREEN)
        if slug == "brb":
            spaced(draw, (1776, 280), "CHAT", 24, SAGE, 7)
        else:
            for inset in range(6):
                radius = 390 + inset * 82
                draw.ellipse(
                    (2100 - radius, 660 - radius, 2100 + radius, 660 + radius),
                    outline="#3A5144", width=2,
                )
            draw.text((2100, 660), label[:2], font=font(310, True), fill="#D7DFCD", anchor="mm")
        spaced(draw, (160, 160), label, 34, GREEN, 12)
        draw.line((164, 270, 270, 270), fill=SAGE, width=4)
        for index, line in enumerate(lines):
            draw.text((144, 405 + index * 194), line, font=font(170, True), fill=GREEN)
        if slug != "starting":
            draw.line((164, 1210, 1470, 1210), fill="#D8DCCE", width=2)
            spaced(draw, (164, 1260), label, 22, MUTED, 5)
        image.save(out / f"{slug}.png")
        (out / f"{slug}.html").write_text(browser_page(slug, lines), encoding="utf-8")

    overlay = Image.new("RGBA", (W, H))
    draw = ImageDraw.Draw(overlay)
    draw.rectangle((1972, 60, 2500, 361), outline=CREAM, width=4)
    draw.rectangle((1972, 361, 2500, 413), fill=CREAM)
    spaced(draw, (1996, 367), label, 24, GREEN, 6)
    draw.ellipse((2464, 383, 2474, 393), fill=GREEN)
    overlay.save(out / "gameplay-frame.png")

    panel = Image.new("RGBA", (W, H))
    draw = ImageDraw.Draw(panel)
    draw.rounded_rectangle((180, 916, 940, 1296), radius=5, fill=GREEN, outline=SAGE, width=1)
    spaced(draw, (212, 940), "CHAT", 24, "#D7DFCD", 6)
    draw.line((212, 988, 908, 988), fill="#4B6255", width=1)
    panel.save(out / "starting-chat-panel.png")

    for style in STYLES:
        (out / style).write_bytes((Path(__file__).parent / "styles" / style).read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true", help="Create a new build directory in the current folder.")
    parser.add_argument("--label", default="STUDIO", help="Short label for the standard overlays.")
    parser.add_argument("--theme", choices=("minimal", "artistic", "studio"), help="Preview a photo theme instead.")
    parser.add_argument("--media", type=Path, help="Local input directory for a photo theme.")
    parser.add_argument("--frame", type=int, default=0)
    args = parser.parse_args()
    if bool(args.theme) != bool(args.media):
        parser.error("Supply --theme and --media together.")
    if args.frame < 0 or (args.frame and not args.theme):
        parser.error("Use a nonnegative frame number with a photo theme.")
    label = args.label.strip().upper()
    if not 1 <= len(label) <= 14 or not label.isascii() or not label.replace(" ", "").isalnum():
        parser.error("Use 1 to 14 letters, digits or spaces for the label.")
    if args.theme:
        print(f"Plan: render one {args.theme} preview at frame {args.frame}.")
    else:
        print("Plan: three holding pages, five PNGs and four widget styles.")
    if not args.build:
        print("Dry run. Use --build to create a new build directory.")
        return

    out = Path("build")
    if out.exists() or out.is_symlink():
        parser.error("The build path already exists. Choose a fresh working directory.")
    if args.theme:
        module = importlib.import_module(f"themes.{args.theme}")
        if args.frame >= module.FRAMES:
            parser.error(f"Use a frame number below {module.FRAMES}.")
        image = module.make_renderer(args.media)(args.frame)
        out.mkdir()
        image.save(out / f"{args.theme}.png")
    else:
        out.mkdir()
        render_package(out, label)
    print("Created build/.")


if __name__ == "__main__":
    main()
