"""Corrections after the Italian review: wording, GI explanation, no early 'direct' claims, Etsy off,
voiceover rules, photo size cap and the exact Cloudflare build command."""
import re
from pathlib import Path

import pytest
from PIL import Image

import build as build_cli
from tests.helpers import make_product
from tests.htmlutil import Page
from zel.channels import FILES, render_channels, video_script, write_channels
from zel.config import load_config
from zel.images import MAX_BYTES, process_photo
from zel.pronunciation import load_pronunciation
from zel.site import build_site

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://shop.example"
RESPELLINGS = load_pronunciation(ROOT / "catalogue" / "pronunciation.csv")


def config(tmp_path, extra=""):
    f = tmp_path / "site.toml"
    f.write_text('[terms]\n"wool" = "lana"\n"fine wool" = "lana fine"\n' + extra, encoding="utf-8")
    return load_config(f, base_url=BASE)


def build(tmp_path, products, photos_dir, preview=False):
    out = tmp_path / "out"
    build_site(products, config(tmp_path), out, photos_dir, preview=preview)
    return out


def gi_product(**kw):
    base = dict(sku="ZL-GI", tier="halo", price_eur="189", landed_cost_eur="75", gi_certified="true", gi_cert_ref="REF-1",
                material="pashmina", composition_pct="100% pashmina", name_it="Stola in pashmina", name_en="Pashmina stole",
                desc_it="Stola in pashmina certificata GI.", desc_en="A GI-certified pashmina stole.")
    base.update(kw)
    return make_product(**base)


def all_text(folder, suffixes=(".html", ".txt", ".xml", ".css", ".js")):
    return {f: f.read_text(encoding="utf-8") for f in Path(folder).rglob("*") if f.is_file() and f.suffix in suffixes}


# ---- A1: care label is "Cura e lavaggio", never "Manutenzione" ----------------------------------------
def test_care_label_is_cura_e_lavaggio_everywhere_in_italian(tmp_path, photos_dir):
    prods = [make_product(sku="ZL-1"), gi_product()]
    out = build(tmp_path, prods, photos_dir)
    for f, body in all_text(out).items():
        assert "anutenzione" not in body, f
    html = (out / "prodotto" / "zl-1" / "index.html").read_text(encoding="utf-8")
    assert "<dt>Cura e lavaggio</dt>" in html
    ch = tmp_path / "ch"
    write_channels(prods, config(tmp_path), ch, include_draft=True, respellings=RESPELLINGS)
    for f, body in all_text(ch).items():
        assert "anutenzione" not in body, f
    assert "Cura e lavaggio:" in (ch / "ZL-1" / "vinted.txt").read_text(encoding="utf-8")


def test_the_word_manutenzione_is_not_in_any_source_file():
    for folder in ("zel", "catalogue"):
        for f in (ROOT / folder).rglob("*"):
            if f.is_file() and f.suffix in (".py", ".html", ".csv", ".toml"):
                assert "anutenzione" not in f.read_text(encoding="utf-8"), f


# ---- A2: GI explained once, never IG or IGP -----------------------------------------------------------------
GI_NOTE_IT = "GI: Indicazione Geografica rilasciata in India"


def test_gi_is_explained_on_gi_product_pages_and_in_the_guide(tmp_path, photos_dir):
    out = build(tmp_path, [gi_product(), make_product(sku="ZL-W")], photos_dir)
    assert GI_NOTE_IT in Page((out / "prodotto" / "zl-gi" / "index.html").read_text(encoding="utf-8")).main_text
    assert "GI: Geographical Indication issued in India" in Page(
        (out / "en" / "product" / "zl-gi" / "index.html").read_text(encoding="utf-8")).main_text
    guide = Page((out / "come-riconoscere-la-vera-pashmina" / "index.html").read_text(encoding="utf-8")).main_text
    assert GI_NOTE_IT in guide and guide.count(GI_NOTE_IT) == 1
    assert GI_NOTE_IT not in (out / "prodotto" / "zl-w" / "index.html").read_text(encoding="utf-8")


def test_gi_is_never_written_as_ig_or_igp(tmp_path, photos_dir):
    out = build(tmp_path, [gi_product(), make_product(sku="ZL-W")], photos_dir)
    pattern = re.compile(r"\bIGP?\b")
    for f, body in all_text(out).items():
        assert not pattern.search(re.sub(r"<[^>]+>", " ", body) if f.suffix == ".html" else body), f
    for folder in ("zel", "catalogue"):
        for f in (ROOT / folder).rglob("*"):
            if f.is_file() and f.suffix in (".py", ".html", ".csv", ".toml"):
                assert not pattern.search(f.read_text(encoding="utf-8")), f


