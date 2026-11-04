import re
from pathlib import Path

import pytest

import build as build_cli
from tests.helpers import make_product
from zel.catalogue import load_products
from zel.channels import (
    ETSY_TAG_LEN,
    ETSY_TAGS_MAX,
    ETSY_TITLE_MAX,
    FILES,
    ChannelError,
    estimate_seconds,
    etsy_listing,
    render_channels,
    video_script,
    write_channels,
)
from zel.config import load_config
from zel.guards import lint_text

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def cfg(tmp_path):
    f = tmp_path / "site.toml"
    f.write_text('[terms]\n"wool" = "lana"\n"fine wool" = "lana fine"\n"pashmina blend with wool" = "misto pashmina e lana"\n', encoding="utf-8")
    return load_config(f, base_url="https://shop.example")


@pytest.fixture
def cfg_etsy(tmp_path):
    """Etsy output is OFF by default; this config switches the disabled generator back on."""
    f = tmp_path / "site_etsy.toml"
    f.write_text('[channels]\netsy = true\n[terms]\n"wool" = "lana"\n"fine wool" = "lana fine"\n"pashmina blend with wool" = "misto pashmina e lana"\n', encoding="utf-8")
    return load_config(f, base_url="https://shop.example")


def variants():
    return {
        "plain": make_product(sku="ZL-P", technique="plain", name_en="Wool muffler", name_it="Muffler in lana",
                              category="muffler", tier="entry", price_eur="29", landed_cost_eur="11"),
        "sozni": make_product(sku="ZL-S", technique="sozni", name_en="Fine wool stole with sozni embroidery",
                              name_it="Stola in lana fine con ricamo sozni"),
        "blend": make_product(sku="ZL-B", technique="aari", material="pashmina blend with wool",
                              composition_pct="70% wool, 30% pashmina",
                              name_en="Aari stole in pashmina blend", name_it="Stola aari in misto pashmina",
                              desc_en="Aari embroidery on a pashmina blend with wool.", desc_it="Ricamo aari su misto pashmina e lana."),
        "certified": make_product(sku="ZL-C", tier="halo", technique="sozni", material="pashmina",
                                  composition_pct="100% pashmina", gi_certified="true", gi_cert_ref="SUPPLIED-REF-9",
                                  name_en="Pashmina stole", name_it="Stola in pashmina",
                                  desc_en="A GI-certified pashmina stole.", desc_it="Stola in pashmina certificata GI.",
                                  price_eur="189", landed_cost_eur="75"),
        "object": make_product(sku="ZL-O", category="papier-mache", technique="papier-mache", material="papier-mache",
                               composition_pct="", name_en="Painted box", name_it="Scatola dipinta",
                               dimensions_cm="10x10x6", weight_g="120"),
    }


ALL = pytest.mark.parametrize("key", list(variants()))


# ---- file set ----------------------------------------------------------------------
@ALL
def test_all_seven_files_are_produced_and_none_is_for_etsy(cfg, key):
    out = render_channels(variants()[key], cfg)
    assert set(out) == set(FILES) == {
        "vinted.txt", "subito.txt", "instagram_it.txt", "instagram_en.txt",
        "video_script_it.txt", "video_script_en.txt", "whatsapp_status.txt",
    }
    assert all(text.strip() for text in out.values())


@ALL
def test_the_disabled_etsy_generator_still_works_behind_its_flag(cfg_etsy, key):
    p = variants()[key]
    out = render_channels(p, cfg_etsy)
    assert set(out) == set(FILES) | {"etsy.txt"}
    assert lint_text(out["etsy.txt"], p.gi_certified, p.composition_pct) == []


# ---- honest labelling on every generated word -----------------------------------------
@ALL
def test_every_generated_text_passes_the_honest_labelling_lint(cfg, key):
    p = variants()[key]
    for name, text in render_channels(p, cfg).items():
        assert lint_text(text, p.gi_certified, p.composition_pct) == [], (name, text)


