"""Product catalogue: the single source of truth is catalogue/products.csv."""
from __future__ import annotations

import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path

COLUMNS = [
    "sku", "status", "category", "tier", "name_it", "name_en", "desc_it", "desc_en",
    "material", "composition_pct", "technique", "dimensions_cm", "weight_g",
    "gi_certified", "gi_cert_ref", "origin_region", "care_it", "care_en",
    "landed_cost_eur", "price_eur", "price_inr", "stock_qty", "photos",
    "stripe_payment_link", "notes",
]
STATUSES = ("draft", "live", "sold_out")
TIERS = ("entry", "core", "halo")
TECHNIQUES = ("sozni", "aari", "kani", "papier-mache", "plain", "other")
PUBLISHED = ("live", "sold_out")


class CatalogueError(ValueError):
    """The CSV is malformed. The message names the line and column."""


def _fail(line, field, msg):
    raise CatalogueError(f"products.csv line {line}, column '{field}': {msg}")


def _money(row, field, line):
    raw = (row.get(field) or "").strip()
    if not raw:
        return None
    try:
        value = Decimal(raw)
    except InvalidOperation:
        _fail(line, field, f"'{raw}' is not a number")
    if value < 0 or not value.is_finite():
        _fail(line, field, f"'{raw}' must be zero or more")
    return value


def _int(row, field, line):
    raw = (row.get(field) or "").strip()
    if not raw:
        return None
    try:
        value = int(raw)
    except ValueError:
        _fail(line, field, f"'{raw}' is not a whole number")
    if value < 0:
        _fail(line, field, f"'{raw}' must be zero or more")
    return value


def _choice(row, field, allowed, line, required=False):
    raw = (row.get(field) or "").strip().lower()
    if not raw:
        if required:
            _fail(line, field, "is required")
        return ""
    if raw not in allowed:
        _fail(line, field, f"'{raw}' is not one of {', '.join(allowed)}")
    return raw


def _bool(row, field, line):
    raw = (row.get(field) or "").strip().lower()
    if raw in ("", "false"):
        return False
    if raw == "true":
        return True
    _fail(line, field, f"'{raw}' must be true or false")


@dataclass(frozen=True)
class Product:
    sku: str
    status: str
    category: str
    tier: str
    name_it: str
    name_en: str
    desc_it: str
    desc_en: str
    material: str
    composition_pct: str
    technique: str
    dimensions_cm: str
    weight_g: int | None
    gi_certified: bool
    gi_cert_ref: str
    origin_region: str
    care_it: str
    care_en: str
    landed_cost_eur: Decimal | None
    price_eur: Decimal | None
    price_inr: Decimal | None
    stock_qty: int | None
    photos: tuple
    stripe_payment_link: str
    notes: str
    line: int = 0

    @classmethod
    def from_row(cls, row: dict, line: int) -> "Product":
        def text(field):
            return (row.get(field) or "").strip()

        sku = text("sku")
        if not sku:
            _fail(line, "sku", "is required")
        photos = tuple(p.strip() for p in text("photos").split(";") if p.strip())
        return cls(
            sku=sku,
            status=_choice(row, "status", STATUSES, line, required=True),
            category=text("category").lower(),
            tier=_choice(row, "tier", TIERS, line),
            name_it=text("name_it"), name_en=text("name_en"),
            desc_it=text("desc_it"), desc_en=text("desc_en"),
            material=text("material"), composition_pct=text("composition_pct"),
            technique=_choice(row, "technique", TECHNIQUES, line),
            dimensions_cm=text("dimensions_cm"),
            weight_g=_int(row, "weight_g", line),
            gi_certified=_bool(row, "gi_certified", line),
            gi_cert_ref=text("gi_cert_ref"),
            origin_region=text("origin_region"),
            care_it=text("care_it"), care_en=text("care_en"),
            landed_cost_eur=_money(row, "landed_cost_eur", line),
            price_eur=_money(row, "price_eur", line),
            price_inr=_money(row, "price_inr", line),
            stock_qty=_int(row, "stock_qty", line),
            photos=photos,
            stripe_payment_link=text("stripe_payment_link"),
            notes=text("notes"),
            line=line,
        )

    # -- convenience -------------------------------------------------------
    @property
    def slug(self) -> str:
        return self.sku.lower()

    @property
    def is_published(self) -> bool:
        return self.status in PUBLISHED

    @property
    def is_sample(self) -> bool:
        return "SAMPLE" in self.sku.upper()

    def name(self, lang: str) -> str:
        return self.name_it if lang == "it" else self.name_en

    def desc(self, lang: str) -> str:
        return self.desc_it if lang == "it" else self.desc_en

    def care(self, lang: str) -> str:
        return self.care_it if lang == "it" else self.care_en


def load_products(path) -> list[Product]:
    path = Path(path)
    try:
        with open(path, newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
            if missing:
                raise CatalogueError(f"{path.name}: missing columns: {', '.join(missing)}")
            products, seen = [], {}
            for line, row in enumerate(reader, start=2):
                if not any((v or "").strip() for v in row.values()):
                    continue  # blank line
                product = Product.from_row(row, line)
                # Page addresses use the lowercase SKU, so 'ZL-007' and 'zl-007' would share one page.
                if product.slug in seen:
                    first_line, first_sku = seen[product.slug]
                    raise CatalogueError(
                        f"products.csv line {line}: duplicate sku '{product.sku}'"
                        f" (first on line {first_line} as '{first_sku}'; capitals do not count)"
                    )
                seen[product.slug] = (line, product.sku)
                products.append(product)
    except UnicodeDecodeError as exc:
        raise CatalogueError(
            f"{path.name} is not UTF-8 (byte {exc.start}). In Excel use File, Save As, 'CSV UTF-8 (comma delimited)'."
        ) from None
    return products