# ---- A3 and A4: hero allowed, no other "direct" or "at the source" claim ------------------------------------
SUPPLY_CLAIM = re.compile(
    r"(direct(ly)?\s+from|buy\s+directly|diretta?mente\s+(da|dagli|dai|dalle)|alla\s+fonte|at\s+(the\s+)?source|sourced)", re.I)


def test_hero_says_it_and_nothing_else_does(tmp_path, photos_dir):
    out = build(tmp_path, [make_product(sku="ZL-1")], photos_dir, preview=True)
    it = Page((out / "index.html").read_text(encoding="utf-8")).html
    assert "Artigianato kashmiri, etichette oneste, direttamente dagli artigiani." in it
    en = Page((out / "en" / "index.html").read_text(encoding="utf-8")).html
    assert "Kashmiri craft, honestly labelled, direct from the artisans." in en
    for f in out.rglob("*.html"):
        body = f.read_text(encoding="utf-8")
        body = re.sub(r'<p class="lead">.*?</p>', "", body, flags=re.S)   # the hero is the one allowed place
        assert not SUPPLY_CLAIM.search(body), (f, SUPPLY_CLAIM.search(body).group(0))
    assert "scelto alla fonte" not in " ".join(all_text(out).values())


def test_no_supply_claim_in_channel_text(tmp_path):
    ch = tmp_path / "ch"
    write_channels([make_product(sku="ZL-1")], config(tmp_path), ch, respellings=RESPELLINGS)
    for f, body in all_text(ch).items():
        assert not SUPPLY_CLAIM.search(body), f


def test_supply_claim_detector_fires_on_bad_input():
    for bad in ("Direct from artisans", "We buy directly from suppliers", "Acquistiamo direttamente dagli artigiani",
                "scelto alla fonte", "sourced at origin"):
        assert SUPPLY_CLAIM.search(bad), bad
    assert not SUPPLY_CLAIM.search("Kashmiri craft, honestly labelled.")


# ---- A5: voiceover does not repeat a technique the product name already says ----------------------------------
@pytest.mark.parametrize("technique,name_it,name_en,said", [
    ("sozni", "Stola con ricamo sozni", "Sozni stole", "sòsni"),
    ("aari", "Stola con ricamo aari", "Aari stole", "àari"),
    ("kani", "Stola kani", "Kani stole", "kàni"),
])
def test_technique_sentence_is_skipped_when_the_name_has_the_technique(tmp_path, technique, name_it, name_en, said):
    cfg = config(tmp_path)
    named = make_product(technique=technique, name_it=name_it, name_en=name_en)
    other = make_product(technique=technique, name_it="Stola in lana fine", name_en="Fine wool stole")
    vo_named = video_script(named, "it", cfg, RESPELLINGS).voiceover
    vo_other = video_script(other, "it", cfg, RESPELLINGS).voiceover
    assert vo_named.count(said) == 1          # only in the name
    assert vo_other.count(said) == 1          # only in the technique sentence
    assert len(vo_named.split()) >= 20 / 0.4  # still padded into the 20 to 30 second range
    assert 20 <= video_script(named, "it", cfg, RESPELLINGS).seconds <= 30
    assert 20 <= video_script(named, "en", cfg, RESPELLINGS).seconds <= 30
    en_named = video_script(named, "en", cfg, RESPELLINGS).voiceover.lower()
    assert en_named.count(technique) == 1


def test_papier_mache_sentence_is_skipped_when_the_name_says_it(tmp_path):
    cfg = config(tmp_path)
    named = make_product(category="papier-mache", technique="papier-mache", material="papier-mache",
                         name_it="Scatola in papier-mâché dipinta", name_en="Painted papier-mache box")
    vo = video_script(named, "it", cfg, RESPELLINGS).voiceover
    assert vo.count("papier-mâché") == 1 and "Un pezzo in papier-mâché" not in vo


