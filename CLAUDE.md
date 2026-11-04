# Zoon e Luna: handover for a new session

Read this first. Then read `README.md` (owner-facing instructions) and `docs/italian-review.md` (copy decisions).

## What this is

Zoon e Luna is Hissan's small e-commerce brand: authentic Kashmiri crafts (fine-wool stoles with sozni and aari embroidery, mufflers, papier-mâché, a few GI-certified pashmina pieces), based in Naples, Italian first and English second. This repo is "one source of truth, many outputs". `catalogue/products.csv` feeds a guarded static bilingual website, ready-to-paste channel posts (Vinted, Subito, Instagram, WhatsApp Status, video scripts for an Italian ElevenLabs voice) and an ops KPI report. Stack: Python 3.11+ (tests and deploy use 3.12), Jinja2 templates, plain CSS, about 1 KB of vanilla JS for the shop filters, Pillow for images, pytest. The site is static: no cart, no backend. Orders go through a prefilled WhatsApp message, and a "Pay by card" button appears only when a Stripe Payment Link is set. The repo is **private** because `products.csv` holds landed costs.

Code lives in `zel/` (catalogue, guards, config, i18n, images, site, channels, pronunciation), templates in `zel/templates/`, page copy in `zel/templates/content/<page>.<lang>.html`, UI strings in `zel/i18n.py`, settings in `site.toml`. `build.py` is the one command. Work branch: `claude/gifted-babbage-g4esnz` (merged with the Italian review branch). Nothing is merged to `main` and no PR is open.

## Rules and the tests that enforce them

Every rule below fails the build or the test suite when broken. A rule without a test is marked so.

