"""Routes and interface strings. Page body copy lives in zel/content/<page>.<lang>.html."""
from __future__ import annotations

LANGS = ("it", "en")

# page key -> {lang: path}. Every path ends with "/" and is relative to the site root.
PAGES = {
    "home": {"it": "/", "en": "/en/"},
    "shop": {"it": "/negozio/", "en": "/en/shop/"},
    "story": {"it": "/la-nostra-storia/", "en": "/en/our-story/"},
    "guide": {"it": "/come-riconoscere-la-vera-pashmina/", "en": "/en/how-to-tell-real-pashmina/"},
    "shipping": {"it": "/spedizioni-e-resi/", "en": "/en/shipping-and-returns/"},
    "privacy": {"it": "/privacy-e-cookie/", "en": "/en/privacy-and-cookies/"},
    "contact": {"it": "/contatti/", "en": "/en/contact/"},
    "legal": {"it": "/note-legali/", "en": "/en/legal-notice/"},
}
PRODUCT_PREFIX = {"it": "/prodotto/", "en": "/en/product/"}


def route(page: str, lang: str, slug: str | None = None) -> str:
    if page == "product":
        return f"{PRODUCT_PREFIX[lang]}{slug}/"
    return PAGES[page][lang]


# ---- page titles and descriptions (title, meta description) --------------------------------
PAGE_META = {
    "home": {
        "it": ("Zoon e Luna | Artigianato del Kashmir, senza trucchi",
               "Stole, sciarpe e papier-mâché dagli artigiani del Kashmir. Etichette oneste: pashmina solo se certificata. Da Napoli."),
        "en": ("Zoon e Luna | Kashmiri crafts, without the tricks",
               "Stoles, mufflers and papier-mâché from Kashmiri artisans. Honest labels: pashmina only when certified. From Naples."),
    },
    "shop": {
        "it": ("Negozio", "Stole, sciarpe e papier-mâché del Kashmir. Filtra per fascia di prezzo e categoria."),
        "en": ("Shop", "Kashmiri stoles, mufflers and papier-mâché. Filter by tier and category."),
    },
    "story": {
        "it": ("La nostra storia", "Zoon e Luna: un marchio di Napoli fondato da un kashmiri, con artigiani del Kashmir e regole di etichettatura oneste."),
        "en": ("Our story", "Zoon e Luna: a Naples brand founded by a Kashmiri, working with artisans in Kashmir and strict honest labelling."),
    },
    "guide": {
        "it": ("Come riconoscere la vera pashmina", "Guida onesta per capire cosa è davvero pashmina, come leggere l'etichetta e quali segnali contano."),
        "en": ("How to tell real pashmina", "An honest guide to what real pashmina is, how to read the label and which signals actually matter."),
    },
    "shipping": {
        "it": ("Spedizioni e resi", "Come spediamo, come funzionano i resi e il diritto di recesso di 14 giorni per gli acquisti a distanza."),
        "en": ("Shipping and returns", "How we ship, how returns work and the 14-day right of withdrawal for distance sales."),
    },
    "privacy": {
        "it": ("Privacy e cookie", "Informativa sul trattamento dei dati personali (GDPR) e sull'uso dei cookie."),
        "en": ("Privacy and cookies", "Information on personal data processing (GDPR) and on cookies."),
    },
    "contact": {
        "it": ("Contatti", "Scrivici su WhatsApp o via email per ordini, informazioni e richieste."),
        "en": ("Contact", "Message us on WhatsApp or by email for orders, information and requests."),
    },
    "legal": {
        "it": ("Note legali", "Dati del titolare dell'attività e informazioni legali."),
        "en": ("Legal notice", "Business owner details and legal information."),
    },
}

TECHNIQUE_KEYS = {
    "sozni": "tech_sozni", "aari": "tech_aari", "kani": "tech_kani",
    "papier-mache": "tech_papier_mache", "plain": "tech_plain",
}

