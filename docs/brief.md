# Zoon e Luna v1 brief (from the founder)

Founder: Hissan. Brand: Zoon e Luna ("moon" in Kashmiri and Italian). E-commerce for authentic Kashmiri crafts (stoles, mufflers, sozni and aari embroidered wool, papier-mache, a few GI-certified pashmina pieces). Based in Naples, Italy. Sourcing direct from artisan suppliers in Kashmir.

Launch target: online launch-ready by mid November 2026. Sales target: 50 to 60 pieces by 24 December 2026.

Positioning: honest labelling, direct from artisans, founder of Kashmiri origin. Never call something pashmina unless certified. Photos and videos better than the typical Kashmiri seller on Instagram.

Price tiers: Entry EUR 25 to 45 (mufflers, small stoles, papier-mache). Core EUR 55 to 95 (fine-wool sozni / aari stoles). Halo EUR 180+ (3 to 5 GI-certified pashmina stoles). Rule: retail price >= 2.4x landed cost.

Channels by priority: Instagram + WhatsApp, warm network, Vinted Pro, Etsy, Subito. Website is the trust anchor and catalogue, not the main sales channel in v1.

Markets: Italy first (Italian primary, English secondary). India second: optional INR price per product, no India checkout in v1.

## Build
1. `catalogue/products.csv` columns: sku, status (draft|live|sold_out), category, tier (entry|core|halo), name_it, name_en, desc_it, desc_en, material, composition_pct, technique (sozni|aari|kani|papier-mache|plain|other), dimensions_cm, weight_g, gi_certified (true|false), gi_cert_ref, origin_region, care_it, care_en, landed_cost_eur, price_eur, price_inr, stock_qty, photos (semicolon-separated filenames in catalogue/photos/), stripe_payment_link, notes. Seed with 6 SAMPLE products (2 per tier), placeholder images, status=draft, SAMPLE in SKU.
2. Build-time guards, build FAILS on violation: margin (live: price >= 2.4 x landed cost); honest labelling (name/description containing "pashmina" needs gi_certified true, unless "pashmina blend" / "misto pashmina" AND composition_pct filled); completeness (live: >= 1 photo, both languages, a price). Never invent artisan names, certification numbers, reviews, testimonials, press mentions.
3. Static site: Python 3 + Jinja2, plain CSS, mobile-first, fast on a cheap phone. Pages: Home, Shop (filter by tier and category), Product, Our story, How to tell real pashmina, Shipping and returns (EU 14-day withdrawal), Privacy and cookies (GDPR), Contact, Legal notice. IT at `/`, EN at `/en/`, language switcher everywhere. Ordering: WhatsApp click-to-chat with prefilled SKU, name, price; "Pay by card" only if stripe_payment_link set. Footer: business name, P.IVA: [TO BE FILLED], address placeholder. SEO: schema.org Product JSON-LD, sitemap.xml, robots.txt, OpenGraph and share images, bilingual alt text. Cookieless analytics (GoatCounter or Cloudflare Web Analytics) behind a config flag, off by default. Design: warm, premium, quiet; off-white, deep indigo/night-blue, saffron; generous whitespace; large photography.
4. `python build.py --channels` writes `out/channels/<sku>/`: etsy.txt (respect current title and tag limits), vinted.txt, subito.txt (Italian, short), instagram_it.txt, instagram_en.txt, video_script_it.txt, video_script_en.txt (20 to 30 s, shot list + ElevenLabs-sized voiceover), whatsapp_status.txt. All text follows honest-labelling rules.
5. Ops: `ops/orders.csv` (date, sku, channel, price_paid_eur, landed_cost_eur, shipping_cost_eur, buyer_type warm|stranger, ad_campaign, ad_spend_attributed_eur). `python ops/report.py`: weekly KPIs, units vs 50, gross margin %, % stranger buyers, cost per sale by campaign (KILL above EUR 15), Phase 2 gate PASS/FAIL table (50+ units, >= 40% gross margin, >= 30% stranger buyers, one successful pop-up manual flag).
6. Deploy (revised): repo is PRIVATE (products.csv holds landed costs), so no GitHub Pages. GitHub Actions runs pytest and the guards on every push; a failing guard blocks the merge. Deploy target: Cloudflare Pages via its GitHub integration, build command `pip install -r requirements.txt "pytest>=8" && python -m pytest -q && python build.py`, output directory `site/`. landed_cost_eur must never appear in any generated HTML, JSON-LD or channel file (tested).

## Acceptance
pytest passes with each guard proven to fail on a bad row and pass on a good one. Build succeeds with sample data; samples absent from the live site. Playwright screenshots of Home, Shop, Product at iPhone and desktop size, both languages, in `docs/screenshots/`, reviewed for layout bugs. Lighthouse mobile performance and accessibility in README. README for a non-web-developer: Add a product in 3 steps, Record a sale, Run the weekly report, Generate channel posts, list of what is still needed.

## Out of scope for v1 (README v2 ideas only)
Cart, user accounts, CMS, payment backend, India checkout or GST, ad automation, AI image or video generation.

## Supplied later
Real product photos, real landed costs and prices, WhatsApp business number, Stripe Payment Links, P.IVA and legal address, final Italian copy review.
