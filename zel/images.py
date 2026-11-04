"""Image pipeline: responsive WebP variants, OpenGraph share images, brand mark."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps

WIDTHS = (400, 800, 1200)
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


def process_photo(src: Path, dest_dir: Path, stem: str) -> PhotoSet:
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as opened:
        im = ImageOps.exif_transpose(opened).convert("RGB")
    w, h = im.size
    widths = [x for x in WIDTHS if x <= w] or [w]
    for target in widths:
        resized = im if target == w else im.resize((target, round(h * target / w)), Image.LANCZOS)
        resized.save(dest_dir / f"{stem}-{target}.webp", "WEBP", quality=78, method=4)
    og_name = f"{stem}-og.jpg"
    ImageOps.fit(im, OG_SIZE, Image.LANCZOS, centering=(0.5, 0.4)).save(dest_dir / og_name, "JPEG", quality=82)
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
