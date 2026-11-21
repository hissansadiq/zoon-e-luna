# Zoon e Luna

One repo, one source of truth (`catalogue/products.csv`), many outputs: a guarded bilingual website, ready-to-paste posts for every channel, and a weekly KPI report.

## Assumptions I made (read these first)

I used your defaults and decided the rest. Change any of these and tell me.

1. **Python 3.11 or newer.** The settings reader needs it. The libraries are Jinja2 and Pillow (image resizing) in `requirements.txt`. pytest and Playwright are for development and live in `requirements-dev.txt`; Cloudflare never installs that file, its build command installs `pytest>=8` by itself.
2. **The repo is private.** `products.csv` holds landed costs, so nothing deploys from GitHub Pages. The site is not deployed yet; on launch day it goes to Cloudflare Pages (see "Status and launch day"). A test proves that landed cost and the `notes` column never appear in any generated HTML, JSON-LD or channel file.
3. **Guards apply to `live` and `sold_out` rows** (both are published). The honest-labelling guard applies to **every** row, drafts included, and reads name, description, material and care text in both languages.
4. **Six guards beyond your three**, because they close real loopholes: a `SAMPLE` SKU must stay `draft`; a published product with `gi_certified=true` needs a real `gi_cert_ref` (not empty, not `[TO BE FILLED]`); a published product needs `tier` and `category` (the shop filters need them); every listed photo file must exist in `catalogue/photos/`; every photo must be a .jpg, .jpeg, .png or .webp that opens; a published product's Stripe link must start with `https://`. The honest-labelling guard also reads `composition_pct`.
5. **Customers never see "entry / core / halo".** Tier stays in the CSV for your pricing discipline. The shop filters by price band (default: up to 50, 50 to 100, over 100; change `band_edges` in `site.toml`), by category, and by "Pashmina certificata GI". The GI badge shows on cards and product pages for every certified product.
6. **`material` and `composition_pct` are written in English** in the CSV. Italian pages and posts translate them through the `[terms]` table in `site.toml`. A word not in the table stays as typed.
7. **Prices:** the site shows EUR. `price_inr` is shown as an indicative line on the product page, with no India checkout.
8. **Orders:** one row in `ops/orders.csv` is one piece sold (there is no quantity column). Gross margin is `(price paid - landed cost - shipping cost) / price paid`. Ad spend is not in gross margin; it appears as cost per sale per campaign.
9. **No analytics by default.** The site loads no third-party fonts or scripts. GoatCounter or Cloudflare Web Analytics can be switched on in `site.toml`.
10. **Italian text has had one review round** (`docs/italian-review.md`, then your corrections). It still needs a native read, and the legal pages (shipping and returns, privacy, legal notice) need a lawyer or commercialista. I did not invent any legal detail: unknowns show as `[TO BE FILLED]`.
11. **Video voice is the brand by default** ("we", Zoon e Luna). You can switch to the founder (Hissan, "I") in `site.toml`. The scripts never speak as an artisan, a customer or anyone else, and a test enforces it.
12. **Speaking pace is 2.5 words per second** to size voiceovers. Check the generated audio length by ear.
13. **Design.** The look (night blue, saffron, off-white, moon) is yours. I audited it with the installed Hallmark skill and fixed everything at its non-negotiable tier. Results are at the end of this file.

## Quick start

```bash
python -m venv .venv
.venv/bin/pip install -r requirements-dev.txt     # Windows: .venv\Scripts\pip install -r requirements-dev.txt
.venv/bin/python -m pytest                          # all tests
.venv/bin/python build.py --preview                 # site WITH sample products into out/preview (hidden from search engines)
.venv/bin/python -m http.server 8000 --directory out/preview
```

Open http://localhost:8000. For the preview, build with `--base-url http://localhost:8000` so links match.

`python build.py` (no flags) builds the **public** site into `site/`: drafts and `SAMPLE` products are not in it. With only sample data, the public shop says "the collection is coming soon", which is correct.

