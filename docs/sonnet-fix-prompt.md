# Prompt for the implementation session

Copy everything below the line into a new session.

---

Read CLAUDE.md and docs/design-review.md first.

You are implementing the design fixes listed in `docs/design-review.md` for the Zoon e Luna site. The review is the specification: section 2 gives the exact palette, type system, spacing and motion rules, and section 3 gives the findings (F01 to F22) with their fixes. Do not redesign beyond it. Where this prompt and the review disagree, stop and ask.

## Ground rules, for every phase

1. **Never weaken, delete, skip or loosen a test, a guard or an honesty rule.** If a change cannot pass without editing an existing test, do not make that change: record it under "Blocked: TEST CHANGE, NEEDS APPROVAL" in your phase summary and move on. Adding new tests is allowed and expected; each new rule gets one test that passes on good input and one that fails on bad input.
2. **Work on a new branch** cut from `claude/zoon-e-luna-design-audit-hdqzbp`. Do not touch `main`, do not open a pull request.
3. **One phase, one commit.** After each phase: run the whole suite (`python -m pytest -q`), run `python build.py --check` and `python build.py`, take the screenshots, then commit. If anything fails, fix it inside the phase before committing. Then stop and post the phase summary; continue to the next phase only when told to.
4. **Never edit:** anything in `.claude/skills/hallmark/`, `catalogue/products.csv`, `catalogue/photos/`, `zel/guards.py`, `zel/channels.py`, `zel/pronunciation.py`, `ops/`, `requirements.txt`, the Cloudflare build command, any existing test's assertions.
5. **Keep these strings and hooks exactly,** because tests and `shop.js` read them:
   - `<p class="lead">` holding the hero sentence (`t.hero_text`), unchanged wording, and no "direct" or "at the source" claim anywhere else.
   - The badge text `Pashmina certificata GI` / `GI-certified pashmina` inside every certified card's `<li>` and in the product page's main text; never inside an uncertified card.
   - `t.gi_explain` once in the main text of every certified product page.
   - On the shop: `data-filters`, `data-filter`, `.chip` buttons with `data-value` and `aria-pressed`, `data-grid`, `data-count`, `data-empty`, card `data-band`, `data-category`, `data-gi`; the first two cards eager with `fetchpriority="high"`, the rest `loading="lazy" decoding="async"`; `srcset` with 400w, 800w, 1200w; `width`, `height`, `sizes` on every image.
   - `data-order="whatsapp"`, `data-order="card"`, `data-order="whatsapp-general"`, `data-ask="whatsapp"`.
   - The language switch (`data-lang-switch`) and hreflang on every page; the same UI string keys in Italian and English.
   - `[TO BE FILLED]` placeholders rendered inside `<mark class="placeholder">`, visibly highlighted.
   - No class name containing `star`, `rating` or `review`.
6. **Standing rules:** no em dashes or en dashes in any file; no tier names in anything a customer sees; Italian at `/`, English at `/en/`; no remote image, font or script; no stock, library or generated images; no reviews, ratings or testimonials; no invented facts. Stack stays Python, Jinja2, plain CSS, with `shop.js` as the only script.
7. **Hallmark Floor stays green:** WCAG AA contrast (use the ratios in section 2 of the review), visible focus on every interactive element, reduced motion respected, no horizontal scroll at 320 and 375 px, tap targets at least 44 px.
8. **Performance stays green:** Lighthouse mobile 95 or more in all four categories on Home, Shop and a product page; web-font payload at most 150,000 bytes in total; no layout shift from fonts.

## Screenshots

Before phase 1, add `tools/design_shots.py` (Playwright, Python, same approach as `tools/screenshots.py`). It builds the preview site, serves it, and captures the same set as the review: pages home, shop, product (`zl-sample-003`), product-gi (`zl-sample-005`), product-blend (`zl-sample-004`), story, guide, shipping, contact, privacy, legal in both languages, plus the Italian 404, at 375 and 1440 px wide, as `<page>-<lang>-<width>-fold.png` (375x812 and 1440x900) and `<page>-<lang>-<width>-full.png`, into a folder given as an argument. Also capture home, shop and product-gi in Italian at 320 px wide and assert `document.documentElement.scrollWidth <= window.innerWidth` on every page at 320 and 375.

