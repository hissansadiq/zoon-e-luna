# Zoon e Luna: art direction review

'Public build' in this report means python build.py run locally. The site has never been deployed.

Branch `claude/keen-carson-c4ltxi`, cut from `claude/gifted-babbage-g4esnz` at commit `8a80190` (the latest code commit; there is no `main` on the remote). Review only: no code, template, CSS, test or setting was changed. Date: 21 November 2026.

**How it was judged.** Both builds were made and served locally: the preview build (`build.py --preview`, the six SAMPLE products included) and the public build (`build.py`, what a visitor sees today: no products). Playwright captured 13 page types in Italian and English at 375 px and 1440 px, full page (1x) and first screen only (375x812 and 1440x900, 2x): 116 captures in [`docs/design-review/`](design-review/), named `<page>-<lang>-<width>-<fold|full>.png`, plus `public-*` for the public build. I looked at every page in at least one language and width, and at both languages for home, shop and the GI product page. Then I read `zel/static/css/site.css`, the templates, `zel/i18n.py`, `zel/site.py`, `zel/images.py` and the tests to find each cause. Contrast ratios were computed with the WCAG formula, tap targets and focus were measured in the browser, horizontal scroll was checked at 320 and 375 px on every page (none found).

**Direction mock.** To check that the proposal works and does not trip a Hallmark Floor gate, I injected the proposed CSS and fonts into the served preview with Playwright (nothing written to the repo). Five captures are in [`docs/design-review/direction-mock/`](design-review/direction-mock/). They show type, colour, buttons and spacing only: the layout changes (hero photo, menu, product block) are not in the mock.

**Limits, stated plainly.**

- **I could not browse.** This container's network policy refused every reference house I tried (Loro Piana, Brunello Cucinelli, Johnstons of Elgin, Fortuny, Kashmir Loom, Hermès, Begg x Co), both in a real browser and through a page fetcher. The UXKIN design-system library also failed to connect. Every point about how luxury houses behave is a **general principle from experience**, not something observed this week. If you want it grounded, allow those hosts in the environment's network settings and re-run section 2.
- The captures were rendered on Linux, so headings fall back to Liberation Serif (a Times clone) and body text to Inter. An iPhone shows Iowan Old Style and San Francisco, an Android phone shows Noto Serif and Roboto, Windows shows Palatino Linotype and Segoe UI. That spread is itself finding Z02.
- Photos are placeholders (a moon on night blue) and were not judged. No sold-out sample exists, so that state was judged from the template.
- **An earlier review exists** on branch `claude/zoon-e-luna-design-audit-hdqzbp` (11 November, never merged). I took my captures and formed my view before reading its verdict and finding list. We agree on the big three. Where I differ, and what is new here, is listed in the appendix.

Confidence tags: findings are [Certain] (seen in a capture or in the code) unless tagged. [Likely] is a strong inference, [Guessing] is taste.

---

## 1. Verdict

1. No. Today it reads as a careful, honest, well-built template with a moon theme, not as an established house. [Certain]
2. The first three seconds go to decoration: a night gradient, a 26rem clip-art crescent, CSS dot stars and two pill buttons, with no cloth, and on the public site, three highlighted «[TO BE FILLED]» in every footer.
3. Change one: let the craft lead. Hero becomes a real photograph from `catalogue/photos/` (type-only on paper until one exists), products come straight after it, and the moon shrinks back into the wordmark.
4. Change two: give the brand one typographic voice. Self-host EB Garamond for headings at regular weight, so the house looks the same on an Indian Android phone as on the founder's iPhone.
5. Change three: take saffron and the pill shape out of the interface. Ink rectangles for actions, hairlines for structure, saffron only as the thread of the crescent; the GI label becomes a quiet, legible credential block on the product page.

---

## 2. Design direction

**Target feeling.** A small atelier's catalogue, printed on warm paper: one photograph of cloth at a generous size, a name set in a calm Renaissance serif, a price that does not raise its voice, and a label that tells you exactly what the fibre is and where it comes from. Night blue is the ink of the catalogue, not a sky. The moon lives in the name and in one small crescent beside the wordmark, never as an illustration. Nothing glows, lifts, bounces or asks. Honesty is shown the way a good garment label shows it: composition, origin, certificate, in plain type between hairlines. That is the house's edge, so it is designed as a credential, not printed as a disclaimer.

General principles from established textile and craft houses (not verified this session, see Limits): photography carries the first screen and most of every page; one or two typefaces used with discipline, usually a serif for names and a quiet sans for everything functional; a palette that is mostly paper and ink with an accent so rare you notice it; prices in the body face, small, never bold, never struck through; square corners, hairlines, generous margins; navigation reduced to a few words; motion limited to fades; copy short, declarative, no exclamation marks, no urgency.

### Palette (refinement of the owner's system, light theme)

The owner's night blue, saffron and off-white stay. The base paper and ink values are already right; what is wrong is how loudly saffron and the second-level tints are used. So: keep `#faf6ee` and `#151a3a`, delete eleven tokens, deepen saffron and demote it from fill to thread.

