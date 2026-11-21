# DESIGN.proposed.md: Zoon e Luna

**Status: proposal.** It does not replace the tokens in `zel/static/css/site.css` until the founder approves it. Written in the website-design `DESIGN.md` format. Light theme only (the site has no dark mode). Reasons for each decision are in `docs/design-review.md`, section 2; finding IDs (Z01 to Z34) refer to that report.

**Direction in one line.** An atelier's catalogue on warm paper: photographs of cloth lead, names in a calm Renaissance serif, everything functional in a quiet sans, night blue as ink, saffron only as a thread.

**Not based on live reference sites.** The reference houses and the UXKIN library could not be reached from the review session; the direction rests on the project, the owner's brand choices and general principles.

**Hard rules this system obeys** (from `CLAUDE.md` and the Hallmark Floor): WCAG AA contrast; a visible 3px focus ring that appears instantly; reduced motion honoured; no horizontal scroll from 320 to 1920 px; every colour and font family as a token, every padding, margin and gap from the `--space-*` scale; no tracked or uppercase labels (gate 67); no middle-dot strings (gate 63); no eyebrows (gate 54); no `vh` hero (gate 6a); no `transition: all` (gate 10a); no `#fff` or `#000` literals (gate 7a); the hero holds a head, one sentence and its actions (gate 58).

---

## 1. Colour

| Token | Value | Role | Contrast |
| --- | --- | --- | --- |
| `--color-paper` | `#faf6ee` | page background | n/a |
| `--color-surface` | `#efe9de` | image wells, the GI block on the product page | ink 14.01:1, muted 5.49:1 |
| `--color-ink` | `#151a3a` | text, headings, primary button fill, footer band, control borders, focus ring on paper | 15.70:1 on paper |
| `--color-ink-hover` | `#262d5c` | primary button hover | paper on it 12.08:1 |
| `--color-muted` | `#565b78` | secondary text, spec labels, notes, the INR line | 6.16:1 on paper |
| `--color-line` | `#e0d6c0` | hairlines (decorative only; never the only cue for a state) | 1.34:1 |
| `--color-thread` | `#c98b2b` | the wordmark crescent, the favicon crescent, the focus ring on the footer | 5.81:1 on ink; marks only on paper (2.70:1), never text on paper |
| `--color-on-ink` | `#faf6ee` | text on the footer | 15.70:1 |
| `--color-on-ink-muted` | `#b9b6d0` | secondary text and headings on the footer | 8.60:1 |
| `--color-flag` | `#e8a317` | preview only: preview banner, SAMPLE flag | ink on it 7.80:1 |
| `--color-placeholder` | `#f6d98f` | `mark.placeholder` («[TO BE FILLED]»), stays visible on purpose | ink on it 12.28:1 |

Rules:

- One primary colour for actions and links: ink. One accent: thread. No success, warning or error colours exist because the site has no forms; if one is ever added, define them here first.
- Saffron never fills a button, a badge or a band.
- No gradients anywhere (CSS, images, share image).
- Sold-out flag: ink background, paper text (15.70:1).

---

## 2. Typography

Families:

```css
--font-display: "EB Garamond", "EB Garamond Fallback", "Iowan Old Style", Georgia, serif;
--font-body: "Hanken Grotesk", "Hanken Grotesk Fallback", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
```

