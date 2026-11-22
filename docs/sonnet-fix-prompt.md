# Prompt for the implementation session

Copy everything below the line into a new Claude Code session (Sonnet) on the `hissansadiq/zoon-e-luna` repository.

---

Read CLAUDE.md, docs/design-review.md and docs/DESIGN.proposed.md first.

You are implementing an approved subset of an art direction review of the Zoon e Luna site. The review is in `docs/design-review.md` (findings Z01 to Z35), the target design system is `docs/DESIGN.proposed.md`. CLAUDE.md's rules and tests are fixed: they win over this prompt, over the review and over any skill's advice. If something here conflicts with CLAUDE.md, stop that item, leave it undone and report it.

## Starting point

- Start from branch `claude/gifted-babbage-g4esnz` (it holds the code with the Phase 0 fix, the review, the proposal and the "before" screenshots). Commit on the branch your session designates; if none is designated, create `claude/design-fixes` from `claude/gifted-babbage-g4esnz`. Do not touch `main` and do not open a pull request unless the owner asks.
- Set up exactly as CLAUDE.md "How to run" says: a virtualenv, `pip install -r requirements-dev.txt`, `python -m pytest` (292 tests pass at the start; confirm this number before you change anything and report it).
- Playwright's Chromium is already installed in cloud sessions; do not download another browser. Anything you install for checks (Lighthouse, puppeteer-core, font packages) goes in a scratch folder **outside the repo**. Never add it to `requirements.txt`, `requirements-dev.txt`, a lockfile or the repo.

## Skills to load

- **frontend-design** for every UI change, kept strictly within `docs/DESIGN.proposed.md`. If it is not installed in your session, say so in your first message and treat `docs/DESIGN.proposed.md` as the only design authority.
- **ponytail** for every change: the smallest change that fully solves each finding. No new abstractions, options or "for later" code.
- **website-design:web-review** and **design:accessibility-review** at the end of every phase, on the rebuilt preview at 375 and 1440 px.
- **design:ux-copy** or **copywriting-kit:copy-edit** only for the copy changes listed in a phase. Keep every product name, number, price, fibre claim and GI claim exactly as it is.
- Do not invoke the Hallmark skill as a designer and never edit anything inside `.claude/skills/hallmark/`. You only run its audit script (Final check).

## Rules for every phase

1. **Never weaken, skip or delete a test, guard or honesty rule.** If a fix seems to need a test changed, stop that fix, leave it out and list it under "Needs approval" in your summary.
2. **All tests pass after every phase** (`python -m pytest`), and `python build.py --check` passes.
3. **One commit per phase**, message `design(phase N): <what>`, ending with the attribution lines your session supplies. Commit only the files the phase allows plus its screenshots. Push after each commit with `git push -u origin <branch>`.
4. **Before and after screenshots per phase** in `docs/design-review/after/phase-N/`, named `before-<page>-<lang>-<width>.png` and `after-<page>-<lang>-<width>.png`, first screen only (375x812 and 1440x900, device scale factor 2). Pages: `home-it`, `home-en`, `shop-it`, `product-gi-it` (`/prodotto/zl-sample-005/`), `story-it`, plus any page the phase changes. Write the capture script in the scratch folder, not in the repo. Shrink each PNG to a 256-colour palette with Pillow (`Image.quantize(colors=256)`) so the repo stays small. Look at every capture yourself before committing.
5. **No em dashes or en dashes** anywhere you write (code, comments, copy, docs, commit messages). Before each commit run this check on the files you touched and fix any hit (a bracket pattern in `grep` gives false positives on «, ’ and ₹ in a byte locale, so use this):

   ```bash
   python3 -c "import sys; bad=[f for f in sys.argv[1:] if any(c in open(f, encoding='utf-8', errors='ignore').read() for c in '\u2013\u2014')]; print(bad or 'no dashes'); sys.exit(bool(bad))" $(git diff --name-only HEAD; git ls-files --others --exclude-standard)
   ```