| Token | Value | Role | Contrast | Reason |
| --- | --- | --- | --- | --- |
| `--color-paper` | `#faf6ee` | page background | n/a | Kept. Warm enough to feel like paper, neutral enough for cloth colours. |
| `--color-surface` | `#efe9de` | image wells, the GI block | ink on it 14.01:1 | Replaces `--color-paper-2` (`#f2ebdc`), which was used for alternating section bands. One quiet step, never a band. |
| `--color-ink` | `#151a3a` | all text, primary button fill, footer band, focus ring on paper, 1px control borders | 15.70:1 on paper | Kept. Night blue as ink: near black with a blue soul. Replaces `--color-indigo`, `--color-night-1`, `--color-night-2`. |
| `--color-ink-hover` | `#262d5c` | primary button hover | paper text on it 12.08:1 | One hover shade, colour change only. |
| `--color-muted` | `#565b78` | secondary text, spec labels, notes | 6.16:1 on paper, 5.49:1 on surface | Kept. |
| `--color-line` | `#e0d6c0` | hairlines between rows and sections | 1.34:1 (decorative, never the only cue) | Kept. Hairlines instead of boxes and bands. |
| `--color-thread` | `#c98b2b` | the wordmark crescent, the favicon crescent, the focus ring on the ink footer | 5.81:1 on ink; 2.70:1 on paper (marks only, never text on paper) | Saffron as a thread: deeper and less yellow than `#e8a317`, reads as gilt rather than as a delivery-app button. |
| `--color-on-ink` | `#faf6ee` | text on the footer | 15.70:1 | Same value as paper, named for its role. |
| `--color-on-ink-muted` | `#b9b6d0` | secondary text on the footer | 8.60:1 | Kept (was `--color-on-night-muted`). |
| `--color-flag` | `#e8a317` | preview-only marks: the preview banner and the SAMPLE flag | ink on it 7.80:1 | Stays loud on purpose: a sample must never be missed. Never on the public site. |
| `--color-placeholder` | `#f6d98f` | `mark.placeholder` («[TO BE FILLED]») | ink on it 12.28:1 | Stays visible on purpose (CLAUDE.md rule). The fix is to fill the values, not to hide them. |

Deleted: `--color-indigo`, `--color-night-1`, `--color-night-2`, `--color-saffron`, `--color-saffron-hover`, `--color-saffron-soft` (renamed placeholder), `--color-saffron-wash`, `--color-saffron-ink` (no text accent remains), `--color-on-night-soft`, `--color-twinkle`, `--color-line-night`, `--color-wash-night`, `--color-paper-2`. From 22 colour tokens to 11.

**One alternative, if the founder wants to leave the night theme entirely** [Guessing]: "Chinar and walnut". Paper `#f6f1e8`, ink `#2a211c` (walnut, 14.01:1), muted `#6a5f55` (5.52:1), accent `#9b3b22` (chinar leaf, 6.14:1 on paper, usable for links), line `#ddd2c2`. Reason: it ties the house to two Kashmiri materials (the chinar tree, walnut-wood carving) and sits warmer behind wool. Cost: it drops the moon and night identity the founder chose and the name explains. I recommend the refinement, not this.

**The moon.** It helps as meaning and cheapens as decoration. Keep: the crescent glyph in the wordmark (thread colour), the favicon, the line «Zoon in kashmiri, luna in italiano». Remove: the 26rem hero crescent, the six CSS dot stars, the gradient, and the large crescent drawing in the share image. The placeholder images also use a moon, which is fine because they are placeholders.

### Type system

| Role | Face | Size (phone to desktop) | Weight | Line height | Tracking |
| --- | --- | --- | --- | --- | --- |
| Hero head | EB Garamond | `clamp(2.75rem, 9vw, 5rem)` | 400 | 1.02 | -0.02em |
| Page h1, product name | EB Garamond | `clamp(2.1rem, 6vw, 3rem)` | 400 | 1.08 | -0.015em |
| Section h2 | EB Garamond | `clamp(1.6rem, 3.5vw, 2rem)` | 400 | 1.15 | 0 |
| h3, card name, wordmark | EB Garamond | 1.25rem (card name 1.125rem, wordmark 1.55rem) | 500 | 1.3 | 0 |
| Body | Hanken Grotesk | 1.0625rem to 1.125rem | 400 | 1.65 | 0 |
| Small (notes, crumbs, INR line) | Hanken Grotesk | 0.9375rem | 400 | 1.55 | 0 |
| Label (nav, buttons, filters, GI tag, spec labels, footer heads) | Hanken Grotesk | 0.875rem to 1rem | 500 | 1.4 | 0, sentence case |
| Price | Hanken Grotesk, `tabular-nums` | 1.25rem product, 1rem card | 400 | 1.3 | 0 |

The section h2 stays at about 32 px, which keeps the existing Hallmark waiver for Reflex 78. Labels are sentence case and untracked: Hallmark Floor gate 67 bans uppercase or letter-spaced labels, nav links, chips and buttons at 15 px or under, and gate 63 bans middle-dot strings. I first tried tracked capitals in the mock, found the conflict and removed them.