Files in `zel/static/fonts/` (SIL OFL 1.1, latin subset, `font-display: swap`; include each family's `OFL.txt`):

| File | Weight, style | Bytes | Used for |
| --- | --- | --- | --- |
| `eb-garamond-latin-400-normal.woff2` | 400 normal | 23,820 | hero head, h1, h2 (preload this one) |
| `eb-garamond-latin-400-italic.woff2` | 400 italic | 25,388 | the «e» in the wordmark, `<em>` |
| `eb-garamond-latin-500-normal.woff2` | 500 normal | 25,264 | wordmark, h3, card names |
| `hanken-grotesk-latin-400-normal.woff2` | 400 normal | 13,460 | body, prices, notes |
| `hanken-grotesk-latin-500-normal.woff2` | 500 normal | 13,796 | labels, buttons, nav, tags |
| **Total** | | **101,728 (99.3 KiB)** | budget about 150 KB |

Metric fallbacks (computed from the font files; they stop the swap from moving the page):

```css
@font-face { font-family: "EB Garamond Fallback"; src: local("Times New Roman"), local("Liberation Serif"), local("Noto Serif"), local("Georgia");
  size-adjust: 94.6%; ascent-override: 106.5%; descent-override: 31.5%; line-gap-override: 0%; }
@font-face { font-family: "Hanken Grotesk Fallback"; src: local("Arial"), local("Liberation Sans"), local("Roboto"), local("Helvetica");
  size-adjust: 101.7%; ascent-override: 98.3%; descent-override: 29.8%; line-gap-override: 0%; }
```

Glyph notes: «», €, à è é ì ò ù, â, ’ and × are in both subsets. ₹ is in neither and falls back per glyph to the system sans (keep the system stack in `--font-body`). EB Garamond's default figures are old style, so every price is set in Hanken with `font-variant-numeric: tabular-nums`.

Scale (8 steps):

| Token | Family | Size | Weight | Line height | Tracking | Use |
| --- | --- | --- | --- | --- | --- | --- |
| `--text-hero` | display | `clamp(2.75rem, 9vw, 5rem)` | 400 | 1.02 | -0.02em | home hero head |
| `--text-h1` | display | `clamp(2.1rem, 6vw, 3rem)` | 400 | 1.08 | -0.015em | page titles, product name |
| `--text-h2` | display | `clamp(1.6rem, 3.5vw, 2rem)` | 400 | 1.15 | 0 | section heads (about 32 px max: Hallmark Reflex 78 waiver kept) |
| `--text-h3` | display | 1.25rem | 500 | 1.3 | 0 | sub-heads, promise items |
| `--text-card` | display | 1.125rem | 500 | 1.3 | 0 | card names |
| `--text-body` | body | 1.0625rem, 1.125rem from 56rem | 400 | 1.65 | 0 | paragraphs |
| `--text-small` | body | 0.9375rem | 400 | 1.55 | 0 | notes, breadcrumbs, INR line, legal block |
| `--text-label` | body | 0.875rem (nav and buttons 1rem) | 500 | 1.4 | 0, sentence case | nav, buttons, filters, tags, spec labels, footer heads |

Rules:

- Headings are one weight, one style, one colour. The wordmark's italic «e» is the accepted exception (it is the logo, not a heading).
- Text measure: `max-width: 36rem` (about 65 characters).
- Display heads keep `overflow-wrap: break-word; min-width: 0` (Hallmark gate 50).
- Never truncate a product name: the fibre is part of the name.
- No uppercase, no small caps, no letter-spacing on anything at 15 px or under.

---

## 3. Spacing and layout

Scale (unchanged values, already in the code):

| Token | Value |
| --- | --- |
| `--space-3xs` | 0.125rem |
| `--space-2xs` | 0.25rem |
| `--space-xs` | 0.5rem |
| `--space-sm` | 0.75rem |
| `--space-md` | 1rem |
| `--space-lg` | 1.5rem |
| `--space-xl` | 2.5rem |
| `--space-2xl` | 4rem |
| `--space-3xl` | 6rem |
| `--space-4xl` | 9rem |

- Gutter: `--space-md` on phones, `--space-xl` from 56rem, `--space-2xl` from 90rem (unchanged).
- Content width `--wide: 72rem`; text measure 36rem; product info column max 30rem.
- Section rhythm by importance: hero to first product row `--space-xl` on phones; between sections `--space-2xl` (phones) and `--space-3xl` (desktop); above the footer `--space-4xl` on desktop only.
- Grids: product grid 2 columns under 36rem, 3 from 36rem; tracks always `minmax(0, 1fr)`; column gap `--space-md`, row gap `--space-xl`.
- Page body is a flex column with `min-height: 100svh` so the footer sits at the bottom of short pages.

---

## 4. Shape and depth

- `--radius: 0` for images, buttons, filters, tags, blockquotes, flags.
- Borders: 1px. Ink for controls and the GI tag; `--color-line` for rows and section rules.
- Shadows: none. Glass, blur, glow: none.

---

## 5. Motion

- Transitions only on `color`, `background-color`, `border-color`, `text-decoration-color`; 200 ms; `ease-out`.
- No transforms on hover or press, no scroll reveals, no parallax, no autoplay.
- The focus ring appears instantly.
- `@media (prefers-reduced-motion: reduce)`: `transition: none` on everything that has one; `scroll-behavior: auto`.

---

## 6. Components

**Primary button** (`.btn-primary`, today `.btn-saffron`). Ink fill, paper text, Hanken 500 1rem, sentence case, padding `--space-sm` `--space-lg`, min height 3rem, radius 0, `white-space: nowrap` except the full-width order button. Hover: `--color-ink-hover`. Focus: 3px ink ring, 3px offset. Active: same as hover. Disabled: not used (no disabled control exists).

**Secondary button** (`.btn-secondary`, today `.btn-ink`). Transparent, 1px ink border, ink text. Hover: ink fill, paper text. Focus as primary.

**Quiet action / text link.** Ink text, 1px underline, offset 0.2em. Hover: 2px underline. Used for the hero's second action, «Leggi la guida», breadcrumbs.

**Header.** Paper background, 1px `--color-line` bottom rule. Phones: one row, wordmark left, «Menu» (`<details>`/`<summary>`) and the language link right; the menu lists the five pages stacked, each at least 44px tall, Hanken 500 1rem. From 56rem: wordmark left, five inline links (Hanken 400 0.95rem), language link right; current page and hover get a 1px ink underline.

**Wordmark.** Thread crescent (30px) + «Zoon *e* Luna» in EB Garamond 500 1.55rem, italic «e» at 400, all in ink.

**Language switch.** Plain text «EN» / «IT», Hanken 500, 44px square tap area, no border. Hover: underline.

**Hero, with photo** (`[home] hero_photo` set). Phones: the photo 4:5 full width at the top, then head, lead, actions. From 56rem: two columns, text left, photo right at 4:5, the whole hero fitting 1280 by 800 without scrolling (Hallmark gate 44b). Photo `fetchpriority="high"`, alt text in the page language.

**Hero, without photo.** Paper, head at `--text-hero` max 18ch, `<p class="lead">` verbatim in muted, one primary button and one text link. Height auto.

**Product card.** Image 4:5 on `--color-surface`, radius 0; name `--text-card`; price Hanken 400 1rem; for certified pieces the GI tag on its own line. The whole card is one link; hover underlines the name only. SAMPLE flag (preview) top left in `--color-flag`; sold-out flag top right in ink.

**GI tag.** «Pashmina certificata GI» / «GI-certified pashmina» verbatim, Hanken 500 0.875rem, 1px ink border, padding `--space-3xs` `--space-xs`, radius 0, sentence case. Never a pill, never saffron.

**Filters (shop).** Group label in Hanken 500 0.875rem muted; values as text toggles at least 44px tall, no border, 1px ink underline when `aria-pressed="true"`. «Mostra tutti» / «Show all» appears with the empty state. All existing `data-*` hooks unchanged.

**Product information block** (order): name; composition line (`--text-small`, ink); price with the INR line under it; GI block for certified pieces (surface background, hairlines above and below: GI tag, the `gi_explain` sentence verbatim, certificate reference when real, link to the guide); description; order button(s); order note; trust line («Spediamo da Napoli. Diritto di recesso di 14 giorni.»); «Dettagli» spec list.

**Spec list.** `<dl>`, rows separated by 1px `--color-line`; label column 8.5rem in muted `--text-small`; values in ink, first letter capitalised for display.

**Gallery.** Phones: swipe strip, each photo 88% wide with a peek (100% when it is the only photo), a static «N foto» / «N photos» count above. From 56rem: first photo full column width, the rest in two columns.

**Footer.** Ink band. Wordmark and tagline; two link lists (side by side on phones), links in `--color-on-ink` without underline at rest, underline on hover and focus, 44px tall; headings in `--color-on-ink-muted` Hanken 500; legal block in `--text-small` with placeholders visible. Focus ring in thread.

**Placeholder mark.** `mark.placeholder`: `--color-placeholder` background, ink text, weight 600, radius 0. Visible until the value is filled.

**Preview banner** (preview build only). `--color-flag` background, ink text.

---

## 7. Imagery and icons

- Product images come only from `catalogue/photos/`, processed by the existing pipeline (WebP 400, 800, 1200; 300 KB cap). The hero photo is one of those files.
- One aspect ratio everywhere: 4:5 portrait. Subject centred, same background and light across the catalogue (see the shooting brief in `docs/design-review.md`, section 4).
- No stock, library, supplier or AI-generated product images. No invented artisan imagery.
- Icons: none needed. The only graphic is the crescent SVG (`aria-hidden="true"`). No emoji.
- Share image (`og-default.jpg`): paper background, wordmark in EB Garamond 500 with the italic «e», small thread crescent, tagline in ink. No gradient.

---

## 8. Voice notes (provisional)

Built with copywriting-kit:brand-voice from the site's own copy (reviewed once by an Italian speaker), not from founder writing samples, so these are provisional.

- **Voice in one sentence:** a calm, exact shopkeeper who names things by their true name and never raises the voice.
- **Do:** short declarative sentences («Un misto è un misto e ne scriviamo la composizione.»); the word «pezzo» / «piece» for products; «noi» for the brand; facts before adjectives; the craft words as written («sozni», «aari», «kani»).
- **Don't:** exclamation marks in the interface; urgency or scarcity; superlatives; words like «esclusivo», «lusso», «unico» unless the founder states a fact behind them; defining the brand by what it is not («senza trucchi», «non inventiamo»); middle-dot strings.
- **Sounds like:** «Zoon in kashmiri, luna in italiano: due parole per la stessa luna.» **Not like:** «Scopri la nostra esclusiva collezione!»
- **Fixed wording that must never be edited:** the hero lead sentence, «GI: Indicazione Geografica rilasciata in India» and its English twin, «Pashmina certificata GI» / «GI-certified pashmina», «Cura e lavaggio», every product name, number, fibre and GI claim.

---

## 9. Proposed token block (ready to paste once approved)

```css
:root {
  --color-paper: #faf6ee;
  --color-surface: #efe9de;
  --color-ink: #151a3a;
  --color-ink-hover: #262d5c;
  --color-muted: #565b78;
  --color-line: #e0d6c0;
  --color-thread: #c98b2b;
  --color-on-ink: #faf6ee;
  --color-on-ink-muted: #b9b6d0;
  --color-flag: #e8a317;
  --color-placeholder: #f6d98f;
  --color-focus: var(--color-ink);
  --color-focus-on-ink: var(--color-thread);

  --font-display: "EB Garamond", "EB Garamond Fallback", "Iowan Old Style", Georgia, serif;
  --font-body: "Hanken Grotesk", "Hanken Grotesk Fallback", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;

  --space-3xs: 0.125rem; --space-2xs: 0.25rem; --space-xs: 0.5rem; --space-sm: 0.75rem;
  --space-md: 1rem; --space-lg: 1.5rem; --space-xl: 2.5rem; --space-2xl: 4rem; --space-3xl: 6rem; --space-4xl: 9rem;
  --gutter: var(--space-md);
  --wide: 72rem;
  --measure: 36rem;
  --radius: 0;
  --ease: 200ms ease-out;
}
```