@pytest.mark.parametrize("key", ["plain", "sozni", "blend", "object"])
def test_no_pashmina_hashtag_unless_certified(cfg, key):
    out = render_channels(variants()[key], cfg)
    for name in ("instagram_it.txt", "instagram_en.txt", "whatsapp_status.txt"):
        tags = " ".join(re.findall(r"#\w+", out[name])).lower()
        assert "pashmina" not in tags, (key, name)
    assert not [t for t in etsy_listing(variants()[key], cfg).tags if "pashmina" in t and t != "pashmina blend"]


def test_certified_product_may_use_pashmina_tags_and_shows_reference(cfg_etsy):
    p = variants()["certified"]
    listing = etsy_listing(p, cfg_etsy)
    assert any("pashmina" in t for t in listing.tags)
    assert "SUPPLIED-REF-9" in render_channels(p, cfg_etsy)["etsy.txt"]
    assert "#pashmina" in render_channels(p, cfg_etsy)["instagram_en.txt"].lower()


def test_placeholder_certificate_reference_is_never_printed(cfg_etsy):
    p = make_product(gi_certified="true", gi_cert_ref="[TO BE FILLED]", name_en="Pashmina stole", name_it="Stola pashmina")
    assert "TO BE FILLED" not in render_channels(p, cfg_etsy)["etsy.txt"]


def test_generator_refuses_text_that_breaks_the_rule(cfg):
    bad = make_product(desc_en="Soft pashmina feel", desc_it="Morbida come la pashmina")
    with pytest.raises(ChannelError, match="honest"):
        render_channels(bad, cfg)


# ---- Etsy limits -----------------------------------------------------------------------
def test_etsy_limits_constants():
    assert (ETSY_TITLE_MAX, ETSY_TAGS_MAX, ETSY_TAG_LEN) == (140, 13, 20)


@ALL
def test_etsy_title_and_tags_respect_limits(cfg, key):
    e = etsy_listing(variants()[key], cfg)
    assert 0 < len(e.title) <= ETSY_TITLE_MAX
    assert 0 < len(e.tags) <= ETSY_TAGS_MAX
    assert all(0 < len(t) <= ETSY_TAG_LEN for t in e.tags), e.tags
    assert len({t.lower() for t in e.tags}) == len(e.tags)
    assert all(re.fullmatch(r"[a-z0-9][a-z0-9 '\-]*", t) for t in e.tags), e.tags


def test_etsy_title_is_cut_at_a_word_boundary_when_too_long(cfg):
    long_name = "Extraordinarily detailed hand finished wool stole " * 6
    e = etsy_listing(make_product(name_en=long_name.strip()), cfg)
    assert len(e.title) <= 140 and not e.title.endswith(" ")
    assert e.title.split()[-1] in long_name.split()


def test_etsy_file_layout(cfg_etsy):
    text = render_channels(variants()["sozni"], cfg_etsy)["etsy.txt"]
    assert text.index("TITLE") < text.index("TAGS") < text.index("DESCRIPTION")
    assert "max 140" in text and "max 13" in text and "20 characters" in text


# ---- Vinted / Subito / WhatsApp / Instagram --------------------------------------------
@ALL
def test_vinted_and_subito_are_short_italian(cfg, key):
    p = variants()[key]
    out = render_channels(p, cfg)
    for name in ("vinted.txt", "subito.txt"):
        text = out[name]
        assert len(text) <= 700, (name, len(text))
        assert p.name_it in text and "€" in text and p.sku in text
        assert "Napoli" in text
        title = text.split("\n")[1]
        assert 0 < len(title) <= 50


@ALL
def test_instagram_captions_and_hashtags(cfg, key):
    p = variants()[key]
    out = render_channels(p, cfg)
    for name, product_name in (("instagram_it.txt", p.name_it), ("instagram_en.txt", p.name_en)):
        text = out[name]
        assert product_name in text and p.sku in text
        tags = re.findall(r"#\w+", text)
        assert 8 <= len(tags) <= 30 and len(set(t.lower() for t in tags)) == len(tags)
        assert "#zoonEluna" in tags


def test_handmade_claim_only_for_craft_techniques(cfg):
    plain = render_channels(variants()["plain"], cfg)
    assert "#handmade" not in plain["instagram_en.txt"].lower() and "#fattoamano" not in plain["instagram_it.txt"].lower()
    sozni = render_channels(variants()["sozni"], cfg)
    assert "#fattoamano" in sozni["instagram_it.txt"].lower()


