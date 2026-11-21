# Zoon e Luna: code audit

Whole-repo audit (ponytail-audit), 21 November 2026, on commit `9990242` (branch `claude/keen-carson-c4ltxi`, same code as `claude/gifted-babbage-g4esnz` at `8a80190`). Report only: no code was changed.

**Status, 21 November 2026:** items 1, 2, 3, 6, 7 and 8 are fixed in `7ce47a8` (merged into `claude/gifted-babbage-g4esnz`); the line numbers below refer to the code before that fix. Still open:

- "100 per cent" wording: the item 1 check catches "100% pashmina" and its spacing variants, not wordings like "100 per cent pashmina".
- Truncated JPEG: the item 7 guard reads only the file header, so a truncated JPEG can pass it and still crash the build.
- cp1252 in `catalogue/pronunciation.csv` and `ops/orders.csv`: the item 8 fix covers `products.csv` only; the other two still crash on a Windows-1252 file.
- Item 9: not done.

Items 4, 5, 10, 11 and 12 are unchanged.

**What this repo does:** One CSV of products feeds a static bilingual shop website, ready-to-paste social and marketplace posts, and a weekly sales report. Build-time guards stop a build that breaks the brand rules (margin, honest labelling, completeness, samples).

**Load assumed:** one person runs `build.py`, Cloudflare rebuilds on every push, visitors get plain HTML; tens of products, not thousands. There is no server, so there are no concurrency risks.

**How it was checked:** items 1 to 9 were reproduced with throwaway catalogues and photos in a scratch folder outside the repo, run through `build.py` (`--check`, the site build and `--channels`). Items 10 to 12 were read from the code. Line numbers refer to commit `9990242`.

## Must fix

1. **An uncertified product can say "100% pashmina" on the site** (`zel/guards.py:21`, `zel/guards.py:58`; printed by `zel/site.py:174`) **Fixed in `7ce47a8`.**
   - **What this is:** Before every build, the honest-labelling guard reads the name, description, material and care text.
   - **Problem:** It never reads `composition_pct`. A live, uncertified stole with material "fine wool" and composition "100% pashmina" passes `build.py --check`, and its page prints «Composizione: 100% pashmina». The post generator checks the same row and refuses it, so the two places disagree.
   - **Fix:** In `check_honest_labelling`, add two rules for uncertified products whose `composition_pct` mentions pashmina. First, a composition that says 100% pashmina (`100% pashmina`, `100 % Pashmina`, `Pashmina 100%`) always fails. Second, any other mention of pashmina needs a blend phrase («pashmina blend» or «misto pashmina») in the name, description or material. Each violation names `composition_pct` and quotes its value. Add a passing and a failing test, plus a `--check` CLI test.
   - **Correction to the first version of this audit:** the first version proposed linting `f"{material} ({composition_pct})"` as one line, the way the post generator does. Do not do that. It flips `tests/test_guards.py::test_blend_phrase_with_composition_passes_in_english_and_italian`, whose fixture has material "fine wool" and declares the blend only in its name. The two rules above keep every existing test passing.
   - **If we skip it:** The site can publish the exact claim the brand exists to avoid, with EU labelling risk.
   - **Reproduce:** a live row with `material=fine wool`, `composition_pct=100% pashmina`, `gi_certified=false`: `build.py --check` prints "Guards OK".

2. **Two SKUs that differ only in capitals share one page** (`zel/catalogue.py:174-178`) **Fixed in `7ce47a8`.**
   - **What this is:** The CSV loader rejects duplicate SKUs.
   - **Problem:** It compares SKUs as typed, but page addresses use the lowercase SKU (`Product.slug`). "ZL-007" and "zl-007" both load, the second page overwrites the first, and both shop cards open the second product.
   - **Fix:** Track duplicates by `product.slug` instead of `product.sku`, and keep the word "duplicate" in the message (`tests/test_catalogue.py::test_duplicate_sku_rejected` matches it). Name both lines. Add a test.
   - **If we skip it:** A customer taps one product and orders another, at a different price.
   - **Reproduce:** rows "ZL-007" (Stola A, €69) and "zl-007" (Stola B, €99): the build succeeds, `/prodotto/zl-007/` shows Stola B, and two cards link to it.

