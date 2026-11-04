"""landed_cost_eur (and internal notes) must never reach any generated file: HTML, JSON-LD, sitemap,
CSS, JS or channel text. The repo is private precisely because products.csv holds these numbers."""
import re
from pathlib import Path

import pytest

import build as build_cli
from tests.helpers import make_product
from zel.catalogue import load_products
from zel.channels import write_channels
from zel.config import load_config
from zel.site import build_site

ROOT = Path(__file__).resolve().parent.parent
TEXT_SUFFIXES = {".html", ".xml", ".txt", ".css", ".js", ".json", ".svg", ".toml"}


def text_files(folder):
    return [f for f in Path(folder).rglob("*") if f.is_file() and f.suffix in TEXT_SUFFIXES]


def cost_patterns(value: str):
    """'17.31' also matches '17,31' and '€17.31', but not '117.31' or '17.315'."""
    whole, cents = value.split(".")
    return re.compile(rf"(?<![\d.,]){whole}[.,]{cents}(?!\d)")


def assert_no_leak(folder, cost, note):
    pattern = cost_patterns(cost)
    files = text_files(folder)
    assert files, "nothing was generated"
    for f in files:
        body = f.read_text(encoding="utf-8")
        assert not pattern.search(body), f"landed cost {cost} found in {f}"
        assert "landed_cost" not in body.lower() and "landed cost" not in body.lower(), f
        assert note not in body, f"internal note found in {f}"


def test_landed_cost_and_notes_never_appear_in_the_site(tmp_path, photos_dir):
    cost, note = "17.31", "INTERNAL-SUPPLIER-NOTE-XYZ"
    prods = [
        make_product(sku="ZL-A", landed_cost_eur=cost, price_eur="69", notes=note, price_inr="6200",
                     stripe_payment_link="https://buy.stripe.com/test_x"),
        make_product(sku="ZL-B", status="sold_out", landed_cost_eur="23.47", price_eur="79", notes=note),
        make_product(sku="ZL-SAMPLE-C", status="draft", landed_cost_eur="31.19", price_eur="99", notes=note),
    ]
    cfg = load_config(tmp_path / "none.toml", base_url="https://shop.example")
    for preview in (False, True):
        out = tmp_path / f"out{preview}"
        build_site(prods, cfg, out, photos_dir, preview=preview)
        for c in (cost, "23.47", "31.19"):
            if c == "31.19" and not preview:
                continue
            assert_no_leak(out, c, note)


def test_landed_cost_and_notes_never_appear_in_channel_files(tmp_path):
    cost, note = "17.31", "INTERNAL-SUPPLIER-NOTE-XYZ"
    prods = [make_product(sku="ZL-A", landed_cost_eur=cost, price_eur="69", notes=note),
             make_product(sku="ZL-SAMPLE-D", status="draft", landed_cost_eur="31.19", price_eur="99", notes=note)]
    cfg = load_config(tmp_path / "none.toml", base_url="https://shop.example")
    write_channels(prods, cfg, tmp_path / "ch", include_draft=True)
    assert_no_leak(tmp_path / "ch", cost, note)
    assert_no_leak(tmp_path / "ch", "31.19", note)


def test_real_catalogue_never_leaks_costs_into_site_or_channels(tmp_path):
    products = load_products(ROOT / "catalogue" / "products.csv")
    site, channels = tmp_path / "preview", tmp_path / "channels"
    assert build_cli.main(["--preview", "--out", str(site), "--base-url", "https://shop.example"]) == 0
    assert build_cli.main(["--channels", "--include-draft", "--out", str(channels)]) == 0
    for p in products:
        cost = f"{p.landed_cost_eur:.2f}"
        for folder in (site, channels):
            pattern = cost_patterns(cost)
            for f in text_files(folder):
                body = f.read_text(encoding="utf-8")
                assert not pattern.search(body), f"{p.sku}: landed cost {cost} found in {f}"
                assert "landed" not in body.lower(), f
                assert p.notes not in body, f


def test_leak_detector_fires_on_a_leaking_file_and_ignores_lookalikes(tmp_path):
    """Negative control: a detector that never fires proves nothing."""
    (tmp_path / "a.html").write_text("<p>cost \u20ac17,31</p>", encoding="utf-8")
    with pytest.raises(AssertionError, match="landed cost 17.31"):
        assert_no_leak(tmp_path, "17.31", "NOTE")
    (tmp_path / "a.html").write_text("<p>price 117.31 and 17.315</p>", encoding="utf-8")
    assert_no_leak(tmp_path, "17.31", "NOTE")
    (tmp_path / "a.html").write_text('{"landed_cost_eur": 5}', encoding="utf-8")
    with pytest.raises(AssertionError):
        assert_no_leak(tmp_path, "99.99", "NOTE")
    (tmp_path / "a.html").write_text("<p>INTERNAL-SUPPLIER-NOTE-XYZ</p>", encoding="utf-8")
    with pytest.raises(AssertionError, match="internal note"):
        assert_no_leak(tmp_path, "99.99", "INTERNAL-SUPPLIER-NOTE-XYZ")
