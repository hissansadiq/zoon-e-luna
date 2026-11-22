import csv
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

import pytest

import build as build_cli
from tests.helpers import good_row, make_product
from tests.htmlutil import Page
from zel.catalogue import COLUMNS
from zel.config import load_config
from zel.guards import lint_text
from zel.i18n import LANGS, PAGES, STRINGS, route
from zel.site import NAV_KEYS, build_site

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://shop.example"


def cfg(tmp_path, extra="", base_url=BASE):
    f = tmp_path / "site.toml"
    f.write_text(extra, encoding="utf-8")
    return load_config(f, base_url=base_url)


def build(tmp_path, products, photos_dir, preview=False, extra="", base_url=BASE):
    out = tmp_path / "out"
    build_site(products, cfg(tmp_path, extra, base_url), out, photos_dir, preview=preview)
    return out


def read(out, path):
    f = out / path.strip("/") / "index.html" if path.endswith("/") else out / path.strip("/")
    return f.read_text(encoding="utf-8")


def page(out, path):
    return Page(read(out, path))


LIVE = lambda **k: make_product(stripe_payment_link="", **k)  # noqa: E731


@pytest.fixture
def live_and_sample(photos_dir):
    return [
        make_product(sku="ZL-LIVE-001", name_it="Stola viva", name_en="Live stole", price_inr="4800"),
        make_product(sku="ZL-SAMPLE-001", status="draft", name_it="Stola finta", name_en="Fake stole", photos="test-2.jpg"),
    ]


# ---- samples never reach the live site ---------------------------------------
def test_production_build_excludes_drafts_everywhere(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir)
    text = " ".join(p.read_text(encoding="utf-8") for p in out.rglob("*.html"))
    assert "sample" not in text.lower() and "Stola finta" not in text and "Fake stole" not in text
    assert not (out / "prodotto" / "zl-sample-001").exists()
    assert not list((out / "img").rglob("*sample*"))
    assert "zl-sample" not in (out / "sitemap.xml").read_text().lower()
    assert (out / "prodotto" / "zl-live-001" / "index.html").is_file()


def test_preview_build_includes_drafts_and_is_noindex(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir, preview=True)
    assert (out / "prodotto" / "zl-sample-001" / "index.html").is_file()
    for f in out.rglob("*.html"):
        pg = Page(f.read_text(encoding="utf-8"))
        assert "noindex" in (pg.meta("robots") or ""), f
    assert "Disallow: /" in (out / "robots.txt").read_text()


# ---- structure -----------------------------------------------------------------
def test_all_pages_exist_in_both_languages(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir)
    for key in PAGES:
        for lang in LANGS:
            assert (out / route(key, lang).strip("/") / "index.html").is_file(), (key, lang)
    assert len(PAGES) == 8
    assert (out / "404.html").is_file() and (out / "favicon.svg").is_file()


def test_ui_strings_have_the_same_keys_in_both_languages():
    assert set(STRINGS["it"]) == set(STRINGS["en"])
    assert all(STRINGS["it"][k] and STRINGS["en"][k] for k in STRINGS["it"])


def test_language_switcher_and_hreflang_on_every_page(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir)
    for f in out.rglob("index.html"):
        pg = Page(f.read_text(encoding="utf-8"))
        rel = "/" + f.parent.relative_to(out).as_posix() + "/" if f.parent != out else "/"
        lang = "en" if rel.startswith("/en/") else "it"
        assert pg.lang == lang, rel
        switch = [a for a in pg.links if a.get("data-lang-switch")]
        assert len(switch) == 1, rel
        target = switch[0]["href"]
        assert target.startswith("/en/") != (lang == "en")
        assert (out / target.strip("/") / "index.html").is_file() or target == "/"
        alts = {l["hreflang"]: l["href"] for l in pg.linkrels if l.get("rel") == "alternate" and l.get("hreflang")}
        assert set(alts) == {"it", "en", "x-default"}, rel
        assert all(v.startswith(BASE) for v in alts.values())
        canon = [l["href"] for l in pg.linkrels if l.get("rel") == "canonical"]
        assert canon == [BASE + rel]