6. **Hallmark Floor stays green** (contrast, instant visible focus, reduced motion, no horizontal scroll from 320 to 1920 px, every colour and font family as a token, every padding, margin and gap from `--space-*`, no uppercase or tracked labels at 15 px or under, no middle-dot strings, no eyebrows, no `transition: all`, no `vh` hero).
7. **Performance:** Lighthouse mobile 95 or more in all four categories on `/`, `/negozio/` and `/prodotto/zl-sample-005/` after phases 1 and 4, CLS under 0.01. Run Lighthouse from an npm folder outside the repo against a local copy of the preview build with the `noindex` meta removed (as CLAUDE.md describes).
8. **Do not invent content.** Anything marked TODO FOUNDER in the review is out of scope (list at the end). Placeholders («[TO BE FILLED]») stay visible.
9. Keep these hooks exactly as they are, because tests read them: `<p class="lead">` and its sentence; the card attribute order `data-band="…" data-category="…" data-gi="…"`; `data-filters`, `data-filter`, `data-value`, `aria-pressed`, `data-count`, `data-empty`, `data-grid`; `data-order="whatsapp"`, `data-order="card"`, `data-order="whatsapp-general"`, `data-ask="whatsapp"`; the band labels; the badge text «Pashmina certificata GI» / «GI-certified pashmina» inside every certified card; the sentence «GI: Indicazione Geografica rilasciata in India» and its English twin on GI product pages; `mark class="placeholder"`; the shop's first card eager and cards from the third on lazy; `srcset` with 400w, 800w, 1200w; the Cloudflare build command; `requirements.txt`.

---

## Phase 1: tokens and typography

**Fixes:** Z02, Z04, Z13, Z26, Z27, Z28.

**May touch:** `zel/static/css/site.css`, new folder `zel/static/fonts/`, `zel/templates/base.html` (one preload link only), `tests/test_site.py` (new tests only), `docs/design-review/after/phase-1/`.

**Must not change:** any copy, template structure, route, Python module, existing test assertion, image pipeline.

**Do:**

1. In a scratch folder: `npm pack @fontsource/eb-garamond@5.3.0 @fontsource/hanken-grotesk@5.3.0`, unpack, copy these five files into `zel/static/fonts/`: `eb-garamond-latin-400-normal.woff2`, `eb-garamond-latin-400-italic.woff2`, `eb-garamond-latin-500-normal.woff2`, `hanken-grotesk-latin-400-normal.woff2`, `hanken-grotesk-latin-500-normal.woff2`. Copy each package's `LICENSE` as `zel/static/fonts/OFL-eb-garamond.txt` and `OFL-hanken-grotesk.txt`. Check the five files total 101,728 bytes.
2. In `site.css`: `@font-face` rules with relative URLs (`url("../fonts/…")`), `font-display: swap`; the two metric fallback faces exactly as in `DESIGN.proposed.md` section 2; replace the `:root` colour and font tokens with the block in section 9 (keep the space tokens), then update every rule that used a deleted token. Where the element using a deleted token is rebuilt or removed in a later phase, map it to the nearest new token for now: the hero's gradient and six star gradients become a flat `--color-ink` background (phase 2 rebuilds the hero), `.hero-moon` fills with `--color-thread`, `.btn-line-light` gets a `--color-on-ink-muted` border and `--color-on-ink` text, `.value-n` uses `--color-muted` (phase 3 removes it), `--color-focus-night` becomes `--color-focus-on-ink`, links use `--color-ink`. Saffron no longer fills buttons, badges, the nav underline or footer headings; `.preview-banner`, `.flag` and `mark.placeholder` use `--color-flag` / `--color-placeholder`. Headings weight 400 (h3 500), the type scale from section 2, wordmark EB Garamond 500 with the italic «e» at 400 in ink, `.hero h1 { max-width: 18ch }`. Active and hover nav underline: 1px ink. Remove the `translateY` hover and press on `.btn` and its reduced-motion override; transitions list their properties.
3. In `base.html` `<head>`: `<link rel="preload" href="{{ u('/static/fonts/eb-garamond-latin-400-normal.woff2') }}" as="font" type="font/woff2" crossorigin>`.
4. Update the Hallmark stamp at the top of `site.css`: display EB Garamond, body Hanken Grotesk, saffron as thread. Keep the existing answered and waived lines (38i, 78).
5. New tests in `tests/test_site.py`: `test_web_fonts_are_self_hosted_and_within_budget` (build the site; every `@font-face` `src` in built CSS is a relative or same-site URL, never `http`; every referenced file exists under `static/fonts/`; the woff2 files total at most 150 KB; every preload link is local) and `test_font_budget_detector_fires_on_bad_input` (the same check fed a CSS string with a `https://fonts.gstatic.com/...` URL and an oversized file list must report problems). Put the shared check in one small helper inside the test file.

**Acceptance:**

