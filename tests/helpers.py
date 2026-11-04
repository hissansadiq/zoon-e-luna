"""Test helpers. `good_row` is a valid, publishable product row."""

from zel.catalogue import COLUMNS, Product


def good_row(**overrides):
    row = {
        "sku": "ZL-TEST-001",
        "status": "live",
        "category": "stole",
        "tier": "core",
        "name_it": "Stola test",
        "name_en": "Test stole",
        "desc_it": "Stola in lana fine con ricamo.",
        "desc_en": "Fine wool stole with embroidery.",
        "material": "fine wool",
        "composition_pct": "100% wool",
        "technique": "sozni",
        "dimensions_cm": "200x70",
        "weight_g": "180",
        "gi_certified": "false",
        "gi_cert_ref": "",
        "origin_region": "Kashmir",
        "care_it": "Lavaggio a secco.",
        "care_en": "Dry clean.",
        "landed_cost_eur": "20.00",
        "price_eur": "55.00",
        "price_inr": "",
        "stock_qty": "3",
        "photos": "test-1.jpg",
        "stripe_payment_link": "",
        "notes": "",
    }
    row.update(overrides)
    assert set(row) == set(COLUMNS), set(row) ^ set(COLUMNS)
    return row


def make_product(**overrides) -> Product:
    return Product.from_row(good_row(**overrides), line=2)