def test_every_internal_link_and_asset_resolves(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir, base_url="https://x.example/zoon-e-luna")
    prefix = "/zoon-e-luna"
    for f in out.rglob("*.html"):
        pg = Page(f.read_text(encoding="utf-8"))
        refs = pg.hrefs() + [i.get("src") for i in pg.imgs] + [s.get("src") for s in pg.scripts if s.get("src")]
        refs += [l.get("href") for l in pg.linkrels if l.get("rel") in ("stylesheet", "icon")]
        for ref in filter(None, refs):
            if ref.startswith(("http", "mailto:", "tel:", "#")):
                continue
            assert ref.startswith(prefix + "/") or ref == prefix, (f.name, ref)
            path = ref[len(prefix):].split("#")[0].split("?")[0] or "/"
            target = out / path.strip("/")
            assert (target / "index.html").is_file() or target.is_file(), (str(f.relative_to(out)), ref)


def test_every_image_has_alt_text_in_the_page_language(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir)
    for lang, path in (("it", "/prodotto/zl-live-001/"), ("en", "/en/product/zl-live-001/")):
        pg = page(out, path)
        assert pg.imgs
        for img in pg.imgs:
            if img.get("class") == "logo-mark":
                continue
            assert img.get("alt"), img
        main_alts = [i["alt"] for i in pg.imgs if i.get("alt")]
        assert any(("Stola viva" if lang == "it" else "Live stole") in a for a in main_alts)
    for f in out.rglob("*.html"):
        for img in Page(f.read_text(encoding="utf-8")).imgs:
            assert "alt" in img


# ---- ordering ------------------------------------------------------------------
def wa_params(href):
    q = parse_qs(urlparse(href).query)
    return unquote(q["text"][0])


def test_whatsapp_button_prefilled_with_sku_name_price(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir, extra='[whatsapp]\nnumber = "+39 333 000 0000"\n')
    for path, name in (("/prodotto/zl-live-001/", "Stola viva"), ("/en/product/zl-live-001/", "Live stole")):
        pg = page(out, path)
        wa = [a["href"] for a in pg.links if a.get("data-order") == "whatsapp"]
        assert len(wa) == 1 and wa[0].startswith("https://wa.me/393330000000?")
        msg = wa_params(wa[0])
        assert "ZL-LIVE-001" in msg and name in msg and "55" in msg and "€" in msg


def test_whatsapp_without_number_still_works(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir)
    wa = [a["href"] for a in page(out, "/prodotto/zl-live-001/").links if a.get("data-order") == "whatsapp"]
    assert wa and wa[0].startswith("https://wa.me/?text=")


def test_card_button_only_when_stripe_link_set(tmp_path, photos_dir):
    link = "https://buy.stripe.com/test_abc123"
    prods = [make_product(sku="ZL-A", stripe_payment_link=link), make_product(sku="ZL-B", stripe_payment_link="")]
    out = build(tmp_path, prods, photos_dir)
    assert link in read(out, "/prodotto/zl-a/") and link in read(out, "/en/product/zl-a/")
    assert "buy.stripe.com" not in read(out, "/prodotto/zl-b/")
    assert "buy.stripe.com" not in read(out, "/en/product/zl-b/")
    assert "buy.stripe.com" not in read(out, "/negozio/")


def test_sold_out_has_no_order_buttons(tmp_path, photos_dir):
    p = make_product(sku="ZL-S", status="sold_out", stripe_payment_link="https://buy.stripe.com/x")
    out = build(tmp_path, [p], photos_dir)
    html = read(out, "/en/product/zl-s/")
    assert "data-order" not in html and "buy.stripe.com" not in html
    pg = page(out, "/en/product/zl-s/")
    assert "Sold out" in pg.main_text
    ld = pg.jsonld[0]
    assert ld["offers"]["availability"] == "https://schema.org/OutOfStock"


# ---- SEO ----------------------------------------------------------------------
def test_product_json_ld(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir)
    pg = page(out, "/en/product/zl-live-001/")
    ld = [x for x in pg.jsonld if x.get("@type") == "Product"][0]
    assert ld["@context"] == "https://schema.org"
    assert ld["sku"] == "ZL-LIVE-001" and ld["name"] == "Live stole"
    assert ld["offers"]["price"] == "55.00" and ld["offers"]["priceCurrency"] == "EUR"
    assert ld["offers"]["availability"] == "https://schema.org/InStock"
    assert ld["offers"]["url"] == f"{BASE}/en/product/zl-live-001/"
    assert all(i.startswith(BASE + "/img/") for i in ld["image"])
    forbidden = {"review", "aggregateRating", "reviews", "award", "isBasedOn"}
    assert not forbidden & set(ld)
    blob = json.dumps(ld).lower()
    assert "rating" not in blob and "testimonial" not in blob


