# Zoon e Luna: design review

Reviewed on branch `claude/zoon-e-luna-design-audit-hdqzbp`, cut from `claude/gifted-babbage-g4esnz` at commit `8a80190` (there is no `main` branch on the remote; `gifted-babbage` holds the latest commit). No code was changed.

**How this was judged.** The preview build (`build.py --preview`, drafts included) was served locally and captured with Playwright: 12 pages, Italian and English, at 375 and 1440 px, full page and first screen (375x812, 1440x900). All 92 captures are in `docs/design-review/` as `<page>-<lang>-<width>-<fold|full>.png`. I looked at each one, then read `zel/static/css/site.css`, the templates and `zel/i18n.py` to find causes.

**Limits, stated plainly.**

- **I could not browse.** The sandbox network refused every reference house I tried (Loro Piana, Brunello Cucinelli, Begg x Co, Johnstons of Elgin, TOAST, Janavi, Oyuna). Every "luxury" point below is a general principle from experience, not something observed this week on a live site.
- The captures were rendered on Linux, where the system font stacks fall back to a Times-like serif and Inter. An iPhone shows Iowan Old Style and San Francisco, an Android phone shows Noto Serif and Roboto. That inconsistency is itself finding F02.
- The sold-out state has no sample row, so it was judged from CSS and template only.
- Photos are placeholders and were not judged.

Confidence tags: [Certain] seen in a capture or in the code. [Likely] strong inference. [Guessing] taste.

## 1. Verdict

1. No. Today it reads as a clean, well-built template with a moon theme: honest and tidy, but not an established house. [Certain]
2. The first screen is the main reason: a night gradient, a clip-art crescent, dot stars, a headline, one sentence and two pill buttons, with no cloth anywhere in sight.
3. Change one: give the brand a typographic voice. Self-host one serif, set headlines in regular weight, stop relying on whatever bold serif each phone happens to have.
4. Change two: take saffron and the pill shape out of the interface. Saffron becomes one small accent; buttons, filters and badges become square, hairline, quiet.
5. Change three: let the product lead. Photograph first on the home page and the product page, and turn the honest-labelling rule into a designed "label" block on the product page instead of a badge and a grey note.

## 2. Design direction

**Target feeling.** A textile house's catalogue, printed on warm paper: one photograph of cloth, a name set in a calm serif, a price that does not raise its voice, and a label that tells you exactly what the fibre is. The night blue is the ink and the cover of the book, not a sky. The moon lives in the name and in one small crescent beside the wordmark; it is never an illustration. Nothing glows, lifts, bounces or asks for attention. The honesty is shown the way a good label shows it: composition, origin, certificate, in plain type between hairlines.

### Palette

The owner's system (night blue, saffron, off-white) is kept. It is a good system used too loudly. The refinement: slightly less yellow in the paper, slightly less purple in the night, saffron deepened and demoted from "fill" to "accent".

| Token | Value | Use | Contrast | Reason |
| --- | --- | --- | --- | --- |
| `--color-paper` | `#F7F3EA` | page background | n/a | A touch less yellow than `#faf6ee`, so cloth colours read true against it. |
| `--color-paper-2` | `#EEE8DA` | image wells, the label block | n/a | One step down, for quiet separation without a box. |
| `--color-ink` | `#14182F` | all text, primary button fill, hairline borders on controls | 15.78:1 on paper, 14.31:1 on paper-2 | Night blue as ink. Less saturated than `#151a3a`, so it reads as near-black with a blue soul. |
| `--color-night` | `#0F1330` | footer, the no-photo hero band (flat, no gradient) | paper text on it: 16.4:1 | One night colour replaces the three used now. |
| `--color-muted` | `#5A5D70` | secondary text, labels | 5.86:1 on paper, 5.31:1 on paper-2 | Greyer than the current `#565b78`, which looks lilac next to cream. |
| `--color-saffron` | `#D9981E` | the crescent, the GI rule, focus ring on night. Never a fill behind text, never text on paper. | 7.32:1 on night; 2.24:1 on paper (decorative only) | Closer to real saffron stigma steeped in water than the current taxi yellow `#e8a317`. |
| `--color-saffron-ink` | `#8A5A00` | the only saffron allowed for text on paper (the GI label word) | 5.35:1 on paper, 4.85:1 on paper-2 | Already in the codebase; keep. |
| `--color-line` | `#DDD5C3` | decorative hairlines | 1.32:1 (decorative) | Hairlines instead of boxes. |
| `--color-line-strong` | `#8E8875` | borders that carry meaning (inputs, filter controls, outline buttons use ink instead) | 3.2:1 on paper | Meets the 3:1 non-text rule where a border is the only cue. |
| `--color-on-night-muted` | `#B4B3C6` | secondary text on night | 8.83:1 on night | Unchanged role. |
| Focus | ink on paper, saffron on night | `:focus-visible` outline 2px, offset 3px | 15.78:1 and 7.32:1 | Keep the visible focus the Floor requires. |