- `python -m pytest` all green, 294 or more tests.
- Contrast (compute and report): ink on paper 15.70:1, muted on paper 6.16:1, paper on ink-hover 12.08:1, thread focus ring on ink 5.81:1, nav current underline ink on paper 15.70:1.
- Screenshots: headings render in EB Garamond and body in Hanken at 375 and 1440 (not Times, not Inter); no saffron fill anywhere on the public pages.
- Lighthouse mobile 95+ in all four categories on the three pages, CLS under 0.01. If performance falls under 95, drop Hanken (keep system-ui body) and say so.
- `grep -c "#e8a317\|#f1b530\|#fdf1d3\|#232c66\|#0d1130\|#1f2759" zel/static/css/site.css` returns only the `--color-flag` definition.

## Phase 2: layout

**Fixes:** Z01 (structure only: hero without photo; the photo option comes in phase 4), Z06, Z08, Z11, Z12, Z15, Z31, Z32.

**May touch:** `zel/static/css/site.css`, `zel/templates/base.html`, `home.html`, `page.html`, `notfound.html`, `product.html` (gallery markup only), `zel/i18n.py` (new keys `menu` and `photo_count` in both languages, nothing else), `tests/test_site.py` (new tests only), `docs/design-review/after/phase-2/`.

**Must not change:** any existing UI string, product data, the lead sentence, the honesty texts, the guards.

**Do:**

1. Hero: delete the gradient, the six star gradients and the `.hero-moon` SVG and its CSS. Paper background, height auto, head, lead, one primary button (shop) and the guide as a text link. Mobile first screen: the first product row must start inside 812 px on the preview home.
2. Header (Z06): under 56rem one row: wordmark, then `<details class="menu"><summary>{{ t.menu }}</summary><ul>…the five links…</ul></details>` and the language link. Render the `<details>` with `open`; directly after it put one inline line `<script>if(!matchMedia('(min-width: 56rem)').matches)document.currentScript.previousElementSibling.open=false</script>` so phones get it closed before paint and no-JS visitors still see the links. From 56rem hide the summary and lay the links inline. Each link at least 44px tall on phones. Keep `aria-current="page"` and the `nav` landmark label.
3. Home order (Z08): hero, products, promises, story and guide. Delete `.section-warm` usage and rule. Grid: 2 columns under 36rem, 3 from 36rem, delete the 4-column step.
4. Text pages (Z11): `.wrap.prose { max-width: var(--wide); } .prose > * { max-width: var(--measure); }` and the same left edge for `.page-head`.
5. Gallery (Z12, Z32): `.shot:only-child { flex-basis: 100%; }`; above the strip on phones a static count from the template, `{{ v.images|length }} {{ t.photo_count }}` («foto» / «photos»), hidden from 56rem and when there is one photo; from 56rem the first photo full width and the rest in a two-column grid.
6. Footer (Z15): ink band, headings in `--color-on-ink-muted`, links without underline at rest (underline on hover and focus), 44px tall, the two lists side by side on phones, focus ring in thread.
7. Short pages (Z31): `body { min-height: 100svh; display: flex; flex-direction: column; } main { flex: 1; }`.
8. New tests: the menu exists on every page with all five links and the language link (`test_phone_menu_lists_every_page`), and the home page has no `.hero-moon` and no gradient in the built CSS (`test_hero_has_no_illustration_or_gradient`, with a negative control on a bad string).

**Acceptance:**

- All tests green.
- At 375: header is one row no taller than 64 px; no clipped nav word; first product row visible on the preview home first screen; one-photo product photo is as wide as the content column.
- At 1440: on `/la-nostra-storia/` and `/404.html` the h1 and the first paragraph share the same left edge (measure with `getBoundingClientRect().left`, difference at most 1 px); the footer touches the bottom of the window on `/404.html`.
- No horizontal scroll at 320, 375, 768, 1440, 1920 px on every page (measure `scrollWidth`).
- Keyboard: Tab reaches the menu summary, Enter opens it, every link is reachable, the focus ring is visible on paper and on the footer.

## Phase 3: components

**Fixes:** Z05, Z07, Z09, Z10, Z14, Z16, Z21, Z22, Z25, Z35.

**May touch:** `zel/static/css/site.css`, `zel/templates/_macros.html`, `home.html`, `shop.html`, `product.html`, `zel/static/js/shop.js`, `zel/i18n.py`, `zel/site.py` (spec row order and data for the product block only), `tests/test_site.py` (new tests only), `docs/design-review/after/phase-3/`.

**Must not change:** the honesty lint, the GI texts, product names, prices, compositions, the WhatsApp message format, the Stripe rule, any `data-*` hook listed in rule 9.

**Do:**