def test_whatsapp_status_is_short_with_name_price_code(cfg):
    p = variants()["sozni"]
    text = render_channels(p, cfg)["whatsapp_status.txt"]
    assert len(text) <= 450 and p.name_it in text and "€55" in text and p.sku in text


# ---- video scripts -----------------------------------------------------------------------
@ALL
@pytest.mark.parametrize("lang", ["it", "en"])
def test_voiceover_is_20_to_30_seconds(cfg, key, lang):
    s = video_script(variants()[key], lang, cfg)
    assert 20 <= s.seconds <= 30, (key, lang, s.seconds, s.voiceover)
    assert 20 <= estimate_seconds(s.voiceover) <= 30
    assert sum(d for d, _ in s.shots) == 25
    assert len(s.shots) >= 4


def test_voiceover_for_a_bare_minimum_product_is_padded_into_range(cfg):
    bare = make_product(material="", composition_pct="", technique="", dimensions_cm="", weight_g="",
                        origin_region="", care_it="", care_en="")
    for lang in ("it", "en"):
        assert 20 <= video_script(bare, lang, cfg).seconds <= 30


def test_voiceover_with_very_long_fields_is_trimmed_below_30_seconds(cfg):
    long_care = ("Wash very gently by hand in cold water with a mild detergent and never wring the fabric. " * 3).strip()
    p = make_product(care_en=long_care, care_it=long_care)
    assert video_script(p, "en", cfg).seconds <= 30


def test_voiceover_is_plain_text_for_text_to_speech(cfg):
    for key in variants():
        for lang in ("it", "en"):
            vo = video_script(variants()[key], lang, cfg).voiceover
            assert "SAMPLE" not in vo and not re.search(r"[#*_<>\[\]()]", vo), vo


def test_video_file_has_shot_list_and_voiceover_sections(cfg):
    text = render_channels(variants()["sozni"], cfg)["video_script_en.txt"]
    assert "SHOT LIST" in text and "VOICEOVER" in text and "ElevenLabs" in text
    it = render_channels(variants()["sozni"], cfg)["video_script_it.txt"]
    assert "ELENCO INQUADRATURE" in it and "VOCE FUORI CAMPO" in it


# ---- writing files --------------------------------------------------------------------------
def test_write_channels_live_only_by_default(cfg, tmp_path):
    prods = [make_product(sku="ZL-LIVE"), make_product(sku="ZL-SAMPLE-1", status="draft"),
             make_product(sku="ZL-GONE", status="sold_out")]
    written = write_channels(prods, cfg, tmp_path / "ch")
    assert {p.parent.name for p in written} == {"ZL-LIVE"}
    assert sorted(p.name for p in written) == sorted(FILES)
    drafts = write_channels(prods, cfg, tmp_path / "ch2", include_draft=True)
    assert {p.parent.name for p in drafts} == {"ZL-LIVE", "ZL-SAMPLE-1"}


def test_write_channels_writes_nothing_if_any_product_fails(cfg, tmp_path):
    prods = [make_product(sku="ZL-OK"), make_product(sku="ZL-BAD", desc_en="Pashmina feel")]
    with pytest.raises(ChannelError):
        write_channels(prods, cfg, tmp_path / "ch")
    assert not (tmp_path / "ch").exists()


def test_cli_channels_for_the_real_sample_catalogue(tmp_path):
    out = tmp_path / "channels"
    assert build_cli.main(["--channels", "--include-draft", "--out", str(out)]) == 0
    skus = sorted(p.name for p in out.iterdir() if p.is_dir())
    assert skus == [p.sku for p in load_products(ROOT / "catalogue" / "products.csv")]
    for sku in skus:
        assert sorted(f.name for f in (out / sku).iterdir()) == sorted(FILES)


def test_cli_channels_without_live_products_writes_nothing(tmp_path, capsys):
    out = tmp_path / "channels"
    assert build_cli.main(["--channels", "--out", str(out)]) == 0
    assert not out.exists() or not list(out.iterdir())
    assert "No live products" in capsys.readouterr().out