# ---- A6: respellings only inside the voiceover text --------------------------------------------------------------
def test_respellings_appear_only_inside_the_italian_voiceover(tmp_path, photos_dir):
    prods = [make_product(sku="ZL-SAMPLE-1", status="draft", technique="aari", name_it="Stola con ricamo aari"),
             gi_product(sku="ZL-SAMPLE-2", status="draft", technique="sozni"),
             make_product(sku="ZL-SAMPLE-3", status="draft", technique="kani", name_it="Stola kani")]
    out = build(tmp_path, prods, photos_dir, preview=True)
    ch = tmp_path / "ch"
    write_channels(prods, config(tmp_path), ch, include_draft=True, respellings=RESPELLINGS)
    respelled = [r.respelling for r in RESPELLINGS]
    assert "àari" in respelled and "sòsni" in respelled
    for f, body in all_text(out).items():
        for r in respelled:
            assert r.lower() not in body.lower(), (f, r)
    for f, body in all_text(ch).items():
        if f.name == "video_script_it.txt":
            before_voiceover = body.split("VOCE FUORI CAMPO (")[0]
            assert all(r.lower() not in before_voiceover.lower() for r in respelled), f
        else:
            assert all(r.lower() not in body.lower() for r in respelled), f
    spoken = (ch / "ZL-SAMPLE-1" / "video_script_it.txt").read_text(encoding="utf-8").split("VOCE FUORI CAMPO (")[1]
    assert "àari" in spoken


# ---- B7: Etsy is out of the output ------------------------------------------------------------------------------------
def test_etsy_is_switched_off_by_default_and_not_written(tmp_path):
    assert config(tmp_path)["channels"]["etsy"] is False
    ch = tmp_path / "ch"
    written = write_channels([make_product(sku="ZL-1")], config(tmp_path), ch, respellings=RESPELLINGS)
    assert "etsy.txt" not in {p.name for p in written} and not list(ch.rglob("etsy*"))
    assert sorted(p.name for p in written if p.suffix == ".txt") == sorted(FILES)
    assert "etsy" not in " ".join(render_channels(make_product(), config(tmp_path))).lower()


def test_etsy_can_be_switched_back_on(tmp_path):
    cfg = config(tmp_path, "[channels]\netsy = true\n")
    assert "etsy.txt" in render_channels(make_product(), cfg)


def test_the_real_site_toml_keeps_etsy_off_and_the_cli_writes_no_etsy_file(tmp_path):
    assert load_config(ROOT / "site.toml")["channels"]["etsy"] is False
    out = tmp_path / "ch"
    assert build_cli.main(["--channels", "--include-draft", "--out", str(out)]) == 0
    assert not list(out.rglob("etsy*"))


def test_readme_does_not_mention_etsy():
    assert "etsy" not in (ROOT / "README.md").read_text(encoding="utf-8").lower()


# ---- B8: the Cloudflare build command is exactly this ------------------------------------------------------------------
BUILD_COMMAND = 'pip install -r requirements.txt "pytest>=8" && python -m pytest -q && python build.py'


def test_readme_quotes_the_exact_cloudflare_build_command():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert f"`{BUILD_COMMAND}`" in readme
    assert "pip install -r requirements.txt && python" not in readme   # the old commands are gone


def test_the_build_command_can_run_on_a_clean_cloudflare_image():
    """Cloudflare installs requirements.txt plus the explicit pytest, and never requirements-dev.txt."""
    reqs = (ROOT / "requirements.txt").read_text(encoding="utf-8").lower()
    assert "jinja2" in reqs and "pillow" in reqs and "pytest" not in reqs and "playwright" not in reqs
    dev = (ROOT / "requirements-dev.txt").read_text(encoding="utf-8").lower()
    assert "playwright" in dev and "pytest" in dev and "-r requirements.txt" in dev
    assert "requirements-dev" not in BUILD_COMMAND and "playwright" not in BUILD_COMMAND
    ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert BUILD_COMMAND in ci
    assert "addopts" not in (ROOT / "pyproject.toml").read_text(encoding="utf-8")   # a second -q would hide the summary


# ---- B9: photos are resized, compressed, responsive and lazy -------------------------------------------------------------
def noisy_photo(path, size=(1300, 1625)):
    """Worst case for a compressor: random noise."""
    import os
    Image.frombytes("RGB", size, os.urandom(size[0] * size[1] * 3)).save(path, quality=95)


