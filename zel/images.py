"""Image pipeline: responsive WebP variants, OpenGraph share images, brand mark."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps

WIDTHS = (400, 800, 1200)
MAX_BYTES = 300 * 1024                 # no image written to the site may be bigger than this
QUALITIES = (78, 70, 62, 54, 46, 38)   # tried in order until the file fits
OG_SIZE = (1200, 630)
NIGHT_TOP, NIGHT_BOTTOM = (34, 42, 96), (14, 18, 46)
SAFFRON = (233, 168, 32)
OFFWHITE = (250, 246, 238)


@dataclass(frozen=True)
class PhotoSet:
    stem: str
    widths: list
    src_width: int
    src_height: int
    og_name: str

    def height_for(self, width: int) -> int:
        return round(width * self.src_height / self.src_width)


def save_capped(im, path, fmt: str) -> None:
    """Save `im` as WebP or JPEG no bigger than MAX_BYTES: lower the quality step by step, and only if that is
    not enough shrink the picture. Typical photos fit at the first quality; noisy ones need the later steps."""
    extra = {"method": 4} if fmt == "WEBP" else {"optimize": True}
    for quality in QUALITIES:
        im.save(path, fmt, quality=quality, **extra)
        if path.stat().st_size <= MAX_BYTES:
            return
    while path.stat().st_size > MAX_BYTES and im.width > 200:
        im = im.resize((int(im.width * 0.85), int(im.height * 0.85)), Image.LANCZOS)
        im.save(path, fmt, quality=QUALITIES[-1], **extra)


def process_photo(src: Path, dest_dir: Path, stem: str) -> PhotoSet:
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as opened:
        im = ImageOps.exif_transpose(opened)
        if im.has_transparency_data:  # cut-out PNGs: put them on the site's paper colour, not black
            im = Image.alpha_composite(Image.new("RGBA", im.size, OFFWHITE + (255,)), im.convert("RGBA"))
        im = im.convert("RGB")
    w, h = im.size
    widths = [x for x in WIDTHS if x <= w] or [w]
    for target in widths:
        resized = im if target == w else im.resize((target, round(h * target / w)), Image.LANCZOS)
        save_capped(resized, dest_dir / f"{stem}-{target}.webp", "WEBP")
    og_name = f"{stem}-og.jpg"
    save_capped(ImageOps.fit(im, OG_SIZE, Image.LANCZOS, centering=(0.5, 0.4)), dest_dir / og_name, "JPEG")
    return PhotoSet(stem, widths, w, h, og_name)


def _gradient(size, top, bottom):
    w, h = size
    img = Image.new("RGB", size)
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(h - 1, 1)
        draw.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    return img


def draw_crescent(img, cx, cy, r, colour=SAFFRON):
    full = Image.new("L", img.size, 0)
    ImageDraw.Draw(full).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    bite = Image.new("L", img.size, 0)
    o = int(r * 0.42)
    ImageDraw.Draw(bite).ellipse([cx - r + o, cy - r - o // 2, cx + r + o, cy + r - o // 2], fill=255)
    img.paste(Image.new("RGB", img.size, colour), mask=ImageChops.subtract(full, bite))


def make_default_og(dest, name: str, tagline: str) -> None:
    """Brand share image used by pages that have no product photo."""
    img = _gradient(OG_SIZE, NIGHT_TOP, NIGHT_BOTTOM)
    draw_crescent(img, 900, 315, 170)
    d = ImageDraw.Draw(img)
    d.text((90, 270), name, font=ImageFont.load_default(size=96), fill=OFFWHITE, anchor="lm")
    d.text((92, 370), tagline, font=ImageFont.load_default(size=38), fill=SAFFRON, anchor="lm")
    img.save(dest, "JPEG", quality=85)
