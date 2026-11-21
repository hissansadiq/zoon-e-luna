"""Phase 0 correctness fixes from docs/code-audit.md (items 1, 2, 3, 6, 7, 8).

Every rule has a test that fails on bad input and a negative control that passes on good input.
"""
import csv
from pathlib import Path

import pytest
from PIL import Image

import build as build_cli
from tests.helpers import good_row, make_product
from zel.catalogue import COLUMNS, CatalogueError, load_products
from zel.guards import check_catalogue, check_honest_labelling
from zel.images import OFFWHITE, process_photo


def write_csv(path, rows, encoding="utf-8"):
    with open(path, "w", newline="", encoding=encoding) as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    return path


def run_check(tmp_path, rows, photos_dir, encoding="utf-8"):
    cfg = tmp_path / "site.toml"
    cfg.write_text("", encoding="utf-8")
    catalogue = write_csv(tmp_path / "products.csv", rows, encoding)
    return build_cli.main(["--catalogue", str(catalogue), "--photos", str(photos_dir), "--config", str(cfg), "--check"])


def guards_hit(products, photos_dir):
    return [v for v in check_catalogue(products, photos_dir)]


# ---- 1. honest labelling reads composition_pct ------------------------------------------------
@pytest.mark.parametrize("comp", ["100% pashmina", "100 % Pashmina", "Pashmina 100%", "pashmina al 100%"])
def test_uncertified_composition_saying_100_percent_pashmina_fails(comp):
    v = check_honest_labelling(make_product(composition_pct=comp))
    assert len(v) == 1 and "composition_pct" in v[0].message and repr(comp) in v[0].message


def test_100_percent_pashmina_fails_even_with_a_blend_phrase_in_the_name():
    p = make_product(name_en="Pashmina blend stole", composition_pct="100% pashmina")
    assert any("composition_pct" in v.message for v in check_honest_labelling(p))


def test_composition_mentioning_pashmina_needs_a_blend_phrase_somewhere():
    p = make_product(composition_pct="70% wool, 30% pashmina")
    assert [v.guard for v in check_honest_labelling(p)] == ["honest-labelling"]


def test_composition_rule_applies_to_drafts_too():
    assert check_honest_labelling(make_product(status="draft", composition_pct="100% pashmina"))


@pytest.mark.parametrize("field,text", [
    ("name_en", "Pashmina blend stole"),
    ("name_it", "Stola in misto pashmina"),
    ("desc_it", "Stola in misto pashmina e lana."),
    ("material", "pashmina blend with wool"),
])
def test_negative_control_blend_composition_passes_with_a_blend_phrase(field, text):
    assert check_honest_labelling(make_product(composition_pct="70% wool, 30% pashmina", **{field: text})) == []


def test_negative_control_certified_100_percent_pashmina_passes():
    p = make_product(composition_pct="100% pashmina", gi_certified="true", gi_cert_ref="GI-REAL-1")
    assert check_honest_labelling(p) == []


def test_negative_control_composition_without_pashmina_passes():
    assert check_honest_labelling(make_product(composition_pct="100% wool")) == []


def test_check_fails_with_a_clear_message_on_uncertified_100_percent_pashmina(tmp_path, photos_dir, capsys):
    code = run_check(tmp_path, [good_row(composition_pct="100% pashmina")], photos_dir)
    err = capsys.readouterr().err
    assert code != 0
    assert "BUILD FAILED" in err and "composition_pct" in err and "'100% pashmina'" in err


def test_negative_control_check_passes_on_a_good_row(tmp_path, photos_dir, capsys):
    assert run_check(tmp_path, [good_row()], photos_dir) == 0


# ---- 2. SKUs that differ only in capitals ------------------------------------------------------
def test_skus_differing_only_in_case_are_duplicates(tmp_path):
    f = write_csv(tmp_path / "p.csv", [good_row(sku="ZL-007"), good_row(sku="zl-007")])
    with pytest.raises(CatalogueError, match="duplicate") as exc:
        load_products(f)
    assert "line 3" in str(exc.value) and "line 2" in str(exc.value)


def test_negative_control_distinct_skus_load(tmp_path):
    f = write_csv(tmp_path / "p.csv", [good_row(sku="ZL-007"), good_row(sku="ZL-008")])
    assert [p.sku for p in load_products(f)] == ["ZL-007", "ZL-008"]


# ---- 3. Stripe link must be a full https address ------------------------------------------------
@pytest.mark.parametrize("status", ["live", "sold_out"])
@pytest.mark.parametrize("link", ["buy.stripe.com/test_abc", "http://buy.stripe.com/test_abc", "www.stripe.com/x"])
def test_published_stripe_link_without_https_fails(photos_dir, status, link):
    v = guards_hit([make_product(status=status, stripe_payment_link=link)], photos_dir)
    assert [x.guard for x in v] == ["stripe-link"] and link in v[0].message


@pytest.mark.parametrize("link", ["", "https://buy.stripe.com/test_abc", "HTTPS://buy.stripe.com/test_abc"])
def test_negative_control_empty_or_https_stripe_link_passes(photos_dir, link):
    assert guards_hit([make_product(stripe_payment_link=link)], photos_dir) == []