def test_no_image_in_the_built_site_exceeds_300_kb_even_for_noisy_photos(tmp_path):
    photos = tmp_path / "photos"
    photos.mkdir()
    noisy_photo(photos / "test-1.jpg")
    noisy_photo(photos / "test-2.jpg", (1500, 1875))
    out = tmp_path / "site"
    prods = [make_product(sku="ZL-1", photos="test-1.jpg;test-2.jpg")]
    build_site(prods, config(tmp_path), out, photos)
    images = [f for f in out.rglob("*") if f.suffix in (".webp", ".jpg", ".jpeg", ".png", ".avif")]
    assert len(images) >= 8
    assert max(f.stat().st_size for f in images) <= MAX_BYTES == 300 * 1024, sorted((f.stat().st_size, f.name) for f in images)[-3:]
    assert not [f for f in out.rglob("*") if f.suffix in (".jpg", ".jpeg", ".png") and "-og" not in f.name and f.name != "og-default.jpg"]


def test_size_cap_actually_has_to_work_for_noise(tmp_path):
    """Negative control: the same noise, saved the plain way, is far above the cap."""
    import io
    im = Image.frombytes("RGB", (1200, 1500), __import__("os").urandom(1200 * 1500 * 3))
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=78)
    assert buf.tell() > MAX_BYTES
    src = tmp_path / "n.jpg"
    im.save(src, quality=95)
    result = process_photo(src, tmp_path / "o", "n")
    assert all((tmp_path / "o" / f"n-{w}.webp").stat().st_size <= MAX_BYTES for w in result.widths)
    assert (tmp_path / "o" / result.og_name).stat().st_size <= MAX_BYTES


def test_real_catalogue_build_has_no_image_over_300_kb(tmp_path):
    out = tmp_path / "preview"
    assert build_cli.main(["--preview", "--out", str(out), "--base-url", BASE]) == 0
    images = [f for f in out.rglob("*") if f.suffix in (".webp", ".jpg", ".png")]
    assert images and max(f.stat().st_size for f in images) <= MAX_BYTES


def test_photos_are_responsive_webp_and_lazy_below_the_fold(tmp_path, photos_dir):
    prods = [make_product(sku=f"ZL-{i}", price_eur="55") for i in range(1, 7)]
    out = build(tmp_path, prods, photos_dir)
    shop = (out / "negozio" / "index.html").read_text(encoding="utf-8")
    imgs = re.findall(r"<img [^>]*>", shop)
    cards = [i for i in imgs if "/img/" in i]
    assert len(cards) == 6
    assert "fetchpriority=\"high\"" in cards[0] and "loading=\"lazy\"" not in cards[0]     # the first screen loads at once
    assert all('loading="lazy"' in i and 'decoding="async"' in i for i in cards[2:])       # everything below the fold is lazy
    for tag in cards:
        assert re.search(r'srcset="[^"]*400w[^"]*800w[^"]*1200w"', tag) and ".webp" in tag
        assert 'width="' in tag and 'height="' in tag and 'sizes="' in tag
    product = (out / "prodotto" / "zl-1" / "index.html").read_text(encoding="utf-8")
    gallery = [i for i in re.findall(r"<img [^>]*>", product) if "/img/" in i]
    assert "fetchpriority=\"high\"" in gallery[0]


# ---- product images come only from catalogue/photos, never from stock or a library --------------------------------------
def test_product_images_only_come_from_catalogue_photos(tmp_path, photos_dir):
    """Every image a page shows is a file this build wrote under /img/ from catalogue/photos. No remote image
    anywhere (no stock, Wikimedia or library photo), in markup, srcset, share images or CSS."""
    prods = [make_product(sku="ZL-1", photos="test-1.jpg;test-2.jpg"), make_product(sku="ZL-2")]
    out = build(tmp_path, prods, photos_dir)
    for f in out.rglob("*.html"):
        pg = Page(f.read_text(encoding="utf-8"))
        for img in pg.imgs:
            assert img["src"].startswith("/img/") and "http" not in img["src"], (f, img["src"])
            assert all(part.strip().startswith("/img/") for part in img["srcset"].split(",")), (f, img["srcset"])
        og = pg.meta("og:image")
        assert og.startswith(BASE + "/img/") or og == BASE + "/og-default.jpg", (f, og)
    for f in (out / "static").rglob("*.css"):
        assert not re.search(r"url\(\s*['\"]?https?:", f.read_text(encoding="utf-8")), f
    written = {p.name for p in (out / "img").rglob("*")}
    assert any(name.startswith("zl-1-2-") for name in written) and any(name.startswith("zl-2-1-") for name in written)


def test_remote_image_detector_fires_on_bad_input():
    bad = Page('<img src="https://upload.wikimedia.org/x.jpg" alt="a" srcset="https://images.unsplash.com/y 800w">')
    assert "http" in bad.imgs[0]["src"] and not bad.imgs[0]["srcset"].strip().startswith("/img/")