| Rule | Enforced by |
| --- | --- |
| **Margin:** a live or sold-out product's `price_eur` is at least 2.4 times `landed_cost_eur`. | `tests/test_guards.py::test_margin_passes_at_exactly_2_4x`, `::test_margin_fails_just_below_2_4x`, `::test_margin_fails_when_cost_missing_on_live`; build fails: `tests/test_site.py::test_cli_fails_on_each_guard_violation_and_writes_nothing` |
| **"Pashmina" only when GI-certified.** Exception: a line with "pashmina blend" or "misto pashmina" AND `composition_pct` filled. Applies to every row (drafts too), to name, description, material and care text, and to every generated post, tag, hashtag and voiceover. | `tests/test_guards.py::test_pashmina_in_any_text_field_fails_when_not_certified`, `::test_blend_phrase_without_composition_fails`, `::test_pashmina_without_blend_phrase_fails_even_with_composition`, `::test_honest_labelling_applies_to_drafts_too`; `tests/test_channels.py::test_generator_refuses_text_that_breaks_the_rule`, `::test_no_pashmina_hashtag_unless_certified`; `tests/test_voice.py::test_honest_lint_runs_on_the_text_before_respelling`; `tests/test_site.py::test_uncertified_product_page_body_never_says_pashmina` |
| **Completeness:** a live product has at least one photo file that exists, name and description in both IT and EN, a price, a category and a tier. | `tests/test_guards.py::test_completeness_fails_on_bad_live_row` (10 bad rows), `::test_completeness_passes_on_good_row` |
| **Sample safety:** a SKU containing `SAMPLE` must stay `draft`; samples never reach the public site. | `tests/test_guards.py::test_sample_sku_must_stay_draft`; `tests/test_site.py::test_production_build_excludes_drafts_everywhere`; `tests/test_catalogue.py::test_seed_has_six_samples_two_per_tier_all_draft` |
| **GI reference:** `gi_certified=true` on a published product needs a real `gi_cert_ref` (not empty, not `[TO BE FILLED]`). Never invent a certificate number. | `tests/test_guards.py::test_certified_live_product_needs_a_real_reference`; `tests/test_channels.py::test_placeholder_certificate_reference_is_never_printed` |
| **GI is written «GI», never «IG» or «IGP».** GI product pages and the IT guide explain it once: «GI: Indicazione Geografica rilasciata in India». | `tests/test_corrections.py::test_gi_is_never_written_as_ig_or_igp`, `::test_gi_is_explained_on_gi_product_pages_and_in_the_guide` |
| **GI badge** ("Pashmina certificata GI") shows on cards and product pages of every certified product, and only those. | `tests/test_site.py::test_gi_badge_is_visible_on_cards_and_product_pages_only_for_certified` |
| **No tier names** (Entry, Core, Halo, Essenziali, Essentials) in anything a customer sees. Tier stays internal. The shop filters by price band (`shop.band_edges`, default 50 and 100), category and GI certification. | `tests/test_site.py::test_tier_names_are_never_customer_visible` (site and channel files), `::test_tier_word_detector_fires_on_bad_input`, `::test_shop_cards_carry_filter_data` |
| **No landed cost, no `notes` column** in any generated HTML, JSON-LD, sitemap, CSS, JS or channel file. | `tests/test_no_cost_leak.py` (4 tests, including `::test_leak_detector_fires_on_a_leaking_file_and_ignores_lookalikes` and a run over the real catalogue) |
| **No invented reviews, ratings, testimonials, press, artisan names or certificate numbers.** The 1 to 5 star look does not exist; the stars in the hero are CSS dots. Product JSON-LD has no `review` or `aggregateRating`. | `tests/test_site.py::test_no_star_rating_or_review_ui_anywhere`, `::test_product_json_ld`; `tests/test_catalogue.py::test_seed_has_no_invented_credentials` |
| **Product images come only from `catalogue/photos/`.** Never a stock, Wikimedia or library photo as a product image. No remote image anywhere. Library photos are allowed only as clearly credited atmosphere, and none is used. | `tests/test_corrections.py::test_product_images_only_come_from_catalogue_photos`, `::test_remote_image_detector_fires_on_bad_input` (this test was added at handover; before it the rule had no test) |
| **Photos:** resized to WebP at 400, 800, 1200 px (never enlarged), `srcset`, lazy loading below the first screen, every written image at most 300 KB. | `tests/test_corrections.py::test_no_image_in_the_built_site_exceeds_300_kb_even_for_noisy_photos`, `::test_size_cap_actually_has_to_work_for_noise`, `::test_photos_are_responsive_webp_and_lazy_below_the_fold`; `tests/test_config_images.py` |
| **Hero is the only place a "direct" or "at the source" claim may appear.** IT: «Artigianato kashmiri, etichette oneste, direttamente dagli artigiani.» EN: "Kashmiri craft, honestly labelled, direct from the artisans." One sentence, 12 words at most, contains "kashmiri" and the stem "onest" (IT) or "honest" (EN). | `tests/test_corrections.py::test_hero_says_it_and_nothing_else_does`, `::test_no_supply_claim_in_channel_text`, `::test_supply_claim_detector_fires_on_bad_input`; `tests/test_site.py::test_hero_promise_is_one_short_sentence_with_kashmiri_and_honest_labels` |
| **Bilingual:** Italian at `/`, English at `/en/`, language switcher and `hreflang` on every page, the same UI string keys in both languages, 8 pages in both. | `tests/test_site.py::test_language_switcher_and_hreflang_on_every_page`, `::test_all_pages_exist_in_both_languages`, `::test_ui_strings_have_the_same_keys_in_both_languages`, `::test_every_image_has_alt_text_in_the_page_language` |
| **Italian wording:** the care label is «Cura e lavaggio», never «Manutenzione». Visible text says «aari», «sozni», «kani». | `tests/test_corrections.py::test_care_label_is_cura_e_lavaggio_everywhere_in_italian`, `::test_the_word_manutenzione_is_not_in_any_source_file` |
| **Respellings («àari», «sòsni», «kàni», «pashmìna», «Zun e Luna») appear only inside the voiceover text of the Italian video scripts**, never on the site or in any other channel file. | `tests/test_corrections.py::test_respellings_appear_only_inside_the_italian_voiceover`; dictionary export: `tests/test_voice.py::test_elevenlabs_dictionary_export` |
| **Voiceovers:** Italian scripts are 20 to 30 seconds (2.5 words per second), with word count and duration on the first line of the file. The voice is the brand ("we", default) or the founder ("I", Hissan), never an artisan, a customer or an invented person. The technique sentence is skipped when the product name already contains the technique word. | `tests/test_voice.py::test_every_italian_script_is_20_to_30_seconds`, `::test_count_and_duration_are_the_first_line_of_each_video_file`, `::test_default_voice_is_the_brand_never_a_person`, `::test_voiceover_lint_rejects_artisan_customer_or_quoted_speakers`; `tests/test_corrections.py::test_technique_sentence_is_skipped_when_the_name_has_the_technique` |
| **AI voice is labelled:** every caption that goes with an AI-voiced video (Instagram IT and EN, WhatsApp Status) ends with `Voce generata con AI / AI-generated voice`. | `tests/test_voice.py::test_captions_end_with_the_ai_voice_label` |
| **No em dashes or en dashes** in any generated text, page copy, comment or doc (the owner's standing rule). | `tests/test_voice.py::test_no_dashes_in_generated_text` covers generated text only; the rest is by convention (grep before committing) |
| **Privacy by default:** no third-party fonts or scripts, no cookies, analytics off unless `site.toml` says otherwise. | `tests/test_site.py::test_analytics_off_by_default_and_no_third_party_requests`, `::test_goatcounter_flag`, `::test_cloudflare_flag` |
| **Placeholders stay visible:** unknown legal details render as `[TO BE FILLED]`, never as invented values. | `tests/test_site.py::test_footer_has_business_name_and_marked_placeholders`, `tests/test_config_images.py::test_real_config_loads_with_safe_defaults` |
| **Ops report:** KILL above EUR 15 per sale, Phase 2 gates (50 units, 40% margin, 30% strangers, pop-up flag). | `tests/test_ops_report.py` (16 tests) |

When you add a rule, add a test that passes on good input AND one that fails on bad input (a negative control). Several checks here have one on purpose.

## Decisions and accepted deviations

- **Italic "e" in the wordmark ("Zoon *e* Luna") is kept.** Hallmark rule 38i forbids one italic word in a heading; the wordmark is the logo, not a heading. Accepted deviation, noted in the CSS stamp.
- **Section heads stay at about 32 px** under a larger hero head (Hallmark Reflex 78), waived in the CSS stamp: heads at hero scale would shout over product photographs. Section gaps under 120 px and thin sections on Shop and Product (Reflex 59 and 77) are also kept: they are working pages, not landing pages.
- **Hallmark design skill** is installed at `.claude/skills/hallmark/` (from github.com/Nutlope/hallmark, pinned in `skills-lock.json`). It was used as an audit, not as a design generator: the look (night blue, saffron, off-white, moon, quiet premium) is the owner's. **Floor tier only** is applied on the text pages (story, guide, shipping and returns, privacy, legal, contact); rule 58 (words per screen) is skipped there on purpose. Home, Shop, Product and the 404 pass the Floor with zero failures. **Never edit anything inside `.claude/skills/hallmark/`.** No Hallmark hooks are installed. Its scratch files are `.hallmark/` (gitignored). To re-run the audit you need `puppeteer-core` installed OUTSIDE the repo (point `HALLMARK_PUPPETEER` at that folder) and a Chromium wrapper script that adds `--no-sandbox` (set `CHROME_PATH` to it); use Playwright's Chromium, do not download another.
- **Etsy is disabled by a flag** (`[channels] etsy = false` in `site.toml`). Etsy does not allow reselling handicrafts the seller did not make or design, and the stock is bought finished from artisan suppliers. The generator stays in `zel/channels.py` and works when the flag is true. Etsy is not mentioned in the README. `docs/brief.md` and the old plan mention Etsy as history, and one ops test uses "etsy" as a sample sales channel name; leave those.
- **AI voice is labelled** in captions, and the README tells the owner to switch on Instagram's AI label when posting.
- **Cloudflare Pages, not GitHub Pages.** The repo is private, so it deploys through Cloudflare's GitHub integration (the owner connects it once). Public site output directory is `site/`. A separate preview build (`--preview`) includes drafts and is hidden from search engines.
- **Exact Cloudflare build command** (do not change it without telling the owner): `pip install -r requirements.txt "pytest>=8" && python -m pytest -q && python build.py`. It runs the tests before every deploy, so a failing test or guard stops the deploy and Cloudflare keeps the last good version. **pytest appears only in that command and in `requirements-dev.txt`.** `requirements.txt` is runtime only (Jinja2, Pillow), and `requirements-dev.txt` (pytest plus Playwright) must never be installed on Cloudflare because Playwright is not needed there. `pyproject.toml` has no `addopts` on purpose, so the command's single `-q` keeps the pass/fail summary. Verified in a fresh Python 3.12 virtualenv: 230 tests passed and the build succeeded (not yet verified on Cloudflare itself). `.python-version` and the `PYTHON_VERSION` variable pin 3.12.
- **GitHub Actions is blocked by an account billing flag** (the owner's statement). `.github/workflows/ci.yml` is valid YAML, but its only run so far ended `startup_failure`. Until the flag is cleared, tests run only locally and inside the Cloudflare build command. Branch protection on a private repo also needs GitHub Pro or Team.
- **Customers see price bands, never tiers.** `tier` stays in the CSV only for pricing discipline.
- **Material and composition are written in English** in the CSV and translated for Italian through the `[terms]` table in `site.toml`. A word missing from the table stays as typed.
- **Guards apply to `live` and `sold_out`; honest labelling applies to every row.** Four guards go beyond the brief (sample safety, real GI reference, tier and category required, photo files must exist).
- **Voice defaults:** brand voice, 2.5 words per second, AI label on. Model recommendation for Italian: ElevenLabs Multilingual v2 (`eleven_multilingual_v2`), also test `eleven_v3`. The English voice is not decided; `video_script_en.txt` stays a separate file.
- **No em dashes anywhere.** Use commas, colons or full stops.

## Open items

1. **Everything marked `[TO BE FILLED]`:** `legal_name`, `vat_number` (P.IVA), `address`, `email` in `site.toml`; `whatsapp.number` (empty, WhatsApp buttons open a contact picker until set); shipping costs, delivery times and carrier on the shipping and returns pages; GI certificate references on the two sample halo rows; Stripe Payment Links; optional `instagram_url`. `python build.py` prints what is still unfilled.
2. **Supplier confirmation for the hero's "direct" claim.** The owner will confirm supplier details before any "direct" or "at the source" claim beyond the hero. Until then the footer tagline, the three promises and the story page make none (tests enforce it). If the supplier chain includes a trader, reword the hero too.
3. **Real data:** real product photos, real landed costs and prices, founder story lines for the story page. All 6 products are SAMPLE drafts with placeholder images, so the public site shows "the collection is coming soon".
4. **Unverified, because they could not be checked from the sandbox:**
   - The build on Cloudflare itself (only a local fresh-venv run is verified), and the Cloudflare dashboard steps in the README.
   - Audio: the respellings in `catalogue/pronunciation.csv` and the model recommendation are untested by ear.
   - Vinted and Subito listing limits (titles are capped at 50 characters, conservative) and the Vinted field name «Condizioni».
   - The exact Instagram AI-label menu wording (Meta's help page says realistic AI voiceovers need the label).
   - Legal pages (shipping and returns, privacy, legal notice) need a lawyer or commercialista; the EU fibre-naming rule for "pashmina" on labels (Regulation 1007/2011) needs a labelling adviser.
   - A native Italian speaker's read of all Italian copy (one review round is done).
   - Real-device and screen-reader testing (only Lighthouse and the Hallmark checks were run).
   - The GitHub Actions workflow has never run.
5. **Etsy:** stays off unless the owner designs the products or Etsy's rules change.
6. **Pending follow-up list from the owner.** The owner said a further list of changes is coming in the next session. It had not been received when this file was written, so nothing from it is assumed or started. Ask for it first, and do not begin other work before you have it.

## How to run

```bash
python -m venv .venv
.venv/bin/pip install -r requirements-dev.txt        # Windows: .venv\Scripts\pip ...
.venv/bin/python -m pytest                            # whole suite, 232 tests at handover, about 20 seconds
.venv/bin/python build.py --check                     # guards only
.venv/bin/python build.py                             # public site into site/ (no drafts)
.venv/bin/python build.py --preview --base-url http://localhost:8000   # site WITH sample products into out/preview, noindex
.venv/bin/python -m http.server 8000 --directory out/preview
.venv/bin/python build.py --channels --include-draft  # channel posts into out/channels/<sku>/ plus pronunciation_it.pls
.venv/bin/python ops/report.py                        # weekly KPI report
.venv/bin/python tools/screenshots.py                 # screenshots into docs/screenshots/ (needs Playwright's Chromium; CHROMIUM_PATH optional)
```

Lighthouse is run from an npm folder outside the repo (`npx lighthouse` against a local copy of the preview build with the `noindex` meta stripped, so the SEO score means something). `out/`, `site/` and `.hallmark/` are gitignored. Nothing from a scratch folder may be committed.

Git: commit with the attribution lines the session supplies; push with `git push -u origin claude/gifted-babbage-g4esnz`; do not open a PR or touch `main` unless asked.