def test_open_graph_and_share_images(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir)
    pg = page(out, "/prodotto/zl-live-001/")
    assert pg.meta("og:title") and pg.meta("og:description")
    assert pg.meta("og:type") == "product" and pg.meta("og:locale") == "it_IT"
    img = pg.meta("og:image")
    assert img.startswith(BASE + "/img/")
    assert (out / urlparse(img).path.lstrip("/")).is_file()
    assert pg.meta("twitter:card") == "summary_large_image"
    home = page(out, "/")
    assert home.meta("og:image") == BASE + "/og-default.jpg" and (out / "og-default.jpg").is_file()
    assert page(out, "/en/").meta("og:locale") == "en_GB"


def test_sitemap_and_robots(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir)
    sm = (out / "sitemap.xml").read_text()
    for key in PAGES:
        for lang in LANGS:
            assert f"<loc>{BASE}{route(key, lang)}</loc>" in sm
    assert f"<loc>{BASE}/prodotto/zl-live-001/</loc>" in sm
    assert f"<loc>{BASE}/en/product/zl-live-001/</loc>" in sm
    assert 'hreflang="en"' in sm
    robots = (out / "robots.txt").read_text()
    assert f"Sitemap: {BASE}/sitemap.xml" in robots and "Disallow: /\n" not in robots


# ---- analytics, footer, privacy --------------------------------------------------
def test_analytics_off_by_default_and_no_third_party_requests(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir)
    for f in out.rglob("*.html"):
        pg = Page(f.read_text(encoding="utf-8"))
        assert all(not s.get("src", "").startswith("http") for s in pg.scripts), f
        assert "goatcounter" not in pg.html.lower() and "cloudflareinsights" not in pg.html.lower()
        assert not [l for l in pg.linkrels if l.get("href", "").startswith("http") and l.get("rel") != "canonical" and l.get("rel") != "alternate"]


def test_goatcounter_flag(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir, extra='[analytics]\nprovider = "goatcounter"\ngoatcounter_code = "zoon"\n')
    html = read(out, "/")
    assert 'data-goatcounter="https://zoon.goatcounter.com/count"' in html
    assert "gc.zgo.at/count.js" in html


def test_cloudflare_flag(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir, extra='[analytics]\nprovider = "cloudflare"\ncloudflare_token = "tok123"\n')
    html = read(out, "/en/")
    assert "static.cloudflareinsights.com/beacon.min.js" in html and "tok123" in html


def test_footer_has_business_name_and_marked_placeholders(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir)
    for f in out.rglob("index.html"):
        text = Page(f.read_text(encoding="utf-8")).text
        assert "Zoon e Luna" in text
        assert "P.IVA: [TO BE FILLED]" in text, f
        assert re.search(r"(Indirizzo|Address): .*\[TO BE FILLED\]", text), f


def test_filled_business_details_replace_placeholders(tmp_path, live_and_sample, photos_dir):
    extra = '[business]\nvat_number = "IT00000000000"\naddress = "Via Test 1, Napoli"\n'
    out = build(tmp_path, live_and_sample, photos_dir, extra=extra)
    text = page(out, "/").text
    assert "P.IVA: IT00000000000" in text and "Via Test 1, Napoli" in text


def test_shipping_page_mentions_14_day_withdrawal(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir)
    assert "14 giorni" in page(out, route("shipping", "it")).main_text
    en = page(out, route("shipping", "en")).main_text
    assert "14 days" in en and "withdraw" in en.lower()


def test_privacy_page_mentions_analytics_state(tmp_path, live_and_sample, photos_dir):
    off = page(build(tmp_path, live_and_sample, photos_dir), route("privacy", "en")).main_text
    assert "no cookies" in off.lower() and "not use analytics" in off.lower()
    on = page(build(tmp_path, live_and_sample, photos_dir,
                    extra='[analytics]\nprovider = "goatcounter"\ngoatcounter_code = "zoon"\n'),
              route("privacy", "en")).main_text
    assert "GoatCounter" in on and "no cookies" in on.lower()