3. **A Stripe link pasted without "https://" becomes a dead button** (`zel/site.py:195`; no guard checks it) **Fixed in `7ce47a8`.**
   - **What this is:** The "Pay by card" button uses `stripe_payment_link` exactly as typed in the CSV.
   - **Problem:** `buy.stripe.com/test_abc` is written as `href="buy.stripe.com/test_abc"`, an address on our own site, so the button opens a 404 page. Guards and tests pass.
   - **Fix:** A guard for published products (`live`, `sold_out`): the link is empty or starts with `https://` (any letter case). Its own guard name, so `test_check_catalogue_collects_all_violations` keeps its exact set. Add a passing and a failing test.
   - **If we skip it:** Card payment fails at the moment the buyer is ready to pay.

## Should fix

4. **Post generation crashes on a draft with no price** (`zel/channels.py:233, 243, 293, 314, 500`)
   - **What this is:** `build.py --channels --include-draft` writes posts for drafts too.
   - **Problem:** Five places format `price_eur` without checking it exists. One unfinished draft stops the whole run with `AttributeError: 'NoneType' object has no attribute 'quantize'` and a traceback.
   - **Fix:** In `write_channels`, skip drafts with no price and print their SKUs. Live products always have a price (the completeness guard requires it).
   - **If we skip it:** No posts can be previewed while any draft is unfinished.

5. **Old posts stay after a product sells** (`zel/channels.py:556-571`)
   - **What this is:** The generator writes into `out/channels/<sku>/`.
   - **Problem:** It never deletes anything. After a product goes `sold_out`, its folder still holds posts saying «Scrivici su WhatsApp per ordinare». The same happens to `etsy.txt` after Etsy is switched off.
   - **Fix:** Before writing, delete the `.txt` files in SKU folders that this run does not write (only inside the output folder). About five lines.
   - **If we skip it:** A sold piece gets posted again from a stale file.
   - **Reproduce:** run `--channels` with a live row, set it to `sold_out`, run again: "Wrote 0 files", and the old folder is still there.

6. **A transparent PNG gets a black background** (`zel/images.py:47`) **Fixed in `7ce47a8`.**
   - **What this is:** Every photo is converted to plain RGB before resizing.
   - **Problem:** `convert("RGB")` turns transparent pixels black. A cut-out PNG (the iPhone "lift subject" feature makes these) shows the piece on black. The README says PNG is allowed.
   - **Fix:** When the image has an alpha band or palette transparency, composite it onto the paper colour (`OFFWHITE`, the site background) before converting. Three lines. Test RGBA and palette PNGs, plus an opaque dark photo as the negative control.
   - **If we skip it:** Product photos on black boxes in the shop.
   - **Reproduce:** a 1200x1500 RGBA PNG with transparent corners: the corner pixel of the built `-400.webp` is (0, 0, 0).

7. **An iPhone HEIC photo passes the guards, then crashes the build** (`zel/guards.py:98`, `zel/images.py:47`) **Fixed in `7ce47a8`.**
   - **What this is:** The completeness guard only checks that each photo file exists, and only for published products.
   - **Problem:** iPhones save HEIC by default. The guard says OK, then Pillow can't open the file and the build dies with `PIL.UnidentifiedImageError` and a traceback. On Cloudflare the deploy fails with that log. The preview build processes draft photos too, so a draft can crash it the same way.
   - **Fix:** A guard for every row, drafts included: each listed photo is .jpg, .jpeg, .png or .webp, and, if the file exists, opens with Pillow. The message says how to switch the iPhone to JPG (Settings, Camera, Formats, Most Compatible). Use its own guard name. A missing file stays completeness's job.
   - **If we skip it:** A confusing failure on the most likely first real photo.

