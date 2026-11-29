"""Generate logo variants, favicons and the social share image from the source logo.

Source: _src/logo-youtube.jpg (the channel avatar, 900x900).
Output: static/img/*
Run:    _build/.venv/bin/python _build/make_assets.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_src" / "logo-youtube.jpg"
OUT = ROOT / "static" / "img"
OUT.mkdir(parents=True, exist_ok=True)

GOLD = (212, 175, 55)
GOLD_LIGHT = (241, 213, 122)
BLACK = (10, 10, 10)
WHITE = (242, 239, 230)


def circle_logo(size: int) -> Image.Image:
    """Crop the black disc out of the square avatar and return it on a transparent background."""
    img = Image.open(SRC).convert("RGB")
    w, h = img.size
    # The disc spans roughly 8%..92% of the avatar; crop slightly inside the edge.
    pad = int(w * 0.075)
    img = img.crop((pad, pad, w - pad, h - pad)).resize((size * 2, size * 2), Image.LANCZOS)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, img.size[0] - 1, img.size[1] - 1), fill=255)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out.resize((size, size), Image.LANCZOS)


def save_logos() -> Image.Image:
    for size, name in [(512, "logo-512.png"), (192, "logo-192.png"), (96, "logo-96.png")]:
        circle_logo(size).save(OUT / name, optimize=True)
    # Apple touch icon: opaque black square, logo centred.
    apple = Image.new("RGB", (180, 180), BLACK)
    apple.paste(circle_logo(172), (4, 4), circle_logo(172))
    apple.save(OUT / "apple-touch-icon.png", optimize=True)
    # Favicon: gold ring around the logo so it stays readable on light browser tabs.
    base = circle_logo(256)
    ring = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)
    d.ellipse((0, 0, 255, 255), fill=GOLD + (255,))
    inner = base.resize((232, 232), Image.LANCZOS)
    ring.paste(inner, (12, 12), inner)
    ring.save(OUT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    ring.resize((64, 64), Image.LANCZOS).save(OUT / "favicon-64.png", optimize=True)
    return base


def font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    name = "Georgia Bold.ttf" if bold else "Georgia.ttf"
    return ImageFont.truetype(f"/System/Library/Fonts/Supplemental/{name}", size)


def grid_background(w: int, h: int) -> Image.Image:
    img = Image.new("RGB", (w, h), BLACK)
    d = ImageDraw.Draw(img)
    step = 60
    for x in range(0, w, step):
        d.line([(x, 0), (x, h)], fill=(26, 24, 16), width=1)
    for y in range(0, h, step):
        d.line([(0, y), (w, y)], fill=(26, 24, 16), width=1)
    return img


def og_image(logo: Image.Image) -> None:
    w, h = 1200, 630
    img = grid_background(w, h)
    d = ImageDraw.Draw(img)
    # Gold frame.
    d.rectangle((24, 24, w - 25, h - 25), outline=GOLD, width=2)
    lg = logo.resize((300, 300), Image.LANCZOS)
    img.paste(lg, (90, (h - 300) // 2), lg)
    x = 440
    d.text((x, 190), "TRUTH", font=font(104), fill=WHITE)
    tw = d.textlength("TRUTH", font=font(104))
    d.text((x + tw, 190), "GRID", font=font(104), fill=GOLD)
    d.rectangle((x, 330, x + 120, 334), fill=GOLD)
    d.text((x, 360), "Unbiased news. Real debates.", font=font(40, bold=False), fill=WHITE)
    d.text((x, 412), "A voice for the common man.", font=font(40, bold=False), fill=WHITE)
    d.text((x, 490), "#NoBiasNews   #BreakingBias", font=font(30), fill=GOLD_LIGHT)
    img.save(OUT / "og-image.jpg", quality=90, optimize=True)


def founder_photo() -> None:
    """Circular founder portrait from his channel photo (_src/founder-youtube.jpg)."""
    src = ROOT / "_src" / "founder-youtube.jpg"
    if not src.exists():
        return
    img = Image.open(src).convert("RGB")
    img = img.crop((90, 30, 810, 750)).resize((320, 320), Image.LANCZOS)  # centre on the face
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 319, 319), fill=255)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    out.save(OUT / "founder.png", optimize=True)


if __name__ == "__main__":
    founder_photo()
    logo = save_logos()
    og_image(logo)
    print("assets written to", OUT)
