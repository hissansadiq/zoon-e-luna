import csv
from decimal import Decimal
from pathlib import Path

import pytest

from tests.helpers import good_row, make_product
from zel.catalogue import COLUMNS, CatalogueError, Product, load_products

ROOT = Path(__file__).resolve().parent.parent
SEED = ROOT / "catalogue" / "products.csv"


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)


def test_parses_good_row():
    p = make_product(price_inr="4500", photos="a.jpg; b.jpg", gi_certified="TRUE")
    assert p.price_eur == Decimal("55.00")
    assert p.landed_cost_eur == Decimal("20.00")
    assert p.price_inr == Decimal("4500")
    assert p.stock_qty == 3
    assert p.photos == ("a.jpg", "b.jpg")
    assert p.gi_certified is True
    assert p.slug == "zl-test-001"
    assert p.name("it") == "Stola test" and p.name("en") == "Test stole"


def test_empty_optional_numbers_are_none():
    p = make_product(price_eur="", landed_cost_eur="", stock_qty="", weight_g="")
    assert p.price_eur is None and p.landed_cost_eur is None and p.stock_qty is None


@pytest.mark.parametrize(
    "field,value",
    [
        ("status", "published"),
        ("tier", "luxury"),
        ("technique", "knitting"),
        ("price_eur", "fifty"),
        ("stock_qty", "2.5"),
        ("gi_certified", "maybe"),
        ("price_eur", "-1"),
    ],
)
def test_bad_values_raise_with_line_number(field, value):
    with pytest.raises(CatalogueError) as exc:
        Product.from_row(good_row(**{field: value}), line=7)
    assert "line 7" in str(exc.value) and field in str(exc.value)


def test_duplicate_sku_rejected(tmp_path):
    f = tmp_path / "p.csv"
    write_csv(f, [good_row(), good_row()])
    with pytest.raises(CatalogueError, match="duplicate"):
        load_products(f)


def test_missing_column_rejected(tmp_path):
    f = tmp_path / "p.csv"
    f.write_text("sku,status\nA,draft\n", encoding="utf-8")
    with pytest.raises(CatalogueError, match="columns"):
        load_products(f)


def test_is_published():
    assert make_product(status="live").is_published
    assert make_product(status="sold_out").is_published
    assert not make_product(status="draft").is_published


# ---- seed data rules -------------------------------------------------------
def test_seed_has_six_samples_two_per_tier_all_draft():
    products = load_products(SEED)
    assert len(products) == 6
    for tier in ("entry", "core", "halo"):
        assert sum(p.tier == tier for p in products) == 2
    for p in products:
        assert p.status == "draft", p.sku
        assert "SAMPLE" in p.sku, p.sku
        assert p.photos, p.sku


def test_seed_photos_exist():
    for p in load_products(SEED):
        for name in p.photos:
            assert (ROOT / "catalogue" / "photos" / name).is_file(), name


def test_seed_has_no_invented_credentials():
    """No certification numbers, reviews, press or artisan names in sample data."""
    raw = SEED.read_text(encoding="utf-8").lower()
    for word in ("review", "testimonial", "as seen", "featured in", "artisan name", "master "):
        assert word not in raw, word
    for p in load_products(SEED):
        assert p.gi_cert_ref in ("", "[TO BE FILLED]"), p.sku