# ---- shop ----------------------------------------------------------------------
def test_shop_cards_carry_filter_data(tmp_path, photos_dir):
    prods = [
        make_product(sku="ZL-1", category="muffler", price_eur="29", landed_cost_eur="11"),
        make_product(sku="ZL-2", category="stole", price_eur="55", landed_cost_eur="22"),
        make_product(sku="ZL-3", tier="halo", category="stole", price_eur="189", landed_cost_eur="75",
                     gi_certified="true", gi_cert_ref="R1"),
    ]
    out = build(tmp_path, prods, photos_dir)
    html = read(out, "/negozio/")
    for band, cat, gi in (("low", "muffler", "false"), ("mid", "stole", "false"), ("high", "stole", "true")):
        assert f'data-band="{band}" data-category="{cat}" data-gi="{gi}"' in html
    for group in ("band", "category", "gi"):
        assert f'data-filter="{group}"' in html
    text = page(out, "/negozio/").main_text
    assert "Fino a €50" in text and "Da €50 a €100" in text and "Oltre €100" in text
    assert "Pashmina certificata GI" in text
    assert "shop.js" in html


TIER_WORDS = re.compile(r"\b(entry|core|halo|essentials|essenziali)\b|data-tier", re.IGNORECASE)


def tier_words(text):
    return sorted({m.group(0).lower() for m in TIER_WORDS.finditer(text)})


def test_tier_word_detector_fires_on_bad_input():
    """Negative control for the tier-name test below."""
    assert tier_words('<li data-tier="entry">Halo</li>') == ["data-tier", "entry", "halo"]
    assert tier_words("<p>The Core Edit, Entry level</p>") == ["core", "entry"]
    assert tier_words("<p>Stola in lana, fino a \u20ac50</p>") == []


def test_tier_names_are_never_customer_visible(tmp_path, photos_dir):
    prods = [make_product(sku="ZL-1", tier="entry", price_eur="29", landed_cost_eur="11"),
             make_product(sku="ZL-2", tier="core"),
             make_product(sku="ZL-3", tier="halo", price_eur="189", landed_cost_eur="75", gi_certified="true", gi_cert_ref="R1")]
    out = build(tmp_path, prods, photos_dir)
    for f in out.rglob("*"):
        if f.suffix in (".html", ".xml", ".css", ".js", ".txt"):
            assert tier_words(f.read_text(encoding="utf-8")) == [], f
    cfg_ = cfg(tmp_path)
    from zel.channels import write_channels
    for f in write_channels(prods, cfg_, tmp_path / "ch"):
        assert tier_words(f.read_text(encoding="utf-8")) == [], f


def test_gi_badge_is_visible_on_cards_and_product_pages_only_for_certified(tmp_path, photos_dir):
    gi = make_product(sku="ZL-GI", tier="halo", price_eur="189", landed_cost_eur="75", gi_certified="true", gi_cert_ref="R1",
                      name_en="Pashmina stole", name_it="Stola pashmina", material="pashmina", composition_pct="100% pashmina")
    plain = make_product(sku="ZL-PL")
    out = build(tmp_path, [gi, plain], photos_dir)
    for shop, product_en in (("/negozio/", False), ("/en/shop/", True), ("/", False)):
        html = read(out, shop)
        card = html[html.index('data-gi="true"'):]
        card = card[: card.index("</li>")]
        assert ("GI-certified pashmina" if product_en else "Pashmina certificata GI") in card
        plain_card = html[html.index('data-gi="false"'):]
        plain_card = plain_card[: plain_card.index("</li>")]
        assert "pashmina" not in plain_card.lower()
    assert "Pashmina certificata GI" in page(out, "/prodotto/zl-gi/").main_text
    assert "GI-certified pashmina" in page(out, "/en/product/zl-gi/").main_text


def test_no_star_rating_or_review_ui_anywhere(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir)
    for f in out.rglob("*"):
        if f.suffix in (".html", ".css", ".js", ".xml"):
            body = f.read_text(encoding="utf-8")
            assert "\u2605" not in body and "\u2606" not in body, f
            assert not re.search(r"aggregateRating|\"review\"|class=\"[^\"]*(star|rating|review)", body), f
            assert not re.search(r"\.(star|rating|review)\b", body) or f.suffix == ".html", f