## Add a product in 3 steps

1. **Photos:** put the files in `catalogue/photos/` (JPG or PNG, portrait 4:5 works best, at least 1200 px wide).
2. **One new row in `catalogue/products.csv`** (open it in Excel or Google Sheets, keep the column names). Fill every column you know. `photos` takes filenames separated by `;`. Leave `status` as `draft` until you are sure.
3. **Check, then publish:** run `python build.py --check`. If a guard fails, the message names the SKU and the problem. When it passes, change `status` to `live`, commit and push. Nothing is live until launch day; after that the site rebuilds itself whenever `main` changes (see "Status and launch day").

**What happens to your photos.** `build.py` makes WebP copies at 400, 800 and 1200 px wide (never enlarged), writes a `srcset` so a phone downloads the small one, loads every image below the first screen lazily, and keeps every image written to `site/` under 300 KB (it lowers the quality step by step if a photo needs it). The originals stay in `catalogue/photos/` and are never published. A test fails the build if any image is over the cap.

What the guards stop, in plain words:

| Guard | Fails when |
| --- | --- |
| Margin | a live product's price is below 2.4 times its landed cost |
| Honest labelling | any name or description says "pashmina" and the product is not GI certified. Allowed: "pashmina blend" or "misto pashmina" on the same line, with `composition_pct` filled |
| Composition | the product is not GI certified and `composition_pct` says 100% pashmina, or mentions pashmina while no name, description or material says "pashmina blend" or "misto pashmina". Applies to drafts too |
| Completeness | a live product has no photo, a missing language, no price, no category or no tier |
| Photo format | a listed photo is not .jpg, .jpeg, .png or .webp, or cannot be opened (for example an iPhone HEIC photo renamed .jpg). Applies to drafts too. On iPhone: Settings, Camera, Formats, Most Compatible |
| Stripe link | a live or sold-out product's Stripe link does not start with `https://` |
| Sample safety | a `SAMPLE` SKU is anything but `draft` |
| GI reference | `gi_certified=true` without a real `gi_cert_ref` |

## Record a sale

Add one row to `ops/orders.csv` per piece sold:

```
date,sku,channel,price_paid_eur,landed_cost_eur,shipping_cost_eur,buyer_type,ad_campaign,ad_spend_attributed_eur
2026-12-03,ZL-0012,instagram,69,28,6,stranger,ig-reels,10
```

`buyer_type` is `warm` (someone you already knew) or `stranger`. If an ad campaign spent money but sold nothing yet, add a row with an empty `sku` and the spend: it is not counted as a unit, and the campaign shows **KILL**.

**No customer contact details.** Never put names, phone numbers, emails, addresses or Instagram handles in `orders.csv`. The report refuses the file with "Customer contact details never go in this repo. Keep them in WhatsApp." if a column is named like that (name, nome, phone, telefono, email, address, indirizzo, instagram, handle) or any cell holds an email address or 7 or more digits (so write order numbers with 6 digits at most).

## Run the weekly report

```bash
python ops/report.py                    # this week
python ops/report.py --date 2026-12-10  # the week containing that date
```

It prints units against the 50 target, this week and all-time gross margin, share of stranger buyers, cost per sale by ad campaign (**KILL** above EUR 15 per sale) and the Phase 2 gate table (50+ units, at least 40% gross margin, at least 30% stranger buyers, one successful pop-up). The pop-up is a manual flag in `ops/phase2_flags.toml`.

## Generate channel posts

```bash
python build.py --channels                  # live products only, into out/channels/<sku>/
python build.py --channels --include-draft  # also drafts, to review the copy before launch
```

Each product folder gets: `vinted.txt`, `subito.txt`, `instagram_it.txt`, `instagram_en.txt`, `video_script_it.txt`, `video_script_en.txt`, `whatsapp_status.txt`. Every file passes the honest-labelling lint before it is written, and nothing is written if any product fails. Vinted and Subito titles are kept to 50 characters on purpose (I did not verify their current limits).