def test_stripe_link_is_not_checked_on_drafts(photos_dir):
    assert guards_hit([make_product(status="draft", stripe_payment_link="buy.stripe.com/x")], photos_dir) == []


def test_check_fails_on_a_stripe_link_without_https(tmp_path, photos_dir, capsys):
    assert run_check(tmp_path, [good_row(stripe_payment_link="buy.stripe.com/x")], photos_dir) != 0
    assert "stripe-link" in capsys.readouterr().err


# ---- 7. photo format: HEIC and unreadable files -------------------------------------------------
HEIC_BYTES = b"\x00\x00\x00\x18ftypheic\x00\x00\x00\x00mif1heic" + b"\x00" * 64


@pytest.mark.parametrize("status", ["live", "draft"])
def test_heic_photo_fails_on_every_row_with_the_iphone_tip(photos_dir, status):
    (photos_dir / "IMG_0001.HEIC").write_bytes(HEIC_BYTES)
    v = guards_hit([make_product(status=status, photos="IMG_0001.HEIC")], photos_dir)
    fmt = [x for x in v if x.guard == "photo-format"]
    assert len(fmt) == 1 and "Most Compatible" in fmt[0].message


def test_heic_renamed_to_jpg_fails(photos_dir):
    (photos_dir / "renamed.jpg").write_bytes(HEIC_BYTES)
    v = guards_hit([make_product(photos="renamed.jpg")], photos_dir)
    assert [x.guard for x in v] == ["photo-format"] and "renamed.jpg" in v[0].message


def test_negative_control_jpg_png_webp_in_any_case_pass(photos_dir):
    Image.new("RGB", (900, 900), (30, 40, 90)).save(photos_dir / "a.PNG")
    Image.new("RGB", (900, 900), (30, 40, 90)).save(photos_dir / "b.webp")
    Image.new("RGB", (900, 900), (30, 40, 90)).save(photos_dir / "c.JPEG")
    p = make_product(photos="test-1.jpg;a.PNG;b.webp;c.JPEG")
    assert guards_hit([p], photos_dir) == []


def test_missing_photo_stays_a_completeness_problem_only(photos_dir):
    v = guards_hit([make_product(photos="nope.jpg")], photos_dir)
    assert [x.guard for x in v] == ["completeness"]


# ---- 8. CSV saved by Excel in Windows-1252 ------------------------------------------------------
def test_cp1252_csv_raises_catalogue_error_saying_csv_utf8(tmp_path):
    f = write_csv(tmp_path / "p.csv", [good_row(desc_it="Stola morbida, è leggera.")], encoding="cp1252")
    with pytest.raises(CatalogueError, match="CSV UTF-8"):
        load_products(f)


def test_cp1252_csv_gives_build_failed_not_a_traceback(tmp_path, photos_dir, capsys):
    code = run_check(tmp_path, [good_row(desc_it="Stola morbida, è leggera.")], photos_dir, encoding="cp1252")
    assert code == 2 and "BUILD FAILED" in capsys.readouterr().err


def test_negative_control_utf8_csv_with_accents_loads(tmp_path):
    f = write_csv(tmp_path / "p.csv", [good_row(desc_it="Stola morbida, è leggera.")])
    assert load_products(f)[0].desc_it == "Stola morbida, è leggera."


# ---- 6. transparent PNG goes on the paper colour, not black ------------------------------------
def corner(out_dir, stem):
    with Image.open(out_dir / f"{stem}-400.webp") as im:
        return im.convert("RGB").getpixel((3, 3))


def close_to(px, colour, tol=8):
    return all(abs(a - b) <= tol for a, b in zip(px, colour))


def test_rgba_png_transparent_corner_becomes_offwhite(tmp_path):
    im = Image.new("RGBA", (1200, 1500), (30, 40, 90, 255))
    im.paste((0, 0, 0, 0), (0, 0, 240, 240))
    im.save(tmp_path / "cut.png")
    process_photo(tmp_path / "cut.png", tmp_path / "out", "cut")
    assert close_to(corner(tmp_path / "out", "cut"), OFFWHITE)


def test_palette_png_transparent_corner_becomes_offwhite(tmp_path):
    im = Image.new("P", (1200, 1500), 1)
    im.putpalette([0, 0, 0, 30, 40, 90])
    im.paste(0, (0, 0, 240, 240))
    im.save(tmp_path / "pal.png", transparency=0)
    process_photo(tmp_path / "pal.png", tmp_path / "out", "pal")
    assert close_to(corner(tmp_path / "out", "pal"), OFFWHITE)


def test_negative_control_opaque_dark_photo_stays_dark(tmp_path):
    Image.new("RGB", (1200, 1500), (30, 40, 90)).save(tmp_path / "dark.jpg", quality=90)
    process_photo(tmp_path / "dark.jpg", tmp_path / "out", "dark")
    assert close_to(corner(tmp_path / "out", "dark"), (30, 40, 90))
