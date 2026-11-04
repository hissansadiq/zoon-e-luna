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