### Italian voiceover (ElevenLabs)

- **Model:** start with **Multilingual v2** (`eleven_multilingual_v2`). ElevenLabs recommends it for quality and lists Italian. **Eleven v3** (`eleven_v3`) is newer, more expressive and costs more; test both on one script. Flash v2.5 is for low latency, not for polished voiceovers. I could not find an Italian-specific benchmark, so this is a recommendation from [ElevenLabs' model overview](https://elevenlabs.io/docs/overview/models) and their [help article on models](https://elevenlabs.io/docs/help-center/technical/what-models-do-you-offer-and-what-is-the-difference-between-them), not a measurement. The English voice is not decided yet; `video_script_en.txt` stays a separate file.
- **Length:** each script is sized for 20 to 30 seconds. The first line of every video file prints the word count and estimated duration.
- **Pronunciation:** `catalogue/pronunciation.csv` holds respellings for sozni, aari, kani, tilla, pashmina, Zoon e Luna, Srinagar (and Hissan for the founder voice). The Italian scripts use them directly. `build.py --channels` also writes `out/channels/pronunciation_it.pls`, an ElevenLabs pronunciation dictionary (W3C `.pls`, alias rules, which work with every model; matching is case sensitive so lower, Capitalised and UPPER variants are included). Upload it in ElevenLabs under pronunciation dictionaries, per the [ElevenLabs docs](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices.md). **I cannot hear audio.** The respellings are my best reading, so listen once and edit the CSV (for example, if "pashmìna" comes out as "pas-mina", try "pascimìna").
- **Who speaks:** the brand by default, or the founder with `voice = "founder"` in `site.toml`. Never an artisan, a customer or an invented person.
- **AI label:** every caption that goes with an AI-voiced video ends with `Voce generata con AI / AI-generated voice` (Instagram captions and WhatsApp Status). **When you post, switch on Instagram's AI label** (on the last screen before sharing a Reel, in Advanced settings, look for the option to label the content as made with AI; menu wording changes). [Meta's help page](https://help.instagram.com/761121959519495) says realistic AI voiceovers need that label and that Meta may add it itself if you do not. If you ever record a real voice, set `ai_voice = false`.

## Status and launch day

Status: not deployed. No Cloudflare project and no domain yet. Work branch: claude/gifted-babbage-g4esnz. Every session branches from it.

Launch (owner only): create main from the work branch, connect Cloudflare Pages with production branch main, then add a domain if wanted. Until main exists, nothing is live.

**For launch day: one-time setup in the Cloudflare dashboard (owner only, after `main` exists)**

1. Log in, open **Workers & Pages**, press **Create application**, choose the **Pages** tab, then **Connect to Git**.
2. Authorise the Cloudflare GitHub app. Choose **Only select repositories** and pick `hissansadiq/zoon-e-luna`. Private repos are supported.
3. **Project name:** `zoon-e-luna`. This sets the address `https://zoon-e-luna.pages.dev`. If the name is taken, pick another and set `base_url` in `site.toml` to the new address.
4. **Production branch:** `main`.
5. **Framework preset:** None.
6. **Build command:** `pip install -r requirements.txt "pytest>=8" && python -m pytest -q && python build.py`
7. **Build output directory:** `site`
8. Open **Environment variables** and add `PYTHON_VERSION` = `3.12` (the repo also has a `.python-version` file; Cloudflare reads both).
9. Press **Save and Deploy**. In the build log you should see `Guards OK`.

The build command runs the whole test suite before it builds, so a failing test or a failing guard stops the deploy and Cloudflare keeps serving the last good version.

Every other branch gets a private-looking preview address you can open to check a change.

**For launch day: make a failing guard block the merge (GitHub)**

`.github/workflows/ci.yml` runs the tests, the guards and a full build on every push and pull request. To make it required: GitHub, repo **Settings**, **Branches** (or **Rules**, **Rulesets**), add a rule for `main`, tick **Require a pull request before merging** and **Require status checks to pass**, and select **`tests-and-guards`**. Branch protection on private repos needs GitHub Pro or Team; on the free plan you cannot enforce it, but Cloudflare still refuses to deploy a failing build, so nothing bad goes live.

**For launch day or later: custom domain (do not buy one yet)**

1. Buy the domain wherever you like.
2. In the Pages project open **Custom domains**, press **Set up a domain**, enter it and follow the DNS instruction shown. If the domain's DNS is on Cloudflare it is automatic; otherwise add the CNAME record Cloudflare shows at your registrar.
3. Change `base_url` in `site.toml` to `https://yourdomain.it`, commit and push. This fixes the sitemap, canonical links and share images.

## Repo map

```
catalogue/products.csv        the single source of truth (6 SAMPLE rows, all draft)
catalogue/photos/             product photos (placeholders for samples)
catalogue/pronunciation.csv   Italian voice respellings
site.toml                     business details, WhatsApp number, analytics flag, price bands, video voice
build.py                      the one command: site, preview, check, channels
zel/                          the code (catalogue, guards, site, channels, images)
zel/templates, zel/static     page templates, CSS, the shop filter script
ops/orders.csv, ops/report.py sales log and weekly KPIs
tests/                        pytest suite
docs/                         brief, plan, screenshots
.claude/skills/hallmark/      the design skill used for the audit (from github.com/Nutlope/hallmark)
```

## Tests, screenshots, performance

### Tests

`python -m pytest` runs the whole suite (guards, site, channels, voice, ops, cost-leak). Each guard has a test that fails on a bad row and one that passes on a good row. Current result: 292 passed, 0 skipped.

### Screenshots

`docs/screenshots/` holds Home, Shop and a Product page, at iPhone size (390 px) and desktop size (1440 px), in Italian and English, plus a GI-certified product page, plus the Italian 375 px set (Home, Shop, GI product, pashmina guide). Regenerate them with `python tools/screenshots.py` (needs `pip install -r requirements-dev.txt`). They show the preview build, so every product is a clearly marked SAMPLE with a placeholder image.

### Lighthouse (mobile)

Lighthouse 12.8.2, mobile emulation with simulated slow 4G, run in a sandbox against a local copy of the preview build (placeholder photos, the preview's `noindex` removed so the SEO score means something). Treat the numbers as a floor check, not a promise: real phones and real photos will move them. Re-run on the live address after launch, once you have real photos.

| Page | Performance | Accessibility | Best practices | SEO | LCP | CLS |
| --- | --- | --- | --- | --- | --- | --- |
| Home (IT) | 100 | 100 | 100 | 100 | 1.2 s | 0 |
| Home (EN) | 100 | 100 | 100 | 100 | 1.2 s | 0 |
| Shop (IT) | 100 | 100 | 100 | 100 | 1.3 s | 0 |
| Shop (EN) | 100 | 100 | 100 | 100 | 1.2 s | 0 |
| Product (IT) | 100 | 100 | 100 | 100 | 1.1 s | 0 |
| GI product (IT) | 100 | 100 | 100 | 100 | 1.2 s | 0 |

### Hallmark audit

Hallmark's browser checks ran on Playwright's Chromium. Floor tier (contrast, focus rings, reduced motion, phone layout, invented facts, tracked-caps labels, eyebrows, colour tokens), no landing-page rules on text pages:

| Page | Floor failures |
| --- | --- |
| `/` | 0 |
| `/en/` | 0 |
| `/negozio/` | 0 |
| `/en/shop/` | 0 |
| `/prodotto/zl-sample-003/` | 0 |
| `/en/product/zl-sample-003/` | 0 |
| `/prodotto/zl-sample-005/` | 0 |
| `/en/product/zl-sample-005/` | 0 |
| `/la-nostra-storia/` | 0 (only rule 58, words per screen, which you asked me to skip on text pages) |
| `/en/our-story/` | 0 (only rule 58, words per screen, which you asked me to skip on text pages) |
| `/come-riconoscere-la-vera-pashmina/` | 0 (only rule 58, words per screen, which you asked me to skip on text pages) |
| `/en/how-to-tell-real-pashmina/` | 0 (only rule 58, words per screen, which you asked me to skip on text pages) |
| `/spedizioni-e-resi/` | 0 (only rule 58, words per screen, which you asked me to skip on text pages) |
| `/en/shipping-and-returns/` | 0 (only rule 58, words per screen, which you asked me to skip on text pages) |
| `/privacy-e-cookie/` | 0 (only rule 58, words per screen, which you asked me to skip on text pages) |
| `/en/privacy-and-cookies/` | 0 (only rule 58, words per screen, which you asked me to skip on text pages) |
| `/note-legali/` | 0 (only rule 58, words per screen, which you asked me to skip on text pages) |
| `/en/legal-notice/` | 0 (only rule 58, words per screen, which you asked me to skip on text pages) |
| `/contatti/` | 0 (only rule 58, words per screen, which you asked me to skip on text pages) |
| `/en/contact/` | 0 (only rule 58, words per screen, which you asked me to skip on text pages) |
| `/404.html` | 0 |

Accepted deviation: the italic "e" in the wordmark (it is the logo, not a heading). Left at lower tiers, on purpose: section heads at 32 px under the hero head (Reflex 78, waived in the CSS stamp), section gaps under 120 px and thin sections on the shop and product pages (Reflex 59 and 77, they are working pages, not landing pages), and no `:disabled` styling (no disabled control exists). Not followed because the design direction is yours: Hallmark's theme dealing, its "ask once" step, its scaffold imports, library photos, and its fresh-context reviewer. No library photo is used, so no credit is needed.

## Risks you should know

- **Fibre naming on labels.** EU textile law (Regulation 1007/2011) requires fibre composition on the label. How exactly "pashmina" may be named there is something to confirm with your commercialista or a labelling adviser. I did not decide it for you.
- **Legal pages are drafts.** Withdrawal rights text follows the EU directive and the Italian Consumer Code, but have it checked before launch.
- **Respellings and voice quality are untested by ear.**
- **`robots.txt` on `pages.dev`** will work after launch because the site sits at the root of its address. Keep it at the root of a domain, never in a subfolder.

## What I still need from you

1. Real product photos (portrait, 1200 px wide or more), and the rows for real products.
2. Real landed costs and prices (the margin guard needs both).
3. Your WhatsApp business number (`whatsapp.number` in `site.toml`).
4. Stripe Payment Links, one per product you want to sell by card.
5. P.IVA, legal name, registered address and customer email (`[business]` in `site.toml`), and the PEC if you have one.
6. GI certificate references from your supplier for any certified pashmina (the build refuses `gi_certified=true` without one).
7. Shipping costs, delivery times and carrier (`shipping-and-returns` pages show `[TO BE FILLED]` until you give them).
8. Final Italian copy review of every page, plus a legal check of shipping and returns, privacy and legal notice.
9. Your own founder story lines for the "Our story" page (I only used facts you gave me).
10. Instagram URL (optional, `instagram_url` in `site.toml`).
11. On launch day: create `main` from the work branch, connect Cloudflare Pages once (steps above) and, if you can, set the required status check.
12. Choose the ElevenLabs Italian voice and test the model; decide the English voice; listen to the respellings.
13. Confirm the technique wording in the video scripts ("finished with sozni embroidery", "woven in the kani technique") matches each real product.
14. Confirm your supplier details before any "direct" or "at the source" claim. For now the only such claim is the hero sentence; the footer tagline, the three promises and the story page make none.

## v2 ideas (not built)

Shopping cart, user accounts, a CMS, a payment backend, India checkout and GST handling, ad automation, AI image or video generation.