"Before" for each phase is the previous phase's output (for phase 1, the originals in `docs/design-review/`). "After" goes to `docs/design-review/after/phase-N/`. Reduce the PNGs (Pillow, 128-colour quantise) so each phase folder stays under 6 MB. Look at the captures yourself before committing; a phase is not done because the tests pass.

## Phase 1: tokens and typography

**Fixes:** F02, F03 (token level), F18, F21.

**May touch:** `zel/static/css/site.css`, `zel/static/fonts/` (new), `zel/templates/base.html` (font preload and theme colour only), `tools/design_shots.py` (new), `tests/test_design.py` (new), `README.md` and `CLAUDE.md` (facts that changed: fonts are now self-hosted).

**Do:**
- Get the two font files from npm, in a folder outside the repo: `npm pack @fontsource-variable/newsreader@5.3.0`, then copy `files/newsreader-latin-wght-normal.woff2` (58,084 bytes) and `files/newsreader-latin-wght-italic.woff2` (64,520 bytes) into `zel/static/fonts/`, together with the package's OFL licence text as `zel/static/fonts/OFL.txt`. Commit only those three files.
- `@font-face` for both, `font-display: swap`, `font-weight: 200 800`. Add a fallback `@font-face` (`local("Georgia")`, `local("Times New Roman")`) with `size-adjust`, `ascent-override`, `descent-override` and `line-gap-override` measured so a paragraph has the same height before and after the font loads. Preload the roman file in `base.html` with a relative URL through `u()`.
- Replace the colour tokens with the palette in section 2 of the review and delete the tokens it lists as removed. Add type tokens for every role in the type table. Apply them: Newsreader for headings (400), body, prices; the system sans stack only for the label role.
- Remove every `transform` transition; keep colour and opacity at 200 ms; make the reduced-motion block global.
- Delete unused rules; update the Hallmark stamp comment at the top of `site.css` to say fonts are self-hosted Newsreader.

**Must not change:** any template structure, any copy, layout widths, the header and footer markup.

**Accept when:**
- All existing tests pass. New tests in `tests/test_design.py` pass: (a) the sum of file sizes in the built `static/fonts/*.woff2` is at most 150,000 bytes, with a negative control proving the check fails on an oversized folder; (b) no `url(` in the built CSS starts with `http` or `//`, with a negative control; (c) the built CSS contains no `translateY` and none of the deleted token names.
- `python build.py` succeeds and `site/static/fonts/` holds the two woff2 files.
- Screenshots at 375 and 1440 show Newsreader in headings and body with no bold headline. Computed `font-family` of `h1` begins with `Newsreader`; computed `font-weight` of `h1` is 400.
- Contrast, computed from the tokens: ink on paper 15.78, muted on paper 5.86, muted on paper-2 5.31, saffron-ink on paper 5.35, paper on night 16.4, saffron on night 7.32. No text pair below 4.5:1.
- Lighthouse mobile on Home: all four categories 95 or more, CLS at most 0.02.

## Phase 2: layout

**Fixes:** F06, F11, F12, the spacing and gutter rules from section 2, the header part of F04 (language switch).

**May touch:** `zel/templates/base.html`, `zel/templates/page.html`, `zel/templates/notfound.html`, `zel/static/css/site.css`, `zel/i18n.py` (new string `menu` in both languages), `tests/test_design.py`.

**Do:**
- Header under 56rem: one row; wordmark left; right side a native `<details class="menu">` whose `<summary>` is the word from `t.menu` in label style, and the language link as plain label-style text with a 44 px tap area. The open panel lists the five nav links in Newsreader 1.5rem, full width, each at least 44 px tall. From 56rem: inline nav in label style, no `<details>` visible (render one `<nav>`; do not duplicate the links in the DOM if avoidable, and if you must, mark one set `hidden` by CSS so screen readers meet one).
- Active nav item: 1 px ink underline, `aria-current` kept.
- Text pages and 404: h1 and prose in one column, 38rem, one shared left edge.
- Footer per F12. Gutter and section spacing per section 2.

**Must not change:** nav link targets and labels, footer legal content and placeholders, skip link, `lang` and `hreflang` attributes.