**Files** (self-hosted in `zel/static/fonts/`, from `@fontsource/eb-garamond` 5.3.0 and `@fontsource/hanken-grotesk` 5.3.0, both SIL OFL 1.1, latin subset; ship each family's `OFL.txt` next to the files):

| File | Bytes |
| --- | --- |
| `eb-garamond-latin-400-normal.woff2` | 23,820 |
| `eb-garamond-latin-400-italic.woff2` (the italic «e» of the wordmark, `<em>` in text) | 25,388 |
| `eb-garamond-latin-500-normal.woff2` (wordmark, h3, card names) | 25,264 |
| `hanken-grotesk-latin-400-normal.woff2` | 13,460 |
| `hanken-grotesk-latin-500-normal.woff2` | 13,796 |
| **Total** | **101,728 (99.3 KiB)**, inside the 150 KB budget |

Why these. EB Garamond is a Renaissance book face whose roman descends from the Venetian types cut for Aldus Manutius: classical, calm, Italian in its roots, and listed by Hallmark as a roman display serif (it is neither "banned as default" nor "saturated", unlike Playfair Display and Cormorant Garamond, which I avoided because they are now the default "luxury" pairing). Hanken Grotesk is a quiet grotesque that replaces system-ui, which Hallmark lists as an unchosen default and which renders as Roboto on Android. Checked glyphs: «», €, à è é ì ò ù, â (papier-mâché), ’ and × are in both subsets. **₹ is in neither**: the rupee sign falls back per glyph to the system sans, which is acceptable; keep the system stack at the end of `--font-body`. EB Garamond's default figures are old style, so prices stay in Hanken.

Loading: `font-display: swap`; preload only `eb-garamond-latin-400-normal.woff2` (the hero head is the largest text on the first screen); metric-matched fallbacks so the swap does not move the page. Values computed from the font files against Times New Roman and Arial (Liberation clones):

```css
@font-face { font-family: "EB Garamond Fallback"; src: local("Times New Roman"), local("Liberation Serif"), local("Noto Serif"), local("Georgia");
  size-adjust: 94.6%; ascent-override: 106.5%; descent-override: 31.5%; line-gap-override: 0%; }
@font-face { font-family: "Hanken Grotesk Fallback"; src: local("Arial"), local("Liberation Sans"), local("Roboto"), local("Helvetica");
  size-adjust: 101.7%; ascent-override: 98.3%; descent-override: 29.8%; line-gap-override: 0%; }
```

If Lighthouse mobile performance drops under 95 after the change, drop Hanken first (keep system-ui body, save 27 KB) before touching the serif.

### Spacing, shape, depth

- Spacing scale: keep the existing tokens (`--space-3xs` 0.125rem to `--space-4xl` 9rem). Hallmark Floor gate 24a requires every padding, margin and gap to use them.
- Section rhythm by importance, not one value: 2.5rem between hero and the first product row on phones; 4rem between related sections; 6rem on desktop; 9rem only above the footer on desktop.
- Content width 72rem (unchanged); text measure 36rem (about 65 characters at 18 px); product info column max 30rem.
- Radius: 0 everywhere (images, buttons, filters, tags, blockquote). Shadows: none. Borders: 1px only; ink for controls, `--color-line` for structure.

### Motion

- No transform on hover or press. Colour, background and underline transitions only, 200 ms, ease out, properties listed (never `transition: all`).
- No reveal on scroll, no parallax, no autoplay. The phone menu opens instantly.
- Focus ring appears instantly, 3px, offset 3px.
- `prefers-reduced-motion: reduce`: no transitions, `scroll-behavior: auto`.

---

## 3. Findings, sorted by impact

Lens letters: A AI-built tells, B luxury signals, C colour, D typography, E photography, F product page, copy and trust, G mobile and accessibility, H engineering. TODO FOUNDER means the fix needs facts, wording or a choice only the founder can supply; Sonnet must not invent it.

| ID | Pages | Lens | Skill that found it | What is wrong | Why it hurts the luxury feeling | Fix | Effort | Severity |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Z01 | Home, both languages, both builds | A, B, G | web-review, design-critique | First screen: a 170deg night gradient, a 26rem saffron crescent, six CSS dot stars, a headline, one sentence and two pill buttons of equal weight. No cloth. On a phone the crescent is cropped at the right edge and the hero fills the screen. [home-it-375-fold](design-review/home-it-375-fold.png), [home-it-1440-fold](design-review/home-it-1440-fold.png), [public-home-it-375-fold](design-review/public-home-it-375-fold.png) | This is the most recognisable generated layout there is, and the crescent illustrates the name instead of showing the craft. The Instagram visitor's three seconds go to decoration. | Delete gradient, stars and `.hero-moon`. Paper background, hero head in EB Garamond 400, keep `<p class="lead">` verbatim (tested), one primary ink button plus the guide as a text link. Height `auto`, not `100svh`, so the first product row starts on the first phone screen. Add an optional `[home] hero_photo` in `site.toml` naming a file in `catalogue/photos/`, processed by the existing pipeline: 4:5 above the head on phones, right column on desktop, `fetchpriority="high"`. Choosing the photo is TODO FOUNDER. See [direction-mock/home-375-fold](design-review/direction-mock/home-375-fold.png). | M | critical |
| Z02 | All | D | web-design-system | Headings use a system serif stack at weight 600: bold Iowan Old Style on iPhone, bold Palatino Linotype on Windows, bold Noto Serif on Android (most Indian visitors [Likely]), Liberation Serif in these captures. The wordmark changes face with them. Body is system-ui. [product-gi-it-1440-fold](design-review/product-gi-it-1440-fold.png), [guide-it-375-full](design-review/guide-it-375-full.png) | A house is recognised by its type before its logo; this one changes face on every device, and a bold book serif over a system sans is the default look of a generated page. | Self-host the five woff2 files in section 2 (99.3 KiB), headings 400, wordmark 500 with the italic «e» at 400 in ink (not muted grey), body and labels in Hanken Grotesk, preload the 400 roman, metric fallbacks. Add a test that every web font is local and the total stays at or under 150 KB, with a negative control. | M | critical |
| Z03 | Public site: every page footer, Contact, Home | B, F | web-review | Every footer shows three highlighted «[TO BE FILLED]» (P.IVA, Indirizzo, Email), Contact shows a fourth. On the public home the hero button «Scopri la collezione» leads to an empty shop that says «La collezione arriva presto», which repeats the WhatsApp pill already under the same text on home. [public-home-it-1440-full](design-review/public-home-it-1440-full.png), [public-shop-it-375-full](design-review/public-shop-it-375-full.png), [contact-it-375-full](design-review/contact-it-375-full.png) | Missing legal details on every page are the strongest "not established" signal a shop can send, and the first click of the first visitor lands on nothing. | TODO FOUNDER: fill `legal_name`, `vat_number`, `address`, `email` in `site.toml` (the rule that keeps placeholders visible is right; do not hide them). Code part: when no product is published, the hero's primary action becomes the WhatsApp contact (existing `contact_wa` string, `data-order="whatsapp-general"`), and the coming-soon block keeps its text without a second button. | S plus founder | critical |
| Z04 | All | C, A | web-design-system | Saffron `#e8a317` does nine jobs: primary button fill, the WhatsApp order button, GI badge fill and border, active nav underline, footer headings, the crescent, the placeholder highlight, the preview banner, the SAMPLE flags. [home-it-1440-full](design-review/home-it-1440-full.png), [product-gi-it-375-full](design-review/product-gi-it-375-full.png) | An accent used nine times is a theme colour. Marigold pills read as sale stickers and will fight the colours of real embroidery. | Apply the palette in section 2: saffron becomes `--color-thread #c98b2b` and appears only in the crescent and the focus ring on the footer. Buttons ink. Footer headings `--color-on-ink-muted`. Preview flags and `mark.placeholder` keep their loud colours on purpose. | S | high |
| Z05 | All | A, B | web-review | Every control is a pill: `.btn` radius 999px, ten filter chips, the circular language switch, the GI badge. Borders 1.5 to 2px, labels 600 to 700. [shop-it-375-fold](design-review/shop-it-375-fold.png), [home-it-375-fold](design-review/home-it-375-fold.png) | Heavy pills are the house style of app UI kits; they make a craft shop feel like a booking app. | Radius 0. Primary button: ink fill, paper text, Hanken 500 1rem, sentence case, min height 3rem. Secondary: 1px ink border. Language switch: plain text «EN» / «IT» with a 44px tap area, no circle. Filters: text toggles with a 1px ink underline when pressed (keep `aria-pressed`). See [direction-mock/shop-375-fold](design-review/direction-mock/shop-375-fold.png). | S | high |
| Z06 | All, phone | G, A | web-review, accessibility-review | The phone header takes two rows (about 104px, plus the preview banner): wordmark and a circled «EN», then a sideways-scrolling nav cut mid-word («Spedizion») with «Contatti» off screen and no hint that it scrolls. [home-it-375-fold](design-review/home-it-375-fold.png), [direction-mock/home-375-fold](design-review/direction-mock/home-375-fold.png) | Half a word in the header reads as unfinished, and the header eats the first screen. | Under 56rem: one row, wordmark left, «Menu» and the language link right. «Menu» is a native `<details>`/`<summary>` (keyboard and screen-reader friendly) opening the five links stacked at 44px each. Render it `open` and close it on phones with a one-line inline script placed right after it (no flash, no layout shift; without JS the list simply shows, as today). From 56rem the summary is hidden and the links sit inline. New UI key `menu` in both languages. | M | high |
| Z07 | Product, GI product | F, B | design-critique, copy-diagnose | Order today: name, SAMPLE flag, saffron pill «Pashmina certificata GI», a detached grey «GI: Indicazione Geografica rilasciata in India», price in a large serif, «Prezzo per l’India: ₹17,000 (indicativo, senza pagamento online dedicato)», description, a full-width saffron pill, then «Dettagli» opening with «Categoria: Stole». Composition is third, origin seventh, the certificate reference (when real) comes after origin, and the page never links to the guide. [product-gi-it-375-full](design-review/product-gi-it-375-full.png), [product-gi-it-1440-full](design-review/product-gi-it-1440-full.png) | The certification looks like a promo sticker and its explanation like a footnote. The facts that justify EUR 189 (fibre, origin, certificate) are buried in a generic table. | New order: name; one small line with the composition («100% pashmina», translated through `[terms]`); price (Hanken 400, 1.25rem) with the INR line under it in small muted type; for certified pieces a GI block on `--color-surface` between hairlines holding the badge text verbatim, the `gi_explain` sentence verbatim, the certificate reference when real, and a text link to «Come riconoscere la vera pashmina»; description; order button (ink) and card button; order note and the trust line (Z16); then «Dettagli» with Composizione, Materiale, Origine, Lavorazione, Misure, Peso, Cura e lavaggio. Drop the Categoria row (the breadcrumb says it). No middle dots (Hallmark gate 63). | M | high |
| Z08 | Home | A, B | web-review | Sections run hero, promises, products on a beige band, story and guide, night footer: alternating tints, the same padding everywhere, and the first product about 1,450px down on a phone. Six featured cards in a four-column grid leave an orphan row of two on desktop. [home-it-375-full](design-review/home-it-375-full.png), [home-it-1440-full](design-review/home-it-1440-full.png) | Identical sections in alternating tints read as a page assembled from blocks; the products, which are the proof, come third. | Order: hero, products (no band), promises, story and guide. Delete `.section-warm`. Grid: two columns under 36rem, three from 36rem, and drop the four-column step at 56rem (bigger photographs, and six featured pieces make two full rows). Spacing by importance (section 2). | S | high |
| Z09 | Home | A | web-review | «Le nostre tre promesse»: three columns, each a big saffron numeral, a bold serif heading and two grey lines. The English heading says «Three simple promises». [home-it-1440-full](design-review/home-it-1440-full.png) | The numbered three-feature row is a generated-page signature; the numerals add nothing a list does not. | Keep the three sentences verbatim. Set them as one hairline list without numerals, h3 in EB Garamond 500, text in ink not grey. Align the headings: «Tre promesse» / «Three promises». | S | high |
| Z10 | Shop, phone | G, B | web-review | The first screen is the title, a four-line intro and three groups of pill filters (nine values plus three «Tutti»). No product is visible. Restyled as text in the mock, the first card row only just appears. [shop-it-375-fold](design-review/shop-it-375-fold.png), [direction-mock/shop-375-fold](design-review/direction-mock/shop-375-fold.png) | For a shop of six to twenty pieces, the visitor meets a control panel before the cloth. | Restyle filters as in Z05 (text toggles, labels in Hanken 500 sentence case). Cut the intro to its first sentence, «Per ogni pezzo trovi misure, composizione, cura e lavaggio.» (the ordering sentence is on every product page). Keep every `data-filter`, `data-value`, `aria-pressed`, the card `data-band data-category data-gi` order and the band labels: `test_shop_cards_carry_filter_data` reads them. | S | high |
| Z11 | Story, Guide, Shipping, Privacy, Legal, Contact, 404, desktop | H, D | ponytail-audit | The h1 sits on the wide wrap edge while the text column is centred, so text pages have two left edges about 224px apart at 1440. Lines run about 78 characters. Cause: `.wrap.prose` overrides `max-width` with 44rem and keeps `margin: 0 auto`. [story-it-1440-full](design-review/story-it-1440-full.png), [notfound-it-1440-fold](design-review/notfound-it-1440-fold.png) | Two competing axes look accidental; long lines tire the eye. | `.wrap.prose { max-width: var(--wide); } .prose > * { max-width: 36rem; }`, so heading and text share one edge and lines fall to about 65 characters. | S | medium |
| Z12 | Product with one photo, phone | E, H | ponytail-audit | `.shot` is `flex: 0 0 88%`, so a single photo leaves a 12% empty strip on the right. [product-onephoto-it-375-fold](design-review/product-onephoto-it-375-fold.png) | Most first products will have one photo; the gap looks like a bug. | `.shot:only-child { flex-basis: 100%; }`. | S | medium |
| Z13 | All | G | accessibility-review | The current page in the nav is shown only by a 2px saffron underline at 2.01:1 on paper (WCAG 1.4.11 asks 3:1 for a state cue). [shop-it-1440-fold](design-review/shop-it-1440-fold.png) | Fails a contrast check that the Floor requires. | 1px ink underline (15.70:1) for `aria-current="page"` and hover. | S | medium |
| Z14 | Home, Shop | B | design-critique | On cards the price is bold sans and heavier than the serif name; on phones the GI pill wraps to two lines («Pashmina / certificata GI»); images have a 4px radius; names run to three lines. [shop-it-375-full](design-review/shop-it-375-full.png), [home-it-1440-full](design-review/home-it-1440-full.png) | A loud price is the mark of a marketplace; a wrapping yellow pill makes rows uneven. | Name EB Garamond 500 1.125rem; price Hanken 400 1rem; GI as a one-line tag in Hanken 500 0.875rem with a 1px ink border, radius 0, the text verbatim inside the card (tested). Radius 0 on images. Never truncate names: the fibre is in the name. | S | medium |
| Z15 | All | B, G | design-critique, accessibility-review | Footer: saffron headings, every link underlined, the nav repeated; about 900px tall on a phone, taller than Contact's own content; footer links measure 33px tall. [contact-it-375-full](design-review/contact-it-375-full.png) | The last impression is a sitemap printed in highlighter. | Ink band (one blue), headings in `--color-on-ink-muted` Hanken 500, links without underline at rest (underline on hover and focus), 44px tap height, the two link lists side by side on phones. Placeholders stay visible. | S | medium |
| Z16 | Product | F | copy-diagnose | Next to the order button there is no reassurance for a EUR 189 decision. The facts exist on the shipping page («Spediamo da Napoli», the 14-day right of withdrawal from physical receipt). [product-gi-it-375-full](design-review/product-gi-it-375-full.png) | Trust at the point of decision is what a premium buyer looks for; burying it two clicks away costs orders. | One line under the order note, built from `cfg.site.shipping_from`: «Spediamo da Napoli. Diritto di recesso di 14 giorni.» / «Shipped from Naples. 14-day right of withdrawal.» No new fact: it restates the shipping page, which the order note already links for the legal detail (the right applies to consumers, from physical receipt). Hide it when sold out. | S | medium |
| Z17 | Every page without a product photo (the share preview in WhatsApp) | H, A | ponytail-audit | `og-default.jpg` draws the wordmark in Pillow's built-in default sans, not the brand serif, with an English tagline on Italian pages, on the gradient with a large crescent. [og-default-current.jpg](design-review/og-default-current.jpg) | A shared link is often the first contact; it shows a different brand from the site. | Regenerate in `zel/images.py`: paper background, wordmark in EB Garamond 500 with the italic «e», small thread crescent, tagline in ink. Pillow 12 reads the woff2 directly (verified with FreeType 2.14.3), so no extra font file is needed. One image per language if the template can pick it, otherwise Italian first. | M | medium |
| Z18 | Home | F | copy-diagnose | Hero head «Il Kashmir, senza trucchi.» / «Kashmir, without the tricks.» leads with what the house is not; «senza trucchi» is bargain-advert idiom. [home-it-375-fold](design-review/home-it-375-fold.png) | An established house opens with its craft, not by denying fraud. | TODO FOUNDER: choose. Options that add no fact [Guessing]: «Ogni filo, chiamato col suo nome.» / «Every thread, called by its name.» Or keep the current line. The lead sentence under it stays verbatim (tested). | S after founder | medium |
| Z19 | Home, Story | F | ux-copy | Generic actions: «Scopri la collezione» / «See the collection», «Vai al negozio» / «See the whole shop». | Stock phrasing reads as a template. | «Vedi i pezzi» / «See the pieces» and «Tutti i pezzi» / «All pieces»: the site's own word, «pezzo». | S | medium |
| Z20 | Story | F | copy-diagnose | «Il marchio ha sede a Napoli ed è stato fondato da una persona di origine kashmiri.» hides the brand's edge behind «una persona». «Sul sito non ci sono recensioni, premi o citazioni stampa inventati: quando ne avremo di veri, li troverai qui.» raises the idea of fakery on the page that should build trust. [story-it-1440-full](design-review/story-it-1440-full.png) | The founder's Kashmiri origin is the edge; told impersonally it sounds evasive, and a disclaimer about fake reviews reads defensive. | TODO FOUNDER: first-person founder lines (CLAUDE.md open item 3), with or without the name. Approve cutting the reviews sentence (the honesty rule is not inventing, which stays enforced by tests). | S after founder | medium |
| Z21 | Shop, filters | F | ux-copy | The Italian site says «pezzo» everywhere but the count says «6 prodotti»; English says «products» and «No products in this selection». | Inconsistent nouns feel machine-assembled. | «pezzi» / «pieces» in `shop_count` and `no_results`. | S | low |
| Z22 | Shop | F | ux-copy | Empty filter result: «Nessun pezzo corrisponde a questi filtri.» with no way back. | A dead end, however rare. | Add a «Mostra tutti» / «Show all» button that resets every group (a few lines in `shop.js`). | S | low |
| Z23 | Public home and shop | F | copy-diagnose | «Stiamo preparando i primi pezzi per Natale.» / «for Christmas». [public-home-it-1440-full](design-review/public-home-it-1440-full.png) | Date-bound copy goes stale on 26 December and then reads abandoned. | TODO FOUNDER: update before 26 December, or drop «per Natale». Severity becomes high after that date. | S after founder | low |
| Z24 | Product | F | ux-copy | «Prezzo per l’India: ₹17,000 (indicativo, senza pagamento online dedicato)» wraps to two lines as a parenthesis under the price. | Caveats at the price read as a disclaimer. | Layout only: one small muted line under the price. Rewording is TODO FOUNDER; the facts (indicative, no checkout for India) must stay. | S | low |
| Z25 | Product | F, H | design-critique | Spec values print raw lowercase catalogue words next to capitalised labels: «pashmina», «lana», «lana fine». [product-gi-it-375-full](design-review/product-gi-it-375-full.png) | Looks unedited. | `.specs dd::first-letter { text-transform: uppercase; }` (display only; the stored text and the honesty lint are untouched). | S | low |
| Z26 | Home EN, phone | D | design-critique | `.hero h1 { max-width: 14ch }` breaks «Kashmir, without the tricks.» into three lines. [home-en-375-fold](design-review/home-en-375-fold.png) | Ragged three-line head at the most visible spot. | With the new scale, `max-width: 18ch`. | S | low |
| Z27 | All | B | design-critique | Buttons lift 1px on hover and sink on press (`translateY`). | Bouncy controls are an app convention. | Colour transitions only (section 2, Motion). | S | low |
| Z28 | All | H | ponytail-audit | 22 colour tokens for a three-colour brand; several are used once. | Each extra token is a future inconsistency. | Collapse to the 11 in section 2. | S | low |
| Z29 | All | H | ponytail-audit | Dead code: `.card-note` (no template uses it); the 56rem query repeats `.hero-inner` padding with identical values; nine UI keys are never used in either language (`order_title`, `price_label`, `back_shop`, `foot_based`, `draft_flag`, `spec_gi`, `contact_email`, `contact_instagram`, `lang_name`), checked by grepping `zel`, `tests`, `tools`, `ops` and `build.py`. | Lines nobody reads still have to be maintained. | Delete them, the keys from both languages so `test_ui_strings_have_the_same_keys_in_both_languages` still passes. | S | low |
| Z30 | Home, Shop, Product | H | ponytail-audit | Image `sizes` over-fetch: cards say 46vw between 36 and 56rem where the grid has three columns, and 24vw above 72rem where a card is about 16rem; the gallery says 46vw above 72rem where the photo is about 35rem. Home marks its first two cards `fetchpriority="high"` although they sit below the hero. | Heavier pages on phones; once a hero photo exists, two below-fold cards compete with it. | Update `sizes` to the new grid (two columns under 36rem, three above): cards `(min-width: 72rem) 22rem, (min-width: 36rem) 31vw, 46vw`; gallery `(min-width: 72rem) 35rem, (min-width: 56rem) 50vw, 88vw`. On home only the hero photo is eager. The shop keeps its first card eager and the rest lazy (`test_photos_are_responsive_webp_and_lazy_below_the_fold`). | S | low |
| Z31 | 404, desktop | H | ponytail-audit | The page is shorter than the window, so paper shows below the footer. [notfound-it-1440-fold](design-review/notfound-it-1440-fold.png) | Looks broken at the bottom edge. | `body { min-height: 100svh; display: flex; flex-direction: column; } main { flex: 1; }`. Add a link to the shop next to «Torna alla home». | S | low |
| Z32 | Product | E, G | design-critique | Phones: the photo strip has no count, only a 12% peek. Desktop: all photos stack single file at about 660px each beside a sticky column. [product-gi-it-1440-full](design-review/product-gi-it-1440-full.png) | Hidden photos are unseen detail; a long single-file stack feels like a feed. | Phones: a static count above the strip from the template, «3 foto» / «3 photos», no JS. Desktop: first photo full width, the rest in two columns. | S | low |
| Z33 | Product | G | accessibility-review | Alt text is the name plus a number: «Stola in pashmina certificata (SAMPLE) - foto 1». | A screen-reader user hears no detail of the cloth. | TODO FOUNDER: an optional short description per photo later (a new catalogue column is a data change). Current alt text passes the tests and stays until then. | M | low |
| Z34 | Product, sold out | F | ux-copy | «Esaurito» (out of stock) implies a restock; for one-of-a-kind craft «Venduto» (sold) is truer and signals rarity. | Word choice is part of the craft story. | TODO FOUNDER: are pieces one of a kind? If yes, «Venduto» / «Sold». When decided, show the word on the price line and fade the photo instead of a sticker (from F22). | S after founder | low |
| Z35 | Product | B, F | earlier review (F19, tag `archive/design-audit-2026-11-11`) | The breadcrumb repeats the full product name directly above the photo («Negozio / Stola in pashmina certificata (SAMPLE)»). | The name is read twice before the cloth is seen once. | Keep the `nav.crumbs` landmark but show only the shop link: in `product.html` delete the `/` separator and the product name `<span>`. No test change. | S | low |

Every finding above that has no TODO FOUNDER tag is safe for the implementation prompt. None of them needs a test changed; several add tests (fonts, hero photo, empty-catalogue hero, filter reset).

---

## 4. Photo shooting brief (for a phone, in daylight)

Real photos are the single biggest upgrade this site can get. The promise «Foto e video fedeli al pezzo che riceverai» is printed on the home page, so the brief is built around colour truth.

**Set up once, use for every product**

1. **Light.** A big window with no direct sun on the cloth: a north-facing window, or any window on an overcast day, or mid-morning or mid-afternoon. Turn off every lamp in the room (mixed light makes wool look green or orange). No flash.
2. **Bounce.** A sheet of white foam board or card on the side away from the window, to lift shadows.
3. **Background.** One background for the whole catalogue: a large matte off-white card or an ironed sheet of undyed cotton or linen, about 1 by 1.5 m. No wood grain, no patterned rug, no props (no teacups, flowers, books). The same background on every product is what makes a grid look like a house.
4. **Phone.** Clean the lens. Main (1x) lens only, never digital zoom. Photo mode, no Portrait mode, no filters, no "Vivid". Turn on the grid and the level. Tap on the cloth to focus, hold to lock exposure, slide exposure down slightly if white areas lose detail.
5. **Format.** Shoot in the phone's 4:3 portrait mode at full resolution, leaving space around the piece, then crop to **4:5 portrait** (every slot on the site is 4:5). Exported files at least **1600 by 2000 px**, JPG, named `SKU-1.jpg`, `SKU-2.jpg` and so on, to match the `photos` column.
6. **Edits allowed:** crop, straighten, a small exposure change. **Not allowed:** saturation, "warmth" to make it cosy, retouching flaws. Before saving, hold the phone next to the piece in the same light: if the colour on screen differs, fix exposure, never hue.

**Shot list for a stole or muffler (in this order; photo 1 is the shop card)**

1. **Cover.** The piece folded the same way every time (lengthwise in three, then in half, embroidered corner on top), flat on the background, shot from directly above, filling about 70% of the frame, centred.
2. **Detail.** The sozni or aari motif filling the frame, 15 to 25 cm away, with the window to one side so the stitches cast tiny shadows. This is the best hero candidate.
3. **Drape.** On a hanger against a plain wall, or on a person from the shoulders down in plain navy, grey or cream clothing (no face needed). It shows scale and fall.
4. **Texture and edge.** The weave, the fringe or the rolled edge, close.
5. **Reverse of the embroidery** (optional). Close, same light as shot 2. A neat reverse rewards the careful buyer; do not caption it with any claim.
6. **Label** (GI pieces and blends only). The GI tag or label and the composition label, sharp and readable, in the same light.

**Papier-mâché:** cover at a three-quarter angle slightly above eye level on the same background; painted detail close; the base or inside; one shot in a hand for scale.

**Minimum per product: 3 photos** (cover, detail, drape or scale). Ideal: 5 or 6.

**Never:** a photo from a supplier's catalogue, the internet or an AI tool as a product photo; a staged "artisan at work" shot or unknown hands presented as an artisan's (the site never invents artisans); a model's face without written consent.

**How the layout behaves**

- **One photo:** the photo fills the gallery width on phones (after Z12) and the left column on desktop; the card shows the same photo. Nothing else changes.
- **Two or more:** phones show a swipe strip with a peek and a count (Z32); desktop shows the first photo large and the rest in two columns.
- **Hero:** set `[home] hero_photo` to a detail shot (usually photo 2 of one sozni or GI piece). Without it, the hero is type only on paper (Z01).
- **Landscape or square files** still work: every slot crops to 4:5 from the centre, so keep the subject centred.

---

## 5. What is already good and must not be lost

- **The honesty architecture.** Guards, honest labelling enforced by tests, no invented reviews, stars, artisans or certificates, the GI explanation, visible placeholders, the pashmina rule. This is the brand's edge; no visual change may weaken it.
- **Speed and privacy.** Lighthouse 100 in all four categories on the measured pages (README), about 1 KB of vanilla JS, no framework, no third-party requests, no cookies. The font budget above keeps this.
- **The image pipeline.** WebP at 400, 800 and 1200 px, `srcset`, lazy below the fold, a hard 300 KB cap, one 4:5 slot everywhere. The shooting brief is built on it.
- **Accessibility basics.** Skip link, a 3px focus ring that appears instantly (measured: saffron on night, ink on paper), reduced motion honoured, `lang` and `hreflang` on every page, 44px chips, language switch and buttons, `aria-pressed` filters with an `aria-live` count, no horizontal scroll at 320 px.
- **Bilingual parity** with Italian first, and a reviewed Italian voice («Cura e lavaggio», «pezzo»).
- **Restraint already present.** No shadows, glass, emoji, exclamation marks or urgency anywhere in the interface.
- **The hairline spec list** on the product page and the **prefilled WhatsApp order** with SKU, name and price.
- **The best line on the site:** «Zoon in kashmiri, luna in italiano: due parole per la stessa luna. Nel nome c’è da dove veniamo e dove siamo oggi.»
- **The guide page.** Genuinely useful, specific, and the strongest authority piece the brand has.
- **Filters that do not jump** (space reserved until the script runs) and a no-JS fallback that shows every product.

---

## 6. Uncertain calls (taste, not evidence)

- [Guessing] EB Garamond over Newsreader or Spectral. All three fit; Garamond has the strongest classical and Italian association and the lightest files.
- [Guessing] Hanken Grotesk for body rather than keeping system-ui. It buys a consistent voice on Android for 27 KB; if performance dips, drop it first.
- [Guessing] Keeping the night blue at all, rather than the Chinar and walnut alternative.
- [Guessing] Removing the large crescent entirely. The founder may love it; the compromise is a small crescent in the wordmark only, which is what I recommend.
- [Guessing] The headline options in Z18, and «Vedi i pezzi» over other verbs.
- [Guessing] A type-only hero on desktop leaves the right half of the first screen as paper. That is acceptable for weeks, not months: the hero photo is the real fix.
- [Guessing] Three columns instead of four on desktop: larger photographs, fewer per row. Right for a small catalogue; revisit past about 30 pieces.
- [Likely] Most Indian visitors are on Android, so they see Noto Serif today.
- [Guessing] «Venduto» over «Esaurito», depending on whether pieces are unique.
- [Guessing] Keeping the paper at `#faf6ee`. The earlier review proposed a slightly less yellow paper; with the bands and saffron fills gone, I judge the current value fine.

---

## 7. Skills used and skills missing

| Skill | Status | Used for |
| --- | --- | --- |
| frontend-design | **Missing**: not installed in this session (confirmed with the skill list). Its anti-generic rules were replaced by web-review's "generic look" checklist, Hallmark's Floor gates (read, not run) and general principles. | Lens A |
| website-design:web-review | Loaded | Lenses A, G, the overall ranking |
| website-design:web-design-system | Loaded | Lenses C, D, `DESIGN.proposed.md` |
| design:design-critique | Loaded | Lens B, cards, product hierarchy |
| design:accessibility-review | Loaded | Lens G: contrast, focus, tap targets |
| design:ux-copy | Loaded | Buttons, labels, empty and sold-out states |
| copywriting-kit:copy-diagnose | Loaded | Home, product and story copy in both languages |
| copywriting-kit:brand-voice | Loaded | The provisional voice notes in `DESIGN.proposed.md`, built from the site's own reviewed copy (no founder samples were given, so they are labelled provisional) |
| ponytail:ponytail-audit | Loaded | Lens H, scoped to templates, CSS, tokens, fonts and images as you asked |
| UXKIN tools (website-design plugin) | **Failed to connect** (the proxy refused the host) | Not used; no reference design systems were looked up |
| Hallmark | Installed in the repo, not invoked (it is reserved for new designs unless named). Its Floor gates were read and respected as constraints. | Constraint check |

**Conflicts between skill advice and your constraints (your constraints and CLAUDE.md won):**

- web-design-system says to write `DESIGN.md` at the root and put the values into the code. You asked for a proposal only, so it is `docs/DESIGN.proposed.md` and no token was changed.
- web-review and design-critique end with "fix what the person picks". You asked for no implementation.
- design-critique and accessibility-review format severity with coloured emoji; this report uses words (critical, high, medium, low).
- ponytail-audit audits the whole repo by default; it was scoped to design files as asked.
- Common luxury practice uses tracked uppercase labels. Hallmark Floor gate 67 bans them, so the proposal uses sentence case.
- accessibility-review asks 44px targets (WCAG 2.5.5, AAA); the Floor needs 24px (WCAG 2.2 AA). The proposal applies 44px where it costs nothing (nav, menu, footer, filters).

---

## Appendix A: relation to the earlier review (`claude/zoon-e-luna-design-audit-hdqzbp`)

Same verdict and the same three main changes, reached independently: that is evidence the findings are robust. Differences:

- **Fonts.** It proposes Newsreader for body and headings (122.6 KB). I propose EB Garamond for headings plus Hanken Grotesk for body and labels (99.3 KiB), with system-ui as the first thing to drop if performance dips. Reason: a sans for body and small labels reads better at 15 to 17 px on mid-range Android screens, and it leaves more room in the budget for a hero photograph's LCP.
- **Base colours.** It changes paper and ink. I keep the owner's `#faf6ee` and `#151a3a` and change usage instead; fewer changes, same effect.
- **Present here, not there (as far as its finding list shows):** the public site's placeholders in every footer as a critical first impression (Z03, the empty-shop CTA part is its F15), the trust line at the order button (Z16), the share image's font (Z17), story page copy (Z20), vocabulary and empty-state copy (Z21, Z22), the date-bound «per Natale» (Z23), spec capitalisation (Z25), dead code and unused strings (Z29), the 404 footer gap (Z31), sold-out wording (Z34), a Floor-checked direction mock, and the Hallmark gate 67 and 63 constraints applied to the proposal.

## Appendix B: TEST CHANGE, NEEDS APPROVAL

None. No fix above needs a test weakened, deleted or rewritten. New tests are proposed (font budget, hero photo, empty-catalogue hero action, filter reset), each with a negative control.

## Appendix C: TODO FOUNDER

1. Fill `legal_name`, `vat_number`, `address`, `email` (Z03), and the shipping costs, times and carrier.
2. Choose the hero head (Z18) and, once real photos exist, the hero photo (Z01).
3. Founder lines for the story page; approve cutting the fake-reviews sentence (Z20).
4. Update or drop «per Natale» before 26 December (Z23).
5. Approve or reword the INR line (Z24).
6. Are pieces one of a kind? («Venduto» or «Esaurito», Z34.)
7. Optional photo descriptions for alt text (Z33).
8. Shoot real photos to the brief in section 4.
