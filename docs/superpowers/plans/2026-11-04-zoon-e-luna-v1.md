# Zoon e Luna v1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** One repo, one source of truth (`catalogue/products.csv`), many outputs: guarded static bilingual site, channel post generator, ops KPI report, CI guards, Cloudflare Pages deploy.

**Architecture:** A small Python package `zel/` (catalogue loader, guards, config, images, site builder, channel generator) driven by `build.py`. Jinja2 templates plus plain CSS. Guards are pure functions returning `Violation` lists; `build.py` exits non-zero if any exist. `ops/report.py` is standalone (stdlib only).

**Tech Stack:** Python 3.11+ (tomllib), Jinja2, Pillow (image resize and OG images), pytest, Playwright (screenshots only), Lighthouse (scores only).

**Spec:** `docs/brief.md`

## Global Constraints

- Build must FAIL on any guard violation (margin, honest labelling, completeness, sample safety).
- Never invent artisan names, certification numbers, reviews, testimonials, press mentions, legal details. Unknowns render as `[TO BE FILLED]`.
- Sample rows: `status=draft` and `SAMPLE` in SKU. Production build excludes drafts. Only `--preview` includes them, noindex.
- Italian at `/`, English at `/en/`, language switcher on every page.
- No cart, no backend, no JS framework, no third-party requests by default (no web fonts, analytics off).
- Repo is private. No GitHub Pages. Deploy is Cloudflare Pages (build `pip install -r requirements.txt "pytest>=8" && python -m pytest -q && python build.py`, output `site/`). `landed_cost_eur` and `notes` never appear in any generated file.
- Design follows the installed Hallmark skill (`.claude/skills/hallmark`), brand rules override it: product images only from `catalogue/photos/`.
- Retail price >= 2.4x landed cost. Gates: 50 units, 40% gross margin, 30% stranger buyers, KILL above EUR 15 per sale.
- No em dashes in any text or code comments.

---

### Task 1: Catalogue loader and seed data
**Files:** Create `zel/catalogue.py`, `catalogue/products.csv`, `tools/make_placeholders.py`, `tests/conftest.py`, `tests/test_catalogue.py`
**Interfaces:** Produces `Product` (frozen dataclass, `Decimal` money), `load_products(path) -> list[Product]`, `CatalogueError`, `Product.from_row(row, line)`.
- [ ] Tests first: parses a good row; rejects bad status/tier/technique/number/bool; duplicate SKU; seed file has 6 rows, 2 per tier, all draft, all SKU contain SAMPLE, no artisan names or cert numbers.
- [ ] Implement, generate placeholder JPGs, run tests, commit.

### Task 2: Guards (TDD core)
**Files:** Create `zel/guards.py`, `tests/test_guards.py`
**Interfaces:** Consumes `Product`. Produces `Violation(sku, guard, message)`, `check_margin`, `check_honest_labelling`, `check_completeness(p, photos_dir)`, `check_sample_safety`, `check_gi_reference`, `check_catalogue(products, photos_dir)`, `lint_text(text, gi_certified, composition_pct) -> list[str]`.
- [ ] For each guard: one failing-row test and one passing-row test (including boundary: price exactly 2.4x passes; "pashmina blend" without composition fails; certified pashmina passes; draft rows exempt from margin and completeness).
- [ ] Run to see FAIL, implement, run to see PASS, commit.

### Task 3: Config, i18n, images
**Files:** Create `site.toml`, `zel/config.py`, `zel/i18n.py`, `zel/images.py`, `tests/test_images.py`
**Interfaces:** `load_config(path, base_url=None) -> dict` with `base_path`; `route(page_key, lang, slug=None) -> str`; `process_photo(src, dest_dir, stem) -> PhotoSet(widths, og_path)`.
- [ ] Tests: base_path derived from base_url; webp variants never upscale; OG image is 1200x630.

### Task 4: Static site builder
**Files:** Create `zel/site.py`, `zel/templates/*.html`, `zel/content/*.html`, `zel/static/css/site.css`, `zel/static/js/shop.js`, `build.py`, `tests/test_site.py`
**Interfaces:** `build_site(products, config, out_dir, photos_dir, preview=False) -> list[str]` (written page paths); `build.py [--preview] [--base-url URL] [--channels] [--include-draft] [--out DIR]`.
- [ ] Tests: production build has zero draft/SAMPLE content; preview has drafts with noindex; all 9 pages in IT and EN; hreflang and switcher on every page; WhatsApp link has SKU, name, price; Stripe button only when link set; JSON-LD Product has no review or rating keys; sitemap lists only indexable URLs; robots.txt; analytics script absent by default and present only when flag set; placeholders in footer; guard violation makes `build.py` exit non-zero.
- [ ] Implement design (off-white, night blue, saffron, system serif, crescent logo), run tests, commit.

### Task 5: Channel content generator
**Files:** Create `zel/channels.py`, `tests/test_channels.py`
**Interfaces:** `render_channels(p, config) -> dict[str, str]` (filename to text); `write_channels(products, config, out_dir)`; constants `ETSY_TITLE_MAX=140`, `ETSY_TAGS_MAX=13`, `ETSY_TAG_LEN=20`.
- [ ] Tests: Etsy title <= 140, <= 13 tags each <= 20 chars, unique; voiceover within 20 to 30 seconds (word-count model); every output passes `lint_text`; no `#pashmina` unless certified; all 9 files written per SKU.

### Task 6: Ops tracker
**Files:** Create `ops/orders.csv`, `ops/phase2_flags.toml`, `ops/report.py`, `tests/test_ops_report.py`
- [ ] Tests: units vs 50, gross margin %, stranger %, cost per sale per campaign, KILL above 15 (and spend with zero sales), gate table PASS/FAIL, empty file does not crash.

### Task 7: CI, Cloudflare deploy docs, Hallmark audit, verification
**Files:** Create `.github/workflows/ci.yml`, `README.md`, `tools/screenshots.py`, `docs/screenshots/*`
- [ ] `.github/workflows/ci.yml`: pytest + guards + build on every push and PR (job `tests-and-guards`, to be a required check). Test that landed cost never leaks. README: Cloudflare Pages dashboard steps and branch protection steps.
- [ ] Hallmark audit (Floor tier fixed, lower tiers listed). Preview build, 12 screenshots (Home, Shop, Product x iPhone, desktop x IT, EN), inspect each image for layout bugs, fix, repeat.
- [ ] Lighthouse mobile on Home, Shop, Product, scores into README.
- [ ] README with assumptions at top, 3-step product add, record a sale, weekly report, channel posts, custom domain, v2 ideas, "still need from you".
- [ ] Full suite green, push branch.

## Self-review
Spec coverage: catalogue (T1), guards (T2), site and SEO and analytics flag (T3, T4), channels (T5), ops (T6), deploy and README and acceptance (T7). Names used across tasks (`Product`, `Violation`, `load_config`, `route`, `build_site`, `render_channels`) are defined once above.