**Accept when:**
- All tests pass, including `test_language_switcher_and_hreflang_on_every_page`, `test_footer_has_business_name_and_marked_placeholders`, `test_all_pages_exist_in_both_languages`, `test_ui_strings_have_the_same_keys_in_both_languages`.
- New test: every built page has exactly one element with `data-lang-switch`, and the header contains no element with inline horizontal overflow styling (negative control included).
- At 375 px: the header is one row, at most 64 px tall, no clipped word; the menu opens with keyboard (Enter and Space) and all five links are reachable by Tab. At 320 px: no horizontal scroll on any page.
- At 1440 px on the guide page: the h1's left edge and the first paragraph's left edge are within 1 px of each other.
- The phone footer on the contact page is at most 520 px tall.

## Phase 3: components

**Fixes:** F04 (buttons, filter controls, badge), F09, F13, F14, F17, F19, F22.

**May touch:** `zel/templates/_macros.html`, `zel/templates/product.html` (gallery markup and breadcrumb only), `zel/templates/shop.html` (filter markup only), `zel/static/css/site.css`, `zel/static/js/shop.js` (only if the filter markup change needs it; keep it under 1.5 KB and keep progressive enhancement), `tests/test_design.py`.

**Do:** buttons, filter chips and the GI mark per F04 and F09 (radius 0, 1 px borders, label style; the GI mark is the same text with a 1 px saffron rule, no pill, no fill). Cards per F09. Gallery per F13 and F14, with a "1 / N" label only when N is 2 or more. Sizes attributes per F17. Breadcrumb per F19 (keep the `nav.crumbs` landmark and its `aria-label`). Sold-out and SAMPLE treatment per F22.

**Must not change:** every hook listed in ground rule 5; the first-two-eager rule on the shop grid; image `width`, `height`, `srcset`.

**Accept when:**
- All tests pass, including `test_gi_badge_is_visible_on_cards_and_product_pages_only_for_certified`, `test_shop_cards_carry_filter_data`, `test_photos_are_responsive_webp_and_lazy_below_the_fold`, `test_tier_names_are_never_customer_visible`, `test_no_star_rating_or_review_ui_anywhere`.
- New tests: built CSS has no `border-radius: 999px` (negative control); a product with one photo renders one `.shot` and no gallery counter, a product with two renders the counter (both directions).
- Screenshots: `product-blend-it-375-fold.png` shows the single photo edge to edge inside the gutters with no empty strip; shop filters still filter (click each control in a Playwright check: counts change and `aria-pressed` updates); a sold-out fixture row built into a temp folder shows the sold-out word and the dimmed image.
- Every button, filter control and link in the header is at least 44 px tall at 375 px.

## Phase 4: pages

**Fixes:** F01, F05, F07, F08, F10, F15, F16, F20.

**May touch:** `zel/templates/home.html`, `zel/templates/shop.html`, `zel/templates/product.html`, `zel/static/css/site.css`, `zel/i18n.py` (strings in both languages), `zel/site.py` and `zel/config.py` (hero photo setting, spec grouping, the no-products flag), `site.toml` (new commented `[home]` section, empty by default), `tests/test_design.py`, `README.md` (how to set the hero photo), `CLAUDE.md`.

**Do:**
- **Home hero (F01):** remove the gradient, the star dots and the hero crescent. Add `[home] hero_photo = ""`, `hero_alt_it = ""`, `hero_alt_en = ""` to `site.toml`. When `hero_photo` is set it must be a file that exists in `catalogue/photos/` (the build fails with a clear message otherwise, and also fails if either alt text is empty); it goes through the existing image pipeline (WebP 400, 800, 1200, 300 KB cap) and renders 4:5, eager, `fetchpriority="high"`. When empty (the default), the hero is a flat `--color-night` band with type only. In both cases: h1, `<p class="lead">` with the unchanged sentence, one text link. On the home page the cards are then all lazy.
- **No published products (F15):** the hero link becomes the WhatsApp contact link; the collection section shows the existing "coming soon" text once.
- **Home order (F07, F08):** hero, collection, the single label statement (existing `v2_d` text, set large) with the guide link, then story and guide teasers. Remove the three-column block and `.section-warm`. Keep all existing string keys that are still used; delete unused keys from both languages together.
- **Shop (F10):** one-sentence intro, compact filters so the first product row begins within the first 812 px at 375 px wide.
- **Product (F05, F16):** the order in F05. Group the specs in `zel/site.py` into "label" (composition, origin, technique, GI certification with the reference when it is real) and "size and care" (size, weight, care). Never print a placeholder certificate reference. New strings in both languages for the two block titles.
- **Microcopy (F20, F16):** use the wording in the review as the default and list every changed string in the phase summary for the owner to approve. Do not change `hero_title` or `hero_text`.