8. **A CSV saved by Excel on Windows crashes the build** (`zel/catalogue.py:164`, `build.py:46`) **Fixed in `7ce47a8`.**
   - **What this is:** The loader reads `products.csv` as UTF-8.
   - **Problem:** Excel's "CSV (comma delimited)" saves in Windows-1252. Any accented letter gives `UnicodeDecodeError` and a traceback instead of the "BUILD FAILED" line, because `build.py` only catches `CatalogueError`, `ConfigError` and `FileNotFoundError`.
   - **Fix:** Catch `UnicodeDecodeError` in `load_products` and raise `CatalogueError` saying to save as "CSV UTF-8". Two lines. The same pattern applies to `catalogue/pronunciation.csv` and `ops/orders.csv` if wanted.
   - **If we skip it:** The likeliest first editing mistake produces a wall of Python.

9. **"Is the certificate number real?" is written three times, and one copy is weaker** (`zel/guards.py:116`, `zel/channels.py:73`, `zel/site.py:180`)
   - **What this is:** Three places decide whether `gi_cert_ref` holds a real number or a placeholder.
   - **Problem:** The site's copy only catches "[TO BE FILLED]" with brackets. With "To be filled" the preview page prints «Riferimento del certificato: To be filled» while the posts hide it. Published rows are still blocked by the guard.
   - **Fix:** One `real_cert_ref(p)` in `guards.py`, used by `check_gi_reference`, the site and the channels; delete the other two copies.
   - **If we skip it:** The next change to this honesty rule lands in one copy only.

10. **A report for a past week counts sales from later weeks** (`ops/report.py:144, 162`)
    - **What this is:** `--date` asks for the report of the week containing that date.
    - **Problem:** Units vs target, all-time margin, stranger share and cost per campaign use every row, including later ones. A report for 20 November run in January includes January sales.
    - **Fix:** Add `and o.day <= end` to the sales filter and to the campaign rows. Two lines and a test.
    - **If we skip it:** Old reports and the Phase 2 gate decisions use the wrong numbers.

## Nice to have

11. **Christmas hashtags all year** (`zel/channels.py:186, 258, 267`)
    - **What this is:** Every post gets a fixed hashtag list.
    - **Problem:** `#regalodinatale`, `#christmasgift` and the Etsy tag "christmas gift" are always included, so a post made in March still says Christmas.
    - **Fix:** Delete the three entries after 24 December.
    - **If we skip it:** Posts look stale for eleven months.

12. **Small leftovers and copies**
    - **What this is:** Code nobody needs.
    - **Problem:**
      - `PLACEHOLDER` is defined in three modules (`zel/config.py:9`, `zel/guards.py:15`, `zel/site.py:22`).
      - `guards._is_published` repeats `Product.is_published`.
      - `zel/guards.py:116` checks for the placeholder twice.
      - The CI workflow runs the guards a second time after `build.py` already did (`.github/workflows/ci.yml:22-23`).
      - Nine UI strings are never used in either language, `.card-note` CSS is unused, and `.hero-inner` padding is set twice (see `docs/design-review.md`, Z29).
    - **Fix:** Import `PLACEHOLDER` from `guards`, use `p.is_published`, and delete the rest.
    - **If we skip it:** More lines to read; nothing breaks.

Left out, 3 smaller ones:

- `fmt_inr` drops decimals instead of rounding them.
- A photo shrunk to fit the 300 KB cap keeps its "1200w" label in `srcset`.
- Photo file names whose capital letters don't match pass on Mac and Windows but fail on Cloudflare (it fails loudly, so nothing breaks silently).

**Not a finding:** the ops report flags KILL for any campaign spend with zero sales. That is a decision encoded in `tests/test_ops_report.py::test_spend_without_any_sale_is_a_kill`.

---

**Verdict:** Fix 1 first (the honesty hole), then 2 and 3 (money paths). Each is a few lines plus tests.

**Lean:** -17 lines, -0 dependencies possible (Jinja2 and Pillow are both needed).

**Not checked:**

- Test bodies outside these code paths.
- The copy in the README and the content pages.
- `tools/screenshots.py` and `tools/make_placeholders.py`.
- `.claude/skills/hallmark/` (third-party, excluded).
- A real Cloudflare build and a GitHub Actions run (neither can run here).
- Mac and Windows file-system behaviour.
- `shop.js` in browsers other than Chromium.

**Confidence:** high. Items 1 to 9 fail on a real input that was run; items 10 to 12 are plain from the code.