1. Buttons (Z05): rename `.btn-saffron` to `.btn-primary` and `.btn-ink` to `.btn-secondary` in CSS and every template (grep first), styles from `DESIGN.proposed.md` section 6, radius 0. Language switch as plain text with a 44px tap area.
2. Filters (Z05, Z10): text toggles per section 6. Copy change: `shop_intro` keeps only its first sentence («Per ogni pezzo trovi misure, composizione, cura e lavaggio.» / «Every piece lists size, composition and care.»).
3. Empty filter state (Z22): a «Mostra tutti» / «Show all» button inside `[data-empty]` that resets every group to its first chip; new key `show_all` in both languages; the reset reuses the existing chip click logic in `shop.js` (a few lines).
4. Vocabulary (Z21): `shop_count` «pezzi» / «pieces»; `no_results` «Nessun pezzo con questi filtri.» / «No pieces match these filters.»
5. Cards (Z14): name `--text-card`, price Hanken 400 1rem, GI tag per section 6 with the badge text verbatim, radius 0.
6. Promises (Z09): a hairline list without numerals (delete `.value-n` markup and CSS); `values_title` «Tre promesse» / «Three promises»; the three item texts unchanged.
7. Product block (Z07, Z16, Z25): order exactly as `DESIGN.proposed.md` section 6, "Product information block". The composition line uses the same translated text as the Composizione spec row. The GI block holds the badge text, `gi_explain` verbatim, the certificate reference row when real (move it out of the spec list, same text and label `gi_ref`), and a text link to the guide with a new key `gi_guide_link` («Come riconoscere la vera pashmina» / «How to tell real pashmina»: these are the guide's existing page titles). Drop the Categoria spec row. Trust line: new key `trust_line` built with `cfg.site.shipping_from`, «Spediamo da {city}. Diritto di recesso di 14 giorni.» / «Shipped from {city}. 14-day right of withdrawal.», shown only when the piece is not sold out (the order note right above already links to the shipping and returns page, which holds the legal detail). Spec values capitalised for display with `.specs dd::first-letter { text-transform: uppercase; }`. No middle dots.
8. Breadcrumb (Z35): in `product.html` keep `<nav class="crumbs">` but show only the shop link; delete the `/` separator and the product name `<span>`. No test change.
9. New tests: `test_trust_line_on_available_products_only` (present in both languages on a live product, absent on a sold-out one), `test_gi_block_links_to_the_guide_and_shows_the_reference` (certified product page contains the guide URL inside the GI block and the real reference; an uncertified page has neither), `test_empty_filter_state_has_a_reset_button`.

**Acceptance:**

- All tests green, including every GI, pashmina, tier, cost-leak and filter test.
- `/prodotto/zl-sample-005/` at 375: name, composition line and price visible in the first screen below the photo; GI block reads as one unit; order button ink.
- Shop at 375: the first card row starts inside the first screen.
- design:ux-copy review of every changed string, both languages, with before and after listed in the commit message body.
- Contrast of every new pair computed and at least 4.5:1 for text, 3:1 for borders that carry meaning.

## Phase 4: pages and content hooks

**Fixes:** Z01 (hero photo option), Z03 (code part only), Z17, Z19, Z29, Z30.

**May touch:** `site.toml` (one new commented key, empty by default), `zel/config.py`, `zel/site.py`, `zel/images.py`, `zel/templates/home.html`, `zel/templates/_macros.html`, `zel/templates/product.html`, `zel/i18n.py`, `zel/static/css/site.css`, `tests/` (new tests only), `README.md` (one short paragraph on `hero_photo`), `docs/design-review/after/phase-4/`.

**Must not change:** the photo rules (only `catalogue/photos/`, the 300 KB cap, the widths), the honesty rules, the existing share image path `og-default.jpg`.

**Do:**

1. Hero photo (Z01): `[home] hero_photo = ""` in `site.toml` with a one-line comment. When it names a file in `catalogue/photos/`, process it with the existing pipeline into `/img/` and show it in the hero (4:5 above the head on phones, right column from 56rem, `fetchpriority="high"`, alt text in the page language, for example the hero head). When the file is missing, fail the build with a clear message (same style as the other config errors). Leave the value empty: choosing the photo is TODO FOUNDER. Tests: `test_hero_photo_is_used_when_set_and_comes_from_catalogue_photos` and `test_missing_hero_photo_fails_the_build`. `test_product_images_only_come_from_catalogue_photos` must still pass unchanged.
2. Empty catalogue (Z03 code part): when no product is published, the hero's primary action is the WhatsApp contact (`t.contact_wa`, `wa_general_url`, `data-order="whatsapp-general"`), and the coming-soon block keeps its text without a second button. Test: `test_empty_catalogue_hero_points_to_whatsapp`. `test_empty_shop_shows_coming_soon` must still pass.
3. Share image (Z17): `make_default_og` draws paper background, a small crescent in `--color-thread`, the wordmark in EB Garamond 500 with the italic «e» from `zel/static/fonts/` (Pillow reads woff2 directly; verify), tagline in ink. No gradient. Keep the file name and size 1200x630.
4. Actions copy (Z19): `cta_shop` «Vedi i pezzi» / «See the pieces»; `see_all` «Tutti i pezzi» / «All pieces».
5. Image hints (Z30): cards `sizes="(min-width: 72rem) 22rem, (min-width: 36rem) 31vw, 46vw"`; gallery `sizes="(min-width: 72rem) 35rem, (min-width: 56rem) 50vw, 88vw"`; on home only the hero photo is eager (cards lazy), on the shop keep the first card eager.
6. Dead code (Z29): delete `.card-note`, the duplicated `.hero-inner` padding, and the unused keys `order_title`, `price_label`, `back_shop`, `foot_based`, `draft_flag`, `spec_gi`, `contact_email`, `contact_instagram`, `lang_name` from both languages. Grep the whole repo for each before deleting.

**Acceptance:**

- All tests green, including the new ones and their negative controls.
- Public build home (`python build.py`) at 375: the hero action opens WhatsApp; no link leads to an empty shop from the hero.
- Preview with a temporary `hero_photo = "SAMPLE-005-2.jpg"` (do not commit that value): hero shows the photo, headline, lead and action all visible at 1280x800 and the photo plus head visible at 375x812. Revert the value before committing.
- `site/og-default.jpg` opened and checked by eye: brand serif, no gradient.
- Lighthouse mobile 95+ in all four categories on the three pages, CLS under 0.01, LCP reported.

---

## Final check (after phase 4)

1. `rm -rf out site && python build.py && python build.py --preview --base-url http://localhost:8000`.
2. `python -m pytest`: report the number of tests and that all pass.
3. Lighthouse mobile on `/`, `/en/`, `/negozio/`, `/prodotto/zl-sample-005/`: all four categories 95 or more, CLS under 0.01; report the numbers in a table.
4. Hallmark Floor audit, following CLAUDE.md: install `puppeteer-core` in a scratch folder outside the repo and set `HALLMARK_PUPPETEER` to it; create a wrapper script that runs Playwright's Chromium with `--no-sandbox` and set `CHROME_PATH` to it; serve `out/preview` and run, for each route in the README's Hallmark table, `node .claude/skills/hallmark/scripts/sloplint.mjs zel/static/css zel/templates --render --url http://localhost:8000<route> --tier floor --genre editorial`. Target: 0 Floor failures on Home, Shop, Product and 404; text pages may report only rule 58 (accepted by the owner).
5. web-review and accessibility-review pass on the final preview at 375 and 1440, both languages.
6. The dash check from rule 5, run over every file changed since `claude/keen-carson-c4ltxi`, prints «no dashes».
7. Update the README's Lighthouse and Hallmark tables with the new numbers (that is the only README change besides the `hero_photo` paragraph).
8. One-screen summary for the owner: the phases and commits, findings fixed by ID, test count, Lighthouse table, Hallmark result, anything you skipped and why, and the two lists below unchanged unless you resolved something.

---

## Excluded: TODO FOUNDER (do not implement, do not invent)

- Z03 (data part): `legal_name`, `vat_number`, `address`, `email`, shipping costs, delivery times, carrier.
- Z18: the hero head. Keep «Il Kashmir, senza trucchi.» / «Kashmir, without the tricks.» until the founder chooses.
- Z20: story page founder lines and the sentence about invented reviews. Do not edit `story.it.html` or `story.en.html`.
- Z23: «per Natale» in `soon_text`.
- Z24: the wording of the INR line (the layout change is allowed only as part of Z07).
- Z33: per-photo descriptions for alt text.
- Z34: «Esaurito» or «Venduto». When decided, show the word on the price line and fade the photo instead of a sticker (from F22).
- The choice of `hero_photo` and every real photo.

## Excluded: TEST CHANGE, NEEDS APPROVAL

None. No finding in the review requires a test to be weakened, deleted or rewritten. If you hit one anyway, stop that item, leave the test as it is, and list it here in your summary with the test name and the reason.
