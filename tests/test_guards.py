"""Every guard: proven to FAIL on a bad row and PASS on a good one."""
from pathlib import Path

import pytest

from tests.helpers import make_product
from zel.catalogue import load_products
from zel.guards import (
    check_catalogue,
    check_completeness,
    check_gi_reference,
    check_honest_labelling,
    check_margin,
    check_sample_safety,
    lint_text,
)

ROOT = Path(__file__).resolve().parent.parent


# ---- margin guard -----------------------------------------------------------
def test_margin_passes_on_good_row():
    assert check_margin(make_product(landed_cost_eur="20.00", price_eur="55.00")) == []


def test_margin_passes_at_exactly_2_4x():
    assert check_margin(make_product(landed_cost_eur="25.00", price_eur="60.00")) == []


def test_margin_fails_just_below_2_4x():
    v = check_margin(make_product(landed_cost_eur="25.00", price_eur="59.99"))
    assert len(v) == 1 and v[0].guard == "margin" and v[0].sku == "ZL-TEST-001"


def test_margin_fails_when_cost_missing_on_live():
    assert check_margin(make_product(landed_cost_eur="")) != []


def test_margin_applies_to_sold_out_but_not_draft():
    assert check_margin(make_product(status="sold_out", price_eur="30")) != []
    assert check_margin(make_product(status="draft", price_eur="30")) == []


# ---- honest-labelling guard -------------------------------------------------
@pytest.mark.parametrize("field", ["name_it", "name_en", "desc_it", "desc_en"])
def test_pashmina_in_any_text_field_fails_when_not_certified(field):
    p = make_product(**{field: "Stola in Pashmina morbida"})
    v = check_honest_labelling(p)
    assert len(v) == 1 and v[0].guard == "honest-labelling" and field in v[0].message


def test_pashmina_is_case_insensitive():
    assert check_honest_labelling(make_product(name_en="PASHMINA stole")) != []
    assert check_honest_labelling(make_product(name_en="pAsHmInA stole")) != []


def test_pashmina_passes_when_certified():
    p = make_product(name_en="Pashmina stole", gi_certified="true", gi_cert_ref="REF-1")
    assert check_honest_labelling(p) == []


def test_blend_phrase_with_composition_passes_in_english_and_italian():
    p = make_product(
        name_en="Pashmina blend stole", name_it="Stola misto pashmina",
        composition_pct="70% wool, 30% pashmina",
    )
    assert check_honest_labelling(p) == []


def test_blend_phrase_without_composition_fails():
    p = make_product(name_en="Pashmina blend stole", composition_pct="")
    assert check_honest_labelling(p) != []


def test_pashmina_without_blend_phrase_fails_even_with_composition():
    p = make_product(desc_en="Soft pashmina feel", composition_pct="70% wool, 30% pashmina")
    assert check_honest_labelling(p) != []


def test_material_field_is_also_checked():
    assert check_honest_labelling(make_product(material="pashmina")) != []


def test_honest_labelling_applies_to_drafts_too():
    assert check_honest_labelling(make_product(status="draft", name_en="Pashmina stole")) != []


def test_text_without_the_word_passes():
    assert check_honest_labelling(make_product()) == []


# ---- completeness guard -----------------------------------------------------
def test_completeness_passes_on_good_row(photos_dir):
    assert check_completeness(make_product(), photos_dir) == []


@pytest.mark.parametrize(
    "overrides",
    [
        {"photos": ""},
        {"photos": "missing-file.jpg"},
        {"name_it": ""},
        {"name_en": ""},
        {"desc_it": ""},
        {"desc_en": ""},
        {"price_eur": ""},
        {"price_eur": "0"},
        {"tier": ""},
        {"category": ""},
    ],
)
def test_completeness_fails_on_bad_live_row(photos_dir, overrides):
    v = check_completeness(make_product(**overrides), photos_dir)
    assert v and all(x.guard == "completeness" for x in v)


def test_completeness_ignores_drafts(photos_dir):
    p = make_product(status="draft", photos="", name_en="", price_eur="")
    assert check_completeness(p, photos_dir) == []


# ---- sample safety ---------------------------------------------------------
def test_sample_sku_must_stay_draft():
    assert check_sample_safety(make_product(sku="ZL-SAMPLE-009", status="draft")) == []
    assert check_sample_safety(make_product(sku="ZL-SAMPLE-009", status="live")) != []
    assert check_sample_safety(make_product(sku="ZL-SAMPLE-009", status="sold_out")) != []
    assert check_sample_safety(make_product(sku="zl-sample-9", status="live")) != []
    assert check_sample_safety(make_product(sku="ZL-REAL-001", status="live")) == []


# ---- certification reference ------------------------------------------------
def test_certified_live_product_needs_a_real_reference():
    ok = make_product(gi_certified="true", gi_cert_ref="SUPPLIED-REF")
    assert check_gi_reference(ok) == []
    assert check_gi_reference(make_product(gi_certified="true", gi_cert_ref="")) != []
    assert check_gi_reference(make_product(gi_certified="true", gi_cert_ref="[TO BE FILLED]")) != []
    assert check_gi_reference(make_product(status="draft", gi_certified="true", gi_cert_ref="")) == []
    assert check_gi_reference(make_product(gi_certified="false")) == []


# ---- lint_text (used on generated channel copy) -------------------------------
def test_lint_text_rules():
    assert lint_text("Stola in cotone", gi_certified=False, composition_pct="") == []
    assert lint_text("Stola in pashmina", gi_certified=False, composition_pct="") != []
    assert lint_text("Stola in pashmina", gi_certified=True, composition_pct="") == []
    assert lint_text("Misto pashmina", gi_certified=False, composition_pct="70% wool") == []
    assert lint_text("Misto pashmina", gi_certified=False, composition_pct="") != []
    # every line is judged on its own
    two = "Misto pashmina\n#pashmina"
    assert lint_text(two, gi_certified=False, composition_pct="70% wool") != []
    assert lint_text("#Pashmina", gi_certified=False, composition_pct="") != []


# ---- whole catalogue ---------------------------------------------------------
def test_check_catalogue_collects_all_violations(photos_dir):
    bad = [
        make_product(sku="A", price_eur="30"),
        make_product(sku="B", name_en="Pashmina stole"),
        make_product(sku="C", photos=""),
    ]
    guards = {v.guard for v in check_catalogue(bad, photos_dir)}
    assert guards == {"margin", "honest-labelling", "completeness"}


def test_check_catalogue_passes_on_good_set(photos_dir):
    assert check_catalogue([make_product(sku="A"), make_product(sku="B")], photos_dir) == []


def test_real_seed_catalogue_passes_all_guards():
    products = load_products(ROOT / "catalogue" / "products.csv")
    assert check_catalogue(products, ROOT / "catalogue" / "photos") == []