Tokens to delete: `--color-indigo`, `--color-night-1`, `--color-night-2`, `--color-saffron-hover`, `--color-saffron-soft`, `--color-saffron-wash`, `--color-twinkle`, `--color-wash-night`. Twenty-one colour tokens for a three-colour brand is how a palette turns into a theme. The `[TO BE FILLED]` marker keeps a visible highlight (it is a rule): use paper-2 with an ink outline on paper, and saffron fill with ink text on night (7.32:1).

**Moon and stars.** The six dot stars and the large crescent cheapen the brand. They are the single most "generated" thing on the site: a literal illustration of the name. Remove both from the hero. Keep the small crescent next to the wordmark and in the favicon; that is the logo. The meaning stays where it is strongest, in the one line of copy that already exists: "Zoon in kashmiri, luna in italiano: due parole per la stessa luna."

### Type system

Self-hosted, SIL OFL 1.1, from the Fontsource npm packages (same files Google Fonts serves). Two files, 122.6 KB in total, under the 150 KB budget.

| File (place in `zel/static/fonts/`) | Source | Size | Weights |
| --- | --- | --- | --- |
| `newsreader-latin-wght-normal.woff2` | `@fontsource-variable/newsreader` 5.3.0, `files/` | 58,084 bytes | variable 200 to 800; use 400 and 500 only |
| `newsreader-latin-wght-italic.woff2` | same package | 64,520 bytes | variable; use 400 italic only |

- **Display and body: Newsreader.** One serif for headlines, product names, prices and running text. A serif body is what makes a page read as a house's catalogue and not as an app. Newsreader is sturdy at phone text sizes, has a real italic for the wordmark's "e", lining and tabular figures for prices, and it is not the default "luxury template" choice (Playfair, Cormorant).
- **Labels: the existing system sans stack, no download.** Used only small, uppercase and tracked (nav, buttons, spec labels, filter labels, the GI mark). At 12 to 13 px uppercase the differences between San Francisco, Roboto and Segoe stop being visible, so the voice stays controlled at zero bytes.
- The latin subset covers Italian accents, « », ’ and €. The rupee sign ₹ is not in it; it falls back to the system font, which is acceptable for one indicative line. Do not add the latin-ext file for one glyph.

| Role | Family | Size (phone to desktop) | Weight | Line height | Tracking |
| --- | --- | --- | --- | --- | --- |
| Hero headline | Newsreader | `clamp(2.5rem, 9vw, 4.5rem)` | 400 | 1.05 | -0.015em |
| Page h1 | Newsreader | `clamp(2rem, 6vw, 3rem)` | 400 | 1.1 | -0.01em |
| h2 | Newsreader | `clamp(1.5rem, 3.6vw, 2rem)` | 400 | 1.2 | -0.005em |
| h3, card name | Newsreader | 1.25rem, card name 1.125rem | 500, card name 400 | 1.3 | 0 |
| Body | Newsreader | 1.125rem, 1.1875rem from 56rem | 400 | 1.6 | 0 |
| Lead | Newsreader | 1.3125rem | 400 | 1.45 | 0 |
| Price | Newsreader, `font-variant-numeric: lining-nums tabular-nums` | card 1rem, product 1.375rem | 400 | 1.3 | 0 |
| Label | system sans | 0.75rem (buttons 0.8125rem) | 500 | 1.3 | 0.12em, uppercase |
| Small print | Newsreader | 0.9375rem | 400 | 1.5 | 0 |

