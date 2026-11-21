"""Build-time guards. They encode the brand rules; the build FAILS on any violation.

Each check returns a list of Violation (empty list = pass). Nothing here raises.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from PIL import Image

from .catalogue import PUBLISHED, Product

MARGIN_MULTIPLE = Decimal("2.4")
PLACEHOLDER = "[TO BE FILLED]"

_PASHMINA = re.compile(r"pashmina", re.IGNORECASE)
_BLEND = re.compile(r"pashmina\s+blend|misto\s+pashmina", re.IGNORECASE)
_ALL_PASHMINA = re.compile(r"100\s*%\s*pashmina|pashmina\W*(?:al\s+)?100\s*%", re.IGNORECASE)

# Customer-visible text fields that the honest-labelling guard reads.
LABEL_FIELDS = ("name_it", "name_en", "desc_it", "desc_en", "material", "care_it", "care_en")
# Where a blend must be declared when composition_pct mentions pashmina on an uncertified product.
BLEND_FIELDS = ("name_it", "name_en", "desc_it", "desc_en", "material")
PHOTO_TYPES = (".jpg", ".jpeg", ".png", ".webp")
IPHONE_TIP = "on iPhone choose Settings, Camera, Formats, Most Compatible to take JPG photos"


@dataclass(frozen=True)
class Violation:
    sku: str
    guard: str
    message: str

    def __str__(self) -> str:
        return f"[{self.guard}] {self.sku}: {self.message}"


def _is_published(p: Product) -> bool:
    return p.status in PUBLISHED


# ---- honest labelling -------------------------------------------------------
def lint_text(text: str, gi_certified: bool, composition_pct: str) -> list[str]:
    """Return the offending lines of `text` (empty list = fine).

    A line mentioning "pashmina" is allowed when the product is GI certified, or when that same
    line says "pashmina blend" / "misto pashmina" and composition_pct is filled in.
    Used on catalogue fields and on every generated channel text.
    """
    if gi_certified:
        return []
    bad = []
    for line in text.splitlines() or [text]:
        if not _PASHMINA.search(line):
            continue
        if _BLEND.search(line) and composition_pct.strip():
            continue
        bad.append(line.strip())
    return bad


def check_honest_labelling(p: Product) -> list[Violation]:
    """Applies to every row, draft included: a lie in a draft is a lie waiting to go live."""
    out = []
    for field in LABEL_FIELDS:
        for line in lint_text(getattr(p, field), p.gi_certified, p.composition_pct):
            out.append(Violation(
                p.sku, "honest-labelling",
                f"'{field}' says pashmina but the product is not GI certified"
                f" (allowed: 'pashmina blend' or 'misto pashmina' plus composition_pct): {line!r}",
            ))
    comp = p.composition_pct
    if not p.gi_certified and _PASHMINA.search(comp):
        if _ALL_PASHMINA.search(comp):
            out.append(Violation(
                p.sku, "honest-labelling",
                f"'composition_pct' says {comp!r} but the product is not GI certified: 100% pashmina is never allowed",
            ))
        elif not any(_BLEND.search(getattr(p, f)) for f in BLEND_FIELDS):
            out.append(Violation(
                p.sku, "honest-labelling",
                f"'composition_pct' says {comp!r} but the product is not GI certified"
                " and no name, description or material says 'pashmina blend' or 'misto pashmina'",
            ))
    return out


# ---- margin -----------------------------------------------------------------
def check_margin(p: Product) -> list[Violation]:
    if not _is_published(p):
        return []
    if p.price_eur is None or p.landed_cost_eur is None:
        return [Violation(p.sku, "margin", "price_eur and landed_cost_eur are both needed to check the margin")]
    floor = MARGIN_MULTIPLE * p.landed_cost_eur
    if p.price_eur < floor:
        return [Violation(
            p.sku, "margin",
            f"price {p.price_eur} is below 2.4x landed cost {p.landed_cost_eur} (minimum {floor})",
        )]
    return []


# ---- completeness -----------------------------------------------------------
def check_completeness(p: Product, photos_dir) -> list[Violation]:
    if not _is_published(p):
        return []
    problems = []
    for field in ("name_it", "name_en", "desc_it", "desc_en", "category", "tier"):
        if not getattr(p, field):
            problems.append(f"'{field}' is empty")
    if p.price_eur is None or p.price_eur <= 0:
        problems.append("'price_eur' is missing or zero")
    if not p.photos:
        problems.append("needs at least 1 photo")
    for name in p.photos:
        if not (Path(photos_dir) / name).is_file():
            problems.append(f"photo '{name}' not found in catalogue/photos/")
    return [Violation(p.sku, "completeness", m) for m in problems]


# ---- photo format -------------------------------------------------------------
def check_photo_format(p: Product, photos_dir) -> list[Violation]:
    """Every row, drafts too: the preview build processes draft photos. A missing file is completeness's job."""
    out = []
    for name in p.photos:
        path = Path(photos_dir) / name
        if Path(name).suffix.lower() not in PHOTO_TYPES:
            out.append(Violation(p.sku, "photo-format", f"photo '{name}' must be .jpg, .jpeg, .png or .webp ({IPHONE_TIP})"))
        elif path.is_file():
            try:
                with Image.open(path) as im:
                    im.verify()
            except Exception:  # any Pillow failure means the build would crash on this file
                out.append(Violation(
                    p.sku, "photo-format",
                    f"photo '{name}' is not a readable image, maybe a HEIC photo renamed ({IPHONE_TIP})",
                ))
    return out


# ---- stripe link --------------------------------------------------------------
def check_stripe_link(p: Product) -> list[Violation]:
    link = p.stripe_payment_link
    if _is_published(p) and link and not link.lower().startswith("https://"):
        return [Violation(
            p.sku, "stripe-link",
            f"stripe_payment_link must start with https:// (found {link!r}); paste the whole link from Stripe",
        )]
    return []


# ---- sample safety ----------------------------------------------------------
def check_sample_safety(p: Product) -> list[Violation]:
    if p.is_sample and p.status != "draft":
        return [Violation(p.sku, "sample-safety", f"SAMPLE products must stay status=draft (found '{p.status}')")]
    return []


# ---- certification reference --------------------------------------------------
def check_gi_reference(p: Product) -> list[Violation]:
    """A published product claiming GI certification must carry the real reference."""
    if _is_published(p) and p.gi_certified:
        ref = p.gi_cert_ref.strip()
        if not ref or PLACEHOLDER in ref.upper() or "TO BE FILLED" in ref.upper():
            return [Violation(p.sku, "gi-reference", "gi_certified=true needs the real gi_cert_ref from the supplier paperwork")]
    return []


def check_catalogue(products, photos_dir) -> list[Violation]:
    out: list[Violation] = []
    for p in products:
        out += check_sample_safety(p)
        out += check_honest_labelling(p)
        out += check_margin(p)
        out += check_completeness(p, photos_dir)
        out += check_gi_reference(p)
        out += check_photo_format(p, photos_dir)
        out += check_stripe_link(p)
    return out