STRINGS = {
    "it": {
        "skip": "Vai al contenuto",
        "nav_label": "Navigazione principale",
        "nav_shop": "Negozio", "nav_story": "Storia", "nav_guide": "Guida pashmina",
        "nav_shipping": "Spedizioni", "nav_contact": "Contatti",
        "lang_text": "EN", "lang_aria": "Read this page in English", "lang_name": "Italiano",
        "tagline": "Artigianato del Kashmir, onesto e diretto.",
        "foot_pages": "Il sito", "foot_legal": "Informazioni legali",
        "foot_privacy": "Privacy e cookie", "foot_legal_notice": "Note legali",
        "foot_vat": "P.IVA", "foot_address": "Indirizzo", "foot_email": "Email",
        "foot_based": "Con sede a",
        "preview_banner": "ANTEPRIMA: questa versione contiene prodotti SAMPLE ed è nascosta ai motori di ricerca. Non è il sito pubblico.",
        "hero_kicker": "Artigianato del Kashmir",
        "hero_title": "Il Kashmir, senza trucchi.",
        "hero_text": "Stole, sciarpe e papier-mâché dagli artigiani del Kashmir. Ogni pezzo con il suo vero nome: la parola pashmina solo se certificata.",
        "cta_shop": "Scopri la collezione", "cta_guide": "Come riconoscere la vera pashmina",
        "values_title": "Tre promesse semplici",
        "v1_t": "Direttamente dagli artigiani", "v1_d": "Acquistiamo direttamente da fornitori artigiani in Kashmir.",
        "v2_t": "Etichette oneste", "v2_d": "Chiamiamo pashmina solo ciò che è certificato. Un misto è un misto e ne scriviamo la composizione.",
        "v3_t": "Fotografato com'è", "v3_d": "Foto e video fedeli al pezzo che riceverai, con misure e istruzioni di cura.",
        "featured_title": "Dalla collezione", "see_all": "Vedi tutto il negozio",
        "soon_title": "La collezione arriva presto",
        "soon_text": "Stiamo preparando i primi pezzi per il Natale. Scrivici su WhatsApp e ti avvisiamo appena saranno disponibili.",
        "story_title": "Perché Zoon e Luna",
        "story_text": "Zoon e Luna significano entrambi «luna», in kashmiri e in italiano. Il nome dice da dove veniamo e dove siamo.",
        "story_link": "Leggi la nostra storia",
        "guide_title": "Pashmina vera o solo morbida?",
        "guide_text": "Una guida breve per leggere le etichette e non farsi ingannare.",
        "guide_link": "Leggi la guida",
        "shop_intro": "Ogni pezzo ha misure, composizione e cura indicate. Ordini via WhatsApp o, quando disponibile, con carta.",
        "filter_tier": "Fascia", "filter_cat": "Categoria", "filter_all": "Tutte", "filter_label": "Filtra i prodotti",
        "shop_count": "prodotti", "no_results": "Nessun prodotto in questa selezione.",
        "tier_entry": "Essenziali", "tier_core": "Selezione", "tier_halo": "Halo",
        "price_label": "Prezzo", "order_title": "Ordina",
        "btn_wa": "Ordina su WhatsApp", "btn_card": "Paga con carta",
        "order_note": "Ti confermiamo disponibilità, spedizione e pagamento in chat.",
        "order_more": "Spedizioni e resi",
        "sold_out": "Esaurito", "sold_out_text": "Questo pezzo non è più disponibile. Scrivici per sapere se ne arriveranno di simili.",
        "btn_wa_ask": "Chiedi di pezzi simili",
        "inr_label": "Prezzo per l'India", "inr_note": "indicativo, senza checkout dedicato",
        "spec_title": "Dettagli", "spec_material": "Materiale", "spec_composition": "Composizione",
        "spec_technique": "Lavorazione", "spec_size": "Misure", "spec_weight": "Peso",
        "spec_origin": "Origine", "spec_care": "Cura", "spec_gi": "Certificazione GI",
        "gi_badge": "Pashmina certificata GI", "gi_ref": "Riferimento del certificato",
        "tech_sozni": "Ricamo sozni", "tech_aari": "Ricamo aari", "tech_kani": "Tessitura kani",
        "tech_papier_mache": "Papier-mâché", "tech_plain": "Tessuto liscio",
        "photo": "foto", "sample_flag": "SAMPLE", "draft_flag": "BOZZA",
        "wa_msg": "Ciao! Vorrei ordinare: {name} (SKU {sku}), {price}.",
        "wa_ask_msg": "Ciao! Mi interessano pezzi simili a {name} (SKU {sku}).",
        "wa_general": "Ciao! Vorrei qualche informazione sui vostri prodotti.",
        "contact_wa": "Scrivici su WhatsApp", "contact_email": "Email", "contact_instagram": "Instagram",
        "breadcrumb": "Percorso", "back_shop": "Torna al negozio",
        "not_found_title": "Pagina non trovata", "not_found_text": "La pagina che cerchi non esiste più o non è mai esistita.",
        "not_found_link": "Torna alla home",
    },
    "en": {
        "skip": "Skip to content",
        "nav_label": "Main navigation",
        "nav_shop": "Shop", "nav_story": "Story", "nav_guide": "Pashmina guide",
        "nav_shipping": "Shipping", "nav_contact": "Contact",
        "lang_text": "IT", "lang_aria": "Leggi questa pagina in italiano", "lang_name": "English",
        "tagline": "Kashmiri crafts, honest and direct.",
        "foot_pages": "The site", "foot_legal": "Legal information",
        "foot_privacy": "Privacy and cookies", "foot_legal_notice": "Legal notice",
        "foot_vat": "P.IVA", "foot_address": "Address", "foot_email": "Email",
        "foot_based": "Based in",
        "preview_banner": "PREVIEW: this version contains SAMPLE products and is hidden from search engines. It is not the public site.",
        "hero_kicker": "Kashmiri crafts",
        "hero_title": "Kashmir, without the tricks.",
        "hero_text": "Stoles, mufflers and papier-mâché from Kashmiri artisans. Every piece called what it really is: the word pashmina only when certified.",
        "cta_shop": "See the collection", "cta_guide": "How to tell real pashmina",
        "values_title": "Three simple promises",
        "v1_t": "Direct from artisans", "v1_d": "We buy directly from artisan suppliers in Kashmir.",
        "v2_t": "Honest labels", "v2_d": "We call something pashmina only when it is certified. A blend is a blend and we state the composition.",
        "v3_t": "Photographed as it is", "v3_d": "Photos and videos true to the piece you will receive, with size and care details.",
        "featured_title": "From the collection", "see_all": "See the whole shop",
        "soon_title": "The collection is coming soon",
        "soon_text": "We are preparing the first pieces for Christmas. Message us on WhatsApp and we will tell you as soon as they are available.",
        "story_title": "Why Zoon e Luna",
        "story_text": "Zoon and Luna both mean moon, in Kashmiri and in Italian. The name says where we come from and where we are.",
        "story_link": "Read our story",
        "guide_title": "Real pashmina, or just soft?",
        "guide_text": "A short guide to reading labels without being fooled.",
        "guide_link": "Read the guide",
        "shop_intro": "Every piece lists size, composition and care. Order on WhatsApp or, when available, by card.",
        "filter_tier": "Tier", "filter_cat": "Category", "filter_all": "All", "filter_label": "Filter products",
        "shop_count": "products", "no_results": "No products in this selection.",
        "tier_entry": "Essentials", "tier_core": "The Selection", "tier_halo": "Halo",
        "price_label": "Price", "order_title": "Order",
        "btn_wa": "Order on WhatsApp", "btn_card": "Pay by card",
        "order_note": "We confirm availability, shipping and payment in chat.",
        "order_more": "Shipping and returns",
        "sold_out": "Sold out", "sold_out_text": "This piece is no longer available. Message us to find out whether similar ones are coming.",
        "btn_wa_ask": "Ask about similar pieces",
        "inr_label": "Price for India", "inr_note": "indicative, no dedicated checkout",
        "spec_title": "Details", "spec_material": "Material", "spec_composition": "Composition",
        "spec_technique": "Technique", "spec_size": "Size", "spec_weight": "Weight",
        "spec_origin": "Origin", "spec_care": "Care", "spec_gi": "GI certification",
        "gi_badge": "GI-certified pashmina", "gi_ref": "Certificate reference",
        "tech_sozni": "Sozni embroidery", "tech_aari": "Aari embroidery", "tech_kani": "Kani weave",
        "tech_papier_mache": "Papier-mâché", "tech_plain": "Plain weave",
        "photo": "photo", "sample_flag": "SAMPLE", "draft_flag": "DRAFT",
        "wa_msg": "Hello! I would like to order: {name} (SKU {sku}), {price}.",
        "wa_ask_msg": "Hello! I am interested in pieces similar to {name} (SKU {sku}).",
        "wa_general": "Hello! I would like some information about your products.",
        "contact_wa": "Message us on WhatsApp", "contact_email": "Email", "contact_instagram": "Instagram",
        "breadcrumb": "Breadcrumb", "back_shop": "Back to the shop",
        "not_found_title": "Page not found", "not_found_text": "The page you are looking for no longer exists, or never did.",
        "not_found_link": "Back to the home page",
    },
}


def translate_terms(text: str, terms: dict, lang: str) -> str:
    """Italian pages and posts show English catalogue words (material, composition) through the
    [terms] table in site.toml. Unlisted words stay as typed."""
    import re

    if lang != "it" or not text or not terms:
        return text
    for key in sorted(terms, key=len, reverse=True):
        text = re.sub(rf"(?<![\w-]){re.escape(key)}(?![\w-])", terms[key], text, flags=re.IGNORECASE)
    return text