def test_hero_promise_is_one_short_sentence_with_kashmiri_and_honest_labels(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir)
    for path, words in (("/", ("kashmiri", "onest")), ("/en/", ("kashmiri", "honest"))):
        pg = page(out, path)
        lead = re.search(r'<p class="lead">(.*?)</p>', pg.html, re.S).group(1).strip()
        assert len(lead.split()) <= 12 and lead.count(".") == 1 and lead.endswith(".")
        assert all(w in lead.lower() for w in words)
        assert "pashmina" not in lead.lower()


def test_empty_shop_shows_coming_soon(tmp_path, photos_dir):
    out = build(tmp_path, [make_product(status="draft", sku="ZL-SAMPLE-1")], photos_dir)
    it = page(out, "/negozio/").main_text
    assert "presto" in it.lower()
    assert "data-tier" not in read(out, "/negozio/")
    assert "soon" in page(out, "/en/").main_text.lower()


def test_inr_price_shown_only_when_set(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample + [make_product(sku="ZL-NOINR")], photos_dir)
    assert "₹4,800" in page(out, "/en/product/zl-live-001/").main_text
    assert "₹" not in page(out, "/en/product/zl-noinr/").main_text


def test_certified_product_shows_gi_badge_and_reference(tmp_path, photos_dir):
    p = make_product(sku="ZL-GI", tier="halo", name_en="Pashmina stole", name_it="Stola pashmina",
                     gi_certified="true", gi_cert_ref="SUPPLIED-REF-7", composition_pct="100% pashmina")
    out = build(tmp_path, [p], photos_dir)
    text = page(out, "/en/product/zl-gi/").main_text
    assert "GI" in text and "SUPPLIED-REF-7" in text


def test_uncertified_product_page_body_never_says_pashmina(tmp_path, photos_dir):
    p = make_product(sku="ZL-W")
    out = build(tmp_path, [p], photos_dir)
    for path in ("/prodotto/zl-w/", "/en/product/zl-w/"):
        pg = page(out, path)
        assert lint_text(pg.main_text, False, p.composition_pct) == []
        assert "pashmina" not in json.dumps(pg.jsonld).lower()