**Must not change:** the hero sentence; the GI explanation sentence; guards; what data appears on a product page (nothing removed except the Category row; no cost, no notes, no tier).

**Accept when:**
- All tests pass, including `test_hero_says_it_and_nothing_else_does`, `test_hero_promise_is_one_short_sentence_with_kashmiri_and_honest_labels`, `test_gi_is_explained_on_gi_product_pages_and_in_the_guide`, `test_placeholder_certificate_reference_is_never_printed`, `test_product_images_only_come_from_catalogue_photos`, `test_every_image_has_alt_text_in_the_page_language`, `test_no_image_in_the_built_site_exceeds_300_kb_even_for_noisy_photos`, the four `test_no_cost_leak.py` tests, `test_product_json_ld`.
- New tests: hero photo set to an existing file renders one eager `/img/` image with alt text in the page language; a missing file fails the build; a set photo with empty alt fails the build; default config renders no hero image; with zero published products the home hero has no link to the shop; the built home CSS and HTML contain no `radial-gradient` and no `hero-moon`.
- Screenshots at 375 and 1440 for home, shop, product, product-gi in both languages. At 375x812: the home first screen shows wordmark, headline, the sentence and one link, nothing clipped; the shop first screen shows at least the top of the first product row; on the GI product the name, fibre line and price are visible without scrolling past the photo by more than one screen.
- Lighthouse mobile on Home, Shop and the GI product page: 95 or more in all four categories.

## Excluded: TEST CHANGE, NEEDS APPROVAL

Nothing in phases 1 to 4 needs an existing test changed. The items below would, so they are out of scope. Do not do them; list them again in your final summary.

1. **Shortening the card badge to "GI"** (a quieter card). Would require changing `tests/test_site.py::test_gi_badge_is_visible_on_cards_and_product_pages_only_for_certified`, which asserts the full badge text inside each certified card. Not recommended; the full text restyled as a label is the chosen fix.
2. **Moving the hero sentence out of `<p class="lead">`** or splitting it across elements. Would require changing `tests/test_corrections.py::test_hero_says_it_and_nothing_else_does` and `tests/test_site.py::test_hero_promise_is_one_short_sentence_with_kashmiri_and_honest_labels`, which locate the sentence by that element.
3. **Making all shop cards lazy** (if a future shop header pushes the grid below the fold). Would require changing `tests/test_corrections.py::test_photos_are_responsive_webp_and_lazy_below_the_fold`.

Also out of scope because they are the owner's copy decisions, not tests: rewording `hero_title` («Il Kashmir, senza trucchi.») and removing the shop filters altogether. See section 6 of the review.

## Final check

1. Fresh virtualenv on Python 3.12: `pip install -r requirements.txt "pytest>=8" && python -m pytest -q && python build.py` (the exact Cloudflare command). Report the test count and the result.
2. `python build.py --preview --base-url http://localhost:8000`, serve it, run `tools/design_shots.py` into `docs/design-review/after/final/`, and confirm no horizontal scroll at 320 and 375 px.
3. Lighthouse mobile (from an npm folder outside the repo, against a copy of the preview with the `noindex` meta stripped, as CLAUDE.md describes) on Home, Shop, a plain product, the GI product and the guide, Italian and English. All four categories 95 or more on every page.
4. Hallmark Floor audit as described in CLAUDE.md (`puppeteer-core` outside the repo, `HALLMARK_PUPPETEER`, `CHROME_PATH` pointing at a Playwright Chromium wrapper with `--no-sandbox`). Zero Floor failures on Home, Shop, Product and 404; text pages at Floor tier with rule 58 skipped as before.
5. Grep the diff for em dashes, en dashes and tier names. Confirm nothing from a scratch folder is committed.
6. Reply with a one-screen summary: one line per phase (commit hash, findings closed), the test count, the Lighthouse table, the Hallmark result, total font bytes, every UI string you changed (Italian and English, old and new) for the owner to approve, and the "TEST CHANGE, NEEDS APPROVAL" list.