Measure: prose column `38rem` (about 62 to 68 characters at these sizes), down from 44rem. No bold headlines anywhere. `<strong>` in prose stays 600.

### Spacing scale

Keep the existing tokens (0.25, 0.5, 0.75, 1, 1.5, 2.5, 4, 6, 9 rem). They are sound. What is wrong is that every section uses the same step. Rule: space signals importance. Hero to first content 6rem (phone 4rem), between major home sections 9rem desktop and 6rem phone, inside a section 1.5 to 2.5rem, label rows 0.75rem. Radius: `0` on images and controls (one token, `--radius: 0`). Gutter: 1.25rem on phones (20 px, up from 16), 2.5rem from 56rem, 4rem from 90rem.

### Motion

- Only colour, opacity and underline transitions. 200 ms, `ease`. No transforms: the button "lift" on hover goes.
- Product image hover on desktop: opacity 1 to 0.92, 300 ms. Nothing scales.
- No scroll-triggered animation, no parallax, no autoplay.
- `prefers-reduced-motion: reduce` sets every transition to none (already handled for buttons; keep it global).

## 3. Findings, sorted by impact

Evidence links point into `docs/design-review/`.

| ID | Pages | What is wrong | Why it hurts the luxury feeling | Fix | Effort | Severity |
| --- | --- | --- | --- | --- | --- | --- |
| F01 | Home, both languages | First screen is a night gradient, a large flat crescent, six dot stars, headline, one sentence and two pill buttons. On a phone it fills the whole 812 px and shows no product. [home-it-375-fold](design-review/home-it-375-fold.png), [home-it-1440-fold](design-review/home-it-1440-fold.png) | This is the most recognisable generated layout there is, and the moon is clip art illustrating the name. The Instagram visitor's three seconds are spent on decoration, not on cloth. | Remove gradient, stars and the hero crescent. Hero becomes: one photograph of a real piece (4:5, from `catalogue/photos/`, named in `site.toml`), headline in Newsreader 400, the one allowed sentence kept as `<p class="lead">`, and a single text link to the collection. Without a photo (today) it is a flat `--color-night` band with type only. The guide link moves down the page. | M | critical |
| F02 | All | No typographic voice. Headings use a system serif stack at weight 600, which renders as bold Iowan on iPhone, bold Noto Serif on Android, bold Palatino on Windows and a bold Times-like face here. Body is the system sans. [guide-it-375-fold](design-review/guide-it-375-fold.png), [product-gi-it-1440-fold](design-review/product-gi-it-1440-fold.png) | Bold serif headlines over a system sans is the default look of a generated page. A house is recognised by its type before its logo; this one changes face on every device. | Self-host Newsreader (two woff2 files, 122.6 KB). All headings 400. Body in Newsreader. System sans only for small uppercase labels. `font-display: swap` plus a metric-matched fallback `@font-face` so layout does not shift. | M | critical |
| F03 | All | Saffron is everywhere at full strength: primary buttons, the crescent, SAMPLE and placeholder flags, the GI badge fill and border, the active nav underline, footer headings. [home-it-1440-full](design-review/home-it-1440-full.png), [shop-it-1440-full](design-review/shop-it-1440-full.png) | An accent used ten times is a theme colour. With night blue it reads as "moon and stars kit", and the yellow fights the colours of real embroidery once photos arrive. The active-nav underline is also only 2.01:1 on paper. | Saffron `#D9981E` appears in exactly three places: the wordmark crescent, a 1 px rule on the GI label, the focus ring on night. Primary button becomes ink fill with paper text. Active nav gets a 1 px ink underline. Footer headings become muted labels. | S | high |
| F04 | All | Everything interactive is a pill: buttons, the language switch circle, ten filter chips, the GI badge. Borders are 1.5 to 2 px, labels are 600 to 700 weight. [shop-it-375-fold](design-review/shop-it-375-fold.png) | Pills with heavy borders are the house style of app UI kits. They make a craft shop feel like a booking app. | `--radius: 0`. Buttons: 1 px ink border or ink fill, label style (uppercase 0.8125rem, 0.12em tracking, weight 500), min height 3rem kept for touch. Language switch: plain text "EN" in label style with a 44 px tap area, no circle. Filters: see F10. | S | high |
| F05 | Product, GI product | The hierarchy does not sell a EUR 189 piece. Order today: name, SAMPLE flag, a saffron pill "Pashmina certificata GI", a detached grey note, price, a long rupee parenthesis, description, a full-width saffron button, then a "Dettagli" table that opens with "Categoria: Stole" and puts composition third and origin seventh. [product-gi-it-375-full](design-review/product-gi-it-375-full.png), [product-gi-it-1440-full](design-review/product-gi-it-1440-full.png) | The certification looks like a promo sticker and its explanation like a disclaimer. The facts that justify the price (fibre, origin, certificate) are buried in a generic spec table. | New order: back link, name, one fibre line in label style (material and origin), price (1.375rem, regular), description, order button (ink), order note. Then a block titled «L’etichetta» / "The label" on paper-2 between hairlines: Composition, Origin, Technique, and for certified pieces a row "Certificazione GI" with the badge text, the certificate reference when real, and the existing explanation sentence. Then «Misure e cura» with size, weight, care. Drop the Category row (the breadcrumb already says it). The badge text and the `gi_explain` sentence stay verbatim so the GI tests keep passing. | M | high |
| F06 | All, phone | The phone nav is a sideways-scrolling row that cuts a word in half ("Spedizion") and hides "Contatti" off screen with no hint. The header takes two rows. [home-it-375-fold](design-review/home-it-375-fold.png) | A clipped word in the header is the first thing read as "unfinished". An established house never shows half a word. | Under 56rem: one header row with the wordmark left, and "Menu" plus the language link right. "Menu" is a native `<details>` disclosure (no JS, keyboard and screen-reader friendly) opening a full-width list of the five links in Newsreader 1.5rem. From 56rem the inline nav stays, in label style. | M | high |
| F07 | Home | "Le nostre tre promesse": three numbered columns of heading plus two lines. [home-it-1440-full](design-review/home-it-1440-full.png) | The three-feature row is a generated-page signature, and "promises" is what brands say when they have nothing to show. | Replace with one statement set large (Newsreader 1.75 to 2.25rem, max 24ch per line): the existing `v2_d` sentence, «Chiamiamo pashmina solo ciò che è certificato. Un misto è un misto e ne scriviamo la composizione.», followed by the guide link. The other two promises are already true on every product page; they do not need a banner. No new claims. | S | high |
| F08 | Home | Every section has the same padding and the same visual weight, in alternating paper and warm bands: hero, promises, collection, two columns, footer. Products appear third, 1,500 px down on a phone. [home-it-375-full](design-review/home-it-375-full.png) | Identical section heights and alternating tints read as a page assembled from blocks. Nothing is more important than anything else, so nothing feels considered. | Order: hero, collection (directly after the hero, no tinted band), the label statement (F07), then story and guide. Drop `.section-warm`. Vary spacing by importance (see spacing rules). On a phone the first product row should begin within 1.5 screens. | M | high |
| F09 | Home, Shop | Cards: the price is bold sans and heavier than the product name; the GI pill adds a third row to some cards so rows end at different heights; images have a 4 px radius; names run to three lines at 375 px. [shop-it-1440-full](design-review/shop-it-1440-full.png), [home-it-375-full](design-review/home-it-375-full.png) | A loud price is the mark of a marketplace. Uneven rows and soft corners look like a default grid. | Card: image (radius 0, 4:5), name in Newsreader 400 1.125rem, then one quiet line: price in Newsreader 400 1rem, and for certified pieces the badge text as a label-style line with a 1 px saffron rule above it (same text, no pill). Column gap 1.25rem on phones, row gap 2.5rem. | S | medium |
| F10 | Shop, phone | The whole first screen is title, a four-line intro and three groups of ten pill filters. No product is visible. [shop-it-375-fold](design-review/shop-it-375-fold.png) | For a shop of six to twenty pieces, the visitor meets a control panel before the cloth. | Intro cut to one sentence. Filters become one row of three native `<details>` menus ("Prezzo", "Categoria", "Certificazione") in label style, or a single "Filtra" disclosure on phones, so the first product row starts inside the first screen. Keep `data-filters`, `data-filter`, `data-value`, `aria-pressed` and the card `data-*` attributes exactly, since `shop.js` and `test_shop_cards_carry_filter_data` depend on them. | M | medium |
| F11 | Story, Guide, Shipping, Contact, Privacy, Legal, 404, desktop | The h1 sits on the wide left edge while the text column below is centred (44rem with auto margins), so the page has two left edges about 220 px apart. [guide-it-1440-full](design-review/guide-it-1440-full.png) | Two competing axes on a text page look accidental. Editorial pages hold one edge. | Put the h1 inside the same column as the prose (one `.prose` column, 38rem, left-aligned to the wrap edge from 56rem). Cause: `.wrap.prose` overrides `max-width` and inherits `margin: 0 auto`. | S | medium |
| F12 | All | The footer is tall and loud: saffron headings, every link underlined, the nav repeated. On a phone it is about 900 px, taller than the Contact page's own content. [contact-it-375-full](design-review/contact-it-375-full.png) | The last impression is a sitemap. | One hairline, wordmark and tagline, links in label style without underlines until hover or focus, legal block in small print. Headings in muted label style. Phone: two columns for the link lists. Placeholders stay visible as today. | S | medium |
| F13 | Product with one photo, phone | `.shot` is `flex: 0 0 88%`, so a single photo leaves a 12% empty strip on the right. [product-blend-it-375-fold](design-review/product-blend-it-375-fold.png) | Most first products will have one photo. The gap looks like a bug. | `.shot:only-child { flex-basis: 100%; }`. With two or more photos keep the peek, and add a small "1 / 3" count in label style so the swipe is discoverable without arrows. | S | medium |
| F14 | Product, desktop | Photos stack full width in one column, 660 px tall each. Five photos would be 3,400 px of scroll beside a sticky text column. [product-gi-it-1440-full](design-review/product-gi-it-1440-full.png) | Long single-file galleries feel like a feed. | First photo full column width, the rest in a two-column grid beneath. | S | medium |
| F15 | Home with no live products (the public site today) | The hero button "Scopri la collezione" leads to an empty shop, and the "coming soon" block repeats a saffron WhatsApp pill. [Certain: seen in the public build's HTML] | The first click of the first visitor lands on nothing. | When there are no published products, the hero's single link becomes the WhatsApp contact (existing `contact_wa` string), and the collection section shows the existing "coming soon" text once. | S | medium |
| F16 | Product | The rupee line reads «Prezzo per l’India: ₹17,000 (indicativo, senza pagamento online dedicato)», two wrapped lines directly under the price. [product-gi-it-375-full](design-review/product-gi-it-375-full.png) | A parenthesis of caveats under the price is disclaimer language at the most sensitive spot on the page. | One short line in small print, muted: «India: ₹17,000 circa, su richiesta» / "India: about ₹17,000, on request". Wording is the owner's to approve; the fact (indicative, no checkout) must stay true. | S | medium |
| F17 | Home, Shop, Product | Sizes hints are off: cards declare 46vw between 36 and 56rem where the grid has three columns (about 31vw), and 24vw above 72rem where the wrap is capped and a card is about 15.25rem. The home page marks the first two cards `fetchpriority="high"` although they sit far below the fold. | Phones and tablets download larger files than needed; the hero image, once it exists, competes with two below-fold cards for priority. | Cards: `(min-width: 72rem) 16rem, (min-width: 56rem) 23vw, (min-width: 36rem) 31vw, 46vw`. Product: `(min-width: 72rem) 33rem, (min-width: 56rem) 46vw, 92vw`. On the home page only the hero photo is eager; on the shop the first two cards stay eager (a test requires it). | S | medium |
| F18 | All | Buttons lift 1 px on hover and sink on press. | Bouncy controls are an app convention; a house moves slowly or not at all. | Colour and opacity transitions only, 200 ms. | S | low |
| F19 | Product | The breadcrumb repeats the full product name directly above the photo. [product-gi-it-375-fold](design-review/product-gi-it-375-fold.png) | The name is read twice before the cloth is seen once. | Keep the `nav.crumbs` landmark but show only the shop link, in label style. | S | low |
| F20 | Home, Shop | Generic microcopy: «Scopri la collezione», «Dalla collezione», «Vai al negozio», «Le nostre tre promesse». | "Discover our collection" is the sentence every generated shop uses. | «La collezione» for the hero link and the section title; «Tutti i pezzi» for the shop link. Owner approves final wording. | S | low |
| F21 | CSS | Token and scale drift: 21 colour tokens, 19 different font sizes with no scale (0.8, 0.85, 0.9, 0.92, 0.95, 1, 1.0625, 1.1, 1.15, 1.2 rem and more), weights 400, 600 and 700 mixed, an unused `.card-note`, `.hero-inner` padding declared twice, margin patches on `.hero h1`. The header comment still says "no web fonts". | Small inconsistencies are what the eye reads as "not quite designed", and they make every later change slower. | Type and colour tokens from section 2, one rule per role, delete unused rules, update the stamp comment. | M | low |
| F22 | Cards, Product (sold out) | Sold out is an ink box pinned to the photo's corner; SAMPLE is a saffron box. Judged from CSS, no sample row uses the state. | Stickers on photographs are marketplace language. | Sold out: the word in label style on the price line and the image at 0.6 opacity. The SAMPLE flag only exists in preview; restyle it as an ink-outline label so previews look like the real thing. | S | low |

Engineering notes that are not findings: there is no layout shift today (no web fonts, images carry width and height). Adding fonts must keep it that way (F02). No horizontal scroll was found at 375 px on any page (document scroll width equals viewport width on all 46 page loads). Long Italian names wrap cleanly in headings.

## 4. Photo shooting brief

For the founder, with a phone and daylight. One rule above all: every photo is of the real piece the customer will receive.

**Set-up, the same for every product**

- **Where:** indoors, one to two metres from a window, between 10:00 and 15:00. No direct sun on the cloth, no flash, room lights off (mixed light turns wool yellow).
- **Light direction:** from the side, not from behind the phone. Side light makes embroidery cast tiny shadows, which is what shows it is hand work.
- **Background:** one surface for the whole shop, always the same: an ironed, unbleached cotton or linen sheet, or a matt warm-white wall or board. No patterned tablecloths, no wood grain, no props, no flowers.
- **Phone:** main lens (1x) for whole pieces, 2x for details. Never the ultra-wide lens. Tap the cloth to focus, then lower the exposure slightly until white wool is not glowing. No filters, no portrait mode, no beauty mode.
- **Colour:** take one test shot with a sheet of white paper next to the piece. If the paper looks cream or blue on screen, move closer to or further from the window and try again.
- **Framing:** hold the phone parallel to the cloth. Shoot in 4:5 (or 3:4 and leave room to crop). Keep the piece inside the middle 85% of the frame so nothing is cut when the site crops.
- **Size and names:** at least 1,500 px wide. Files named `SKU-1.jpg`, `SKU-2.jpg` and so on in `catalogue/photos/`. Photo 1 is the cover.

**Shots per product (stoles and mufflers)**

| No. | Shot | How |
| --- | --- | --- |
| 1 (cover, required) | The whole piece | Folded in thirds or softly draped, shot from above, the embroidered end visible. Same fold for every stole so the shop grid looks like one family. |
| 2 | Embroidery close-up | 2x lens, 20 to 30 cm away, side light. Fill the frame with the motif. |
| 3 | Edge, fringe and weave | The corner with the fringe or border, close enough to see the threads. |
| 4 | Scale | Draped over a shoulder or the back of a plain chair. Hands and shoulders are fine; faces are not needed. |
| 5 (certified pieces only) | The GI label | The real tag or certificate attached to this piece, flat, readable. |

Papier-mâché: shot 1 at a three-quarter angle on the same surface, shot 2 straight from above, shot 3 the painted detail, shot 4 open (if it opens) or in a hand for scale.

**Slots on the site**

| Slot | Ratio | Notes |
| --- | --- | --- |
| Shop and home cards | 4:5 portrait | Uses photo 1. Cropped from the centre. |
| Product gallery | 4:5 portrait | All photos, in file order. |
| Home hero | 4:5 portrait | One photo chosen by the owner: a close embroidery detail of a real piece works best. It must be a file in `catalogue/photos/`. |

**With only one photo:** the product page shows it full width on phones and as the single column image on desktop, with no empty strip and no counter. One good cover photo is enough to publish. Add the detail shots when you can.

## 5. What is already good and must not be lost

- **The honesty system itself.** Guards, GI rules, visible placeholders, no invented reviews. It is the brand, and the design should make it more visible, never quieter.
- **The copy is already close to the right voice.** Short, plain, no exclamation marks, no urgency. The guide is the best page on the site.
- **The spec list uses hairlines, not boxes.** That is exactly the right language; the fix in F05 extends it.
- **The wordmark:** "Zoon *e* Luna" with the small crescent and the italic "e". Keep it. It gets better in Newsreader at weight 500.
- **4:5 portrait images, WebP, srcset, the 300 KB cap, width and height on every image.**
- **Performance and privacy:** 17.6 KB of CSS, 1.3 KB of JS, no third-party requests, no cookies.
- **Accessibility groundwork:** skip link, visible focus, `aria-current`, `aria-pressed` filters, reduced-motion handling, tap targets of 44 px and more.
- **The paper background and the night footer.** The pairing is right; only the gradient, the stars and the yellow volume are wrong.
- **Bilingual structure,** hreflang and the language switch on every page.
- **The WhatsApp order flow** with a prefilled message. It suits the buyers; it only needs a quieter button.

## 6. Uncertain calls

All of these are taste, not evidence. [Guessing]

- **Serif body text.** [Guessing] I believe Newsreader for running text makes the site read as a house catalogue. If the owner finds serif body tiring on a phone, keep Newsreader for headings, names and prices and add `source-sans-3-latin-wght-normal.woff2` (28,872 bytes, `@fontsource-variable/source-sans-3`) for body. Total would be 151.5 KB, at the edge of the budget.
- **Newsreader without its optical-size axis.** [Guessing] The small file drops the display cut, so the largest headline is a little sturdier than ideal. I judged that acceptable; the file with the axis is 132 KB for the roman alone.
- **The hero headline «Il Kashmir, senza trucchi.»** [Guessing] It defines the brand by the fraud it avoids, which is a market-stall register. A house would say what it is, for example «Artigianato del Kashmir, a Napoli.» This is the owner's copy and their positioning; I would test it, not impose it.
- **Removing the hero crescent entirely.** [Guessing] I am confident about the stars and the gradient. The large crescent could survive as a very large, cropped, tone-on-tone shape (night on night, about 6% lighter). I would still remove it.
- **Hiding filters under nine products.** [Guessing] With six pieces, filters are furniture. I kept them (F10) because the tests and the price-band decision exist, but a shop this small may read better with none.
- **Ink for the WhatsApp button.** [Guessing] A green WhatsApp-coloured button would convert better with Instagram traffic and would look worse. I chose looks; conversion data could overturn it.
- **Deepening saffron to `#D9981E`.** [Guessing] It is a small shift judged on a screen without the real cloth beside it. Re-check once real photographs are in.