# ---- CLI: guards make the build fail ---------------------------------------------
def write_catalogue(tmp_path, rows):
    f = tmp_path / "products.csv"
    with open(f, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    return f


def run_cli(tmp_path, rows, photos_dir, *extra):
    cfg_file = tmp_path / "site.toml"
    cfg_file.write_text("", encoding="utf-8")
    out = tmp_path / "out"
    code = build_cli.main([
        "--catalogue", str(write_catalogue(tmp_path, rows)), "--photos", str(photos_dir),
        "--config", str(cfg_file), "--out", str(out), "--base-url", BASE, *extra,
    ])
    return code, out


@pytest.mark.parametrize(
    "bad",
    [
        {"price_eur": "30"},                       # margin
        {"name_en": "Pashmina stole"},             # honest labelling
        {"photos": ""},                            # completeness
        {"sku": "ZL-SAMPLE-1"},                    # sample safety (status stays live)
    ],
)
def test_cli_fails_on_each_guard_violation_and_writes_nothing(tmp_path, photos_dir, bad):
    code, out = run_cli(tmp_path, [good_row(**bad)], photos_dir)
    assert code != 0 and not out.exists()


def test_cli_succeeds_on_good_catalogue(tmp_path, photos_dir, capsys):
    code, out = run_cli(tmp_path, [good_row()], photos_dir)
    assert code == 0 and (out / "index.html").is_file()


def test_cli_builds_the_real_sample_catalogue_without_samples():
    out = ROOT / "out" / "_test_site"
    code = build_cli.main(["--out", str(out), "--base-url", BASE])
    assert code == 0
    html = " ".join(p.read_text(encoding="utf-8") for p in out.rglob("*.html"))
    assert "SAMPLE" not in html
    assert not list(out.glob("prodotto/*"))


# ---- self-hosted web fonts ---------------------------------------------------------------------------------------------
FONT_BUDGET_BYTES = 150_000


def font_problems(css, files, preloads):
    """Problems with web fonts. `files` maps a built path ("static/fonts/x.woff2") to its size in bytes."""
    import posixpath
    problems = []
    for block in re.findall(r"@font-face\s*\{[^}]*\}", css):
        for url in re.findall(r"url\(\s*['\"]?([^'\")\s]+)", block):
            if re.match(r"(https?:)?//", url):
                problems.append(f"remote font: {url}")
            elif posixpath.normpath(posixpath.join("static/css", url)) not in files:
                problems.append(f"missing font file: {url}")
    if sum(files.values()) > FONT_BUDGET_BYTES:
        problems.append(f"fonts total {sum(files.values())} bytes, budget {FONT_BUDGET_BYTES}")
    problems += [f"remote preload: {h}" for h in preloads if re.match(r"(https?:)?//", h)]
    return problems


def test_web_fonts_are_self_hosted_and_within_budget(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir)
    css = (out / "static" / "css" / "site.css").read_text(encoding="utf-8")
    assert "@font-face" in css
    fonts = {f.relative_to(out).as_posix(): f.stat().st_size for f in (out / "static" / "fonts").glob("*.woff2")}
    preloads = [m for f in out.rglob("*.html")
                for m in re.findall(r'<link rel="preload"[^>]*href="([^"]+)"', f.read_text(encoding="utf-8"))]
    assert preloads and all("eb-garamond-latin-400-normal.woff2" in h for h in preloads)
    assert font_problems(css, fonts, preloads) == []


def test_font_budget_detector_fires_on_bad_input():
    bad_css = '@font-face { font-family: "X"; src: url("https://fonts.gstatic.com/s/x.woff2") format("woff2"); }'
    problems = font_problems(bad_css, {"static/fonts/big.woff2": 200_000}, ["https://fonts.gstatic.com/x.woff2"])
    assert len(problems) == 3
    missing = font_problems('@font-face { src: url("../fonts/gone.woff2"); }', {}, [])
    assert missing == ["missing font file: ../fonts/gone.woff2"]
    assert font_problems('@font-face { src: local("Arial"); }', {}, []) == []


# ---- layout: phone menu and hero (phase 2) ------------------------------------------------------------------------------
def menu_problems(html, lang):
    """Problems with the header menu: the details element, the five page links in order, the language link."""
    head = re.search(r"<header.*?</header>", html, re.S)
    if not head:
        return ["no header"]
    head = head.group(0)
    problems = []
    if '<details class="menu" open>' not in head or "<summary>Menu</summary>" not in head:
        problems.append("no open details menu with a Menu summary")
    want = [route(k, lang) for k in NAV_KEYS]
    got = re.findall(r'<li><a href="([^"]+)"', head)
    if got != want:
        problems.append(f"menu links {got}, wanted {want}")
    if "data-lang-switch" not in head:
        problems.append("no language link in the header")
    return problems


def test_phone_menu_lists_every_page(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir)
    pages = list(out.rglob("*.html"))
    assert len(pages) >= 17
    for f in pages:
        lang = "en" if f.relative_to(out).parts[0] == "en" else "it"
        assert menu_problems(f.read_text(encoding="utf-8"), lang) == [], f


def test_menu_detector_fires_on_bad_input():
    bad = '<header><a data-lang-switch href="/en/">EN</a><ul><li><a href="/negozio/">x</a></li></ul></header>'
    assert len(menu_problems(bad, "it")) == 2
    assert menu_problems("<p>no header</p>", "it") == ["no header"]


def illustration_problems(html, css):
    return [x for x in ("hero-moon", "gradient(") if x in html or x in css]


def test_hero_has_no_illustration_or_gradient(tmp_path, live_and_sample, photos_dir):
    out = build(tmp_path, live_and_sample, photos_dir)
    css = (out / "static" / "css" / "site.css").read_text(encoding="utf-8")
    assert illustration_problems(read(out, "/"), css) == []
    assert illustration_problems(read(out, "/en/"), css) == []


def test_illustration_detector_fires_on_bad_input():
    assert illustration_problems('<svg class="hero-moon">', "a { background: linear-gradient(red, blue); }") == ["hero-moon", "gradient("]
    assert illustration_problems("<h1>Hi</h1>", ".hero { background: var(--color-paper); }") == []
