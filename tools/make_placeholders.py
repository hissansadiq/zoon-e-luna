"""Generate clearly fake placeholder photos for SAMPLE products.

Run: python tools/make_placeholders.py
Only touches files listed on SAMPLE rows of catalogue/products.csv. Real photos are never overwritten
because real SKUs do not contain SAMPLE.
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from zel.catalogue import load_products  # noqa: E402

W, H = 1200, 1500
TIER_COLOURS = {  # (top, bottom) of the night-sky gradient
    "entry": ((38, 48, 104), (16, 20, 52)),
    "core": ((52, 40, 110), (20, 16, 54)),
    "halo": ((26, 54, 96), (10, 18, 44)),
}
SAFFRON = (233, 168, 32)
OFFWHITE = (250, 246, 238)


def gradient(top, bottom):
    img = Image.new("RGB", (W, H))
    px = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        px.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    return img


def crescent(img, cx, cy, r):
    full = Image.new("L", img.size, 0)
    ImageDraw.Draw(full).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    bite = Image.new("L", img.size, 0)
    o = int(r * 0.42)
    ImageDraw.Draw(bite).ellipse([cx - r + o, cy - r - o // 2, cx + r + o, cy + r - o // 2], fill=255)
    mask = ImageChops.subtract(full, bite)
    img.paste(Image.new("RGB", img.size, SAFFRON), mask=mask)


def make(path, tier, sku, index):
    top, bottom = TIER_COLOURS.get(tier, TIER_COLOURS["core"])
    img = gradient(top, bottom)
    crescent(img, W // 2 + (index - 1) * 60, 560, 260)
    d = ImageDraw.Draw(img)
    big = ImageFont.load_default(size=150)
    small = ImageFont.load_default(size=44)
    d.text((W // 2, 1000), "SAMPLE", font=big, fill=OFFWHITE, anchor="mm")
    d.text((W // 2, 1120), f"{sku}  photo {index}", font=small, fill=OFFWHITE, anchor="mm")
    d.text((W // 2, 1190), "placeholder image, not a real product", font=small, fill=SAFFRON, anchor="mm")
    img.save(path, quality=72, optimize=True)


def main():
    out = ROOT / "catalogue" / "photos"
    out.mkdir(parents=True, exist_ok=True)
    for p in load_products(ROOT / "catalogue" / "products.csv"):
        if not p.is_sample:
            continue
        for i, name in enumerate(p.photos, start=1):
            make(out / name, p.tier, p.sku, i)
            print("wrote", out / name)


if __name__ == "__main__":
    main()
