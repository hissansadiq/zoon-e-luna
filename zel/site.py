"""Static site builder: products + config -> out/ (plain HTML, CSS and a little JS)."""
from __future__ import annotations

import json
import shutil
from decimal import Decimal
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

from jinja2 import Environment, FileSystemLoader, select_autoescape
from PIL import Image

from .catalogue import Product
from .i18n import LANGS, PAGE_META, PAGES, STRINGS, TECHNIQUE_KEYS, route, translate_terms
from .images import NIGHT_BOTTOM, NIGHT_TOP, _gradient, draw_crescent, make_default_og, process_photo

PKG = Path(__file__).resolve().parent
BAND_ORDER = ("low", "mid", "high")
NAV_KEYS = ("shop", "story", "guide", "shipping", "contact")
CONTENT_PAGES = ("story", "guide", "shipping", "privacy", "contact", "legal")
PLACEHOLDER = "[TO BE FILLED]"


# ---- formatting ---------------------------------------------------------------------
def _group(n: int, lang: str) -> str:
    s = f"{n:,}"
    return s.replace(",", ".") if lang == "it" else s


def fmt_eur(value: Decimal, lang: str) -> str:
    q = value.quantize(Decimal("0.01"))
    whole, cents = divmod(int(q * 100), 100)
    text = _group(whole, lang)
    if cents:
        text += ("," if lang == "it" else ".") + f"{cents:02d}"
    return f"€{text}"


def fmt_inr(value: Decimal) -> str:
    n = int(value)
    s = str(n)
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts + [tail])
    return f"₹{s}"


def _json_ld(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")


class SiteBuilder:
    def __init__(self, products, cfg, out_dir, photos_dir, preview=False):
        self.cfg = cfg
        self.out = Path(out_dir)
        self.photos_dir = Path(photos_dir)
        self.preview = preview
        self.products = [p for p in products if preview or p.is_published]
        self.base_url = cfg["site"]["base_url"]
        self.bp = cfg["site"]["base_path"]
        self.written: list[str] = []
        self.env = Environment(
            loader=FileSystemLoader(PKG / "templates"),
            autoescape=select_autoescape(["html"]),
            trim_blocks=True, lstrip_blocks=True,
        )
        self.photosets: dict[str, list] = {}

    # ---- helpers ------------------------------------------------------------------
    def u(self, path: str) -> str:
        return self.bp + path

    def abs(self, path: str) -> str:
        return self.base_url + path

    def wa_url(self, text: str) -> str:
        number = self.cfg["whatsapp"]["number"]
        base = f"https://wa.me/{number}" if number else "https://wa.me/"
        return f"{base}?text={quote(text, safe='')}"

    def band(self, p: Product) -> str:
        """Price band shown to customers. The internal tier (entry, core, halo) is never published."""
        lo, hi = self.cfg["shop"]["band_edges"]
        price = p.price_eur or 0
        return "low" if price <= lo else "mid" if price <= hi else "high"

    def band_label(self, key: str, lang: str) -> str:
        lo, hi = self.cfg["shop"]["band_edges"]
        return STRINGS[lang][f"band_{key}"].format(b1=fmt_eur(Decimal(lo), lang), b2=fmt_eur(Decimal(hi), lang))

    def category_label(self, key: str, lang: str) -> str:
        entry = self.cfg["categories"].get(key, {})
        return entry.get(lang) or key.replace("-", " ").capitalize()

    def _write(self, path: str, html: str) -> None:
        target = self.out / path.strip("/") / "index.html" if path.endswith("/") else self.out / path.strip("/")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")
        self.written.append(path)

    # ---- output directory ---------------------------------------------------------------
    def _prepare_out(self) -> None:
        out = self.out.resolve()
        here = Path.cwd().resolve()
        root = PKG.parent.resolve()
        if out in (here, root) or out in here.parents or out in root.parents or (out / "catalogue").exists():
            raise RuntimeError(f"Refusing to wipe {out}: it looks like the project folder, not a build folder")
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        shutil.copytree(PKG / "static", out / "static")
        shutil.copy(PKG / "static" / "favicon.svg", out / "favicon.svg")
        make_default_og(out / "og-default.jpg", self.cfg["business"]["name"], STRINGS["en"]["tagline"])

    # ---- images -------------------------------------------------------------------------
    def _process_images(self) -> None:
        for p in self.products:
            dest = self.out / "img" / p.slug
            sets = []
            sources = [self.photos_dir / name for name in p.photos]
            for i, src in enumerate(sources, start=1):
                if not src.is_file():
                    src = self._placeholder_source(dest, f"{p.slug}-missing-{i}")
                sets.append(process_photo(src, dest, f"{p.slug}-{i}"))
            if not sets:  # only possible for drafts in preview
                src = self._placeholder_source(dest, f"{p.slug}-none")
                sets.append(process_photo(src, dest, f"{p.slug}-1"))
            for leftover in dest.glob("_src-*"):
                leftover.unlink()
            self.photosets[p.sku] = sets

    @staticmethod
    def _placeholder_source(dest: Path, name: str) -> Path:
        dest.mkdir(parents=True, exist_ok=True)
        img = _gradient((1200, 1500), NIGHT_TOP, NIGHT_BOTTOM)
        draw_crescent(img, 600, 600, 240)
        path = dest / f"_src-{name}.jpg"
        img.save(path, quality=70)
        return path

    # ---- product view models --------------------------------------------------------------
    def view(self, p: Product, lang: str) -> dict:
        t = STRINGS[lang]
        name = p.name(lang)
        images = []
        for i, ps in enumerate(self.photosets[p.sku], start=1):
            base = f"{self.bp}/img/{p.slug}"
            top = ps.widths[-1]
            images.append({
                "src": f"{base}/{ps.stem}-{top}.webp",
                "srcset": ", ".join(f"{base}/{ps.stem}-{w}.webp {w}w" for w in ps.widths),
                "w": top, "h": ps.height_for(top),
                "alt": f"{name} - {t['photo']} {i}",
                "abs": f"{self.base_url}/img/{p.slug}/{ps.stem}-{top}.webp",
                "og": f"{self.base_url}/img/{p.slug}/{ps.og_name}",
            })
        price = fmt_eur(p.price_eur, lang) if p.price_eur is not None else ""
        specs = []

        def add(key, value):
            if value:
                specs.append((t[key], value))

        terms = self.cfg["terms"]
        add("filter_cat", self.category_label(p.category, lang) if p.category else "")
        add("spec_material", translate_terms(p.material, terms, lang))
        add("spec_composition", translate_terms(p.composition_pct, terms, lang))
        tech_key = TECHNIQUE_KEYS.get(p.technique)
        add("spec_technique", t[tech_key] if tech_key else "")
        add("spec_size", f"{p.dimensions_cm.replace('x', ' x ')} cm" if p.dimensions_cm else "")
        add("spec_weight", f"{p.weight_g} g" if p.weight_g else "")
        add("spec_origin", p.origin_region)
        if p.gi_certified and p.gi_cert_ref and PLACEHOLDER not in p.gi_cert_ref.upper():
            add("gi_ref", p.gi_cert_ref)
        add("spec_care", p.care(lang))
        sold_out = p.status == "sold_out"
        return {
            "p": p, "lang": lang, "name": name, "desc": p.desc(lang),
            "url": route("product", lang, p.slug), "images": images, "cover": images[0],
            "price": price,
            "inr": fmt_inr(p.price_inr) if p.price_inr else "",
            "band": self.band(p), "gi": p.gi_certified,
            "category_label": self.category_label(p.category, lang) if p.category else "",
            "specs": specs,
            "is_sold_out": sold_out, "is_draft": p.status == "draft",
            "wa_url": self.wa_url(t["wa_msg"].format(name=name, sku=p.sku, price=price)),
            "wa_ask_url": self.wa_url(t["wa_ask_msg"].format(name=name, sku=p.sku)),
            "stripe": p.stripe_payment_link if (p.stripe_payment_link and p.status == "live") else "",
        }

    def product_json_ld(self, v: dict) -> dict:
        p = v["p"]
        data = {
            "@context": "https://schema.org", "@type": "Product",
            "name": v["name"], "sku": p.sku, "description": v["desc"],
            "image": [i["abs"] for i in v["images"]],
            "brand": {"@type": "Brand", "name": self.cfg["business"]["name"]},
            "offers": {
                "@type": "Offer", "url": self.abs(v["url"]), "priceCurrency": "EUR",
                "price": f"{p.price_eur.quantize(Decimal('0.01'))}" if p.price_eur is not None else "0.00",
                "itemCondition": "https://schema.org/NewCondition",
                "availability": "https://schema.org/OutOfStock" if v["is_sold_out"] else "https://schema.org/InStock",
            },
        }
        if p.material:
            data["material"] = p.material
        return data

    # ---- page rendering ---------------------------------------------------------------------
    def _base_ctx(self, lang, page_key, path, alt_path, title, desc, **extra):
        t = STRINGS[lang]
        other = "en" if lang == "it" else "it"
        paths = {f"{k}_path": route(k, lang) for k in PAGES}
        canonical = self.abs(path) if path else ""
        alternates = []
        if canonical:
            it_path, en_path = (path, alt_path) if lang == "it" else (alt_path, path)
            alternates = [("it", self.abs(it_path)), ("en", self.abs(en_path)), ("x-default", self.abs(it_path))]
        ctx = {
            "lang": lang, "other_lang": other, "t": t, "cfg": self.cfg, "u": self.u,
            "preview": self.preview, "noindex": self.preview or extra.pop("noindex", False),
            "page_key": page_key, "body_class": f"page-{page_key or 'x'}",
            "page_title": title, "page_desc": desc, "canonical": canonical, "alternates": alternates,
            "alt_path": alt_path, "og_type": "website",
            "og_image": self.abs("/og-default.jpg"), "og_image_alt": self.cfg["business"]["name"],
            "json_ld": [],
            "nav": [(k, t[f"nav_{k}"], route(k, lang)) for k in NAV_KEYS],
            "wa_general_url": self.wa_url(t["wa_general"]),
            **paths,
        }
        ctx.update(extra)
        return ctx

    def _render(self, template: str, ctx: dict) -> str:
        return self.env.get_template(template).render(**ctx)

    def _title(self, lang: str, key: str) -> tuple[str, str]:
        title, desc = PAGE_META[key][lang]
        if key == "home":
            return title, desc
        return f"{title} | {self.cfg['business']['name']}", desc

    def build(self) -> list[str]:
        self._prepare_out()
        self._process_images()
        views = {lang: [self.view(p, lang) for p in self.products] for lang in LANGS}
        for lang in LANGS:
            other = "en" if lang == "it" else "it"
            self._home(lang, other, views[lang])
            self._shop(lang, other, views[lang])
            for key in CONTENT_PAGES:
                self._content_page(lang, other, key)
            for v in views[lang]:
                self._product_page(lang, other, v)
        self._not_found()
        self._sitemap()
        self._robots()
        return self.written

    def _home(self, lang, other, views):
        path, alt = route("home", lang), route("home", other)
        title, desc = self._title(lang, "home")
        org = {"@context": "https://schema.org", "@type": "Organization", "name": self.cfg["business"]["name"],
               "url": self.abs("/"), "address": {"@type": "PostalAddress", "addressLocality": self.cfg["business"]["city"], "addressCountry": "IT"}}
        if self.cfg["business"]["instagram_url"]:
            org["sameAs"] = [self.cfg["business"]["instagram_url"]]
        ctx = self._base_ctx(lang, "home", path, alt, title, desc, home_path=path,
                             featured=views[:6], json_ld=[_json_ld(org)])
        self._write(path, self._render("home.html", ctx))

    def _shop(self, lang, other, views):
        t = STRINGS[lang]
        path, alt = route("shop", lang), route("shop", other)
        title, desc = self._title(lang, "shop")
        bands = [(k, self.band_label(k, lang)) for k in BAND_ORDER if any(v["band"] == k for v in views)]
        has_gi = any(v["gi"] for v in views)
        cats = sorted({v["p"].category for v in views if v["p"].category})
        ctx = self._base_ctx(lang, "shop", path, alt, title, desc, home_path=route("home", lang),
                             page_heading=PAGE_META["shop"][lang][0], items=views, bands=bands, has_gi=has_gi,
                             categories=[(c, self.category_label(c, lang)) for c in cats])
        self._write(path, self._render("shop.html", ctx))

    def _content_page(self, lang, other, key):
        path, alt = route(key, lang), route(key, other)
        title, desc = self._title(lang, key)
        ctx = self._base_ctx(lang, key, path, alt, title, desc, home_path=route("home", lang),
                             page_heading=PAGE_META[key][lang][0], content_template=f"content/{key}.{lang}.html")
        self._write(path, self._render("page.html", ctx))

    def _product_page(self, lang, other, v):
        p = v["p"]
        path, alt = v["url"], route("product", other, p.slug)
        title = f"{v['name']} | {self.cfg['business']['name']}"
        desc = v["desc"]
        ctx = self._base_ctx(lang, "product", path, alt, title, desc, home_path=route("home", lang),
                             product=v, og_type="product", og_image=v["images"][0]["og"], og_image_alt=v["images"][0]["alt"],
                             json_ld=[_json_ld(self.product_json_ld(v))])
        self._write(path, self._render("product.html", ctx))

    def _not_found(self):
        ctx = self._base_ctx("it", "", "", route("home", "en"), "404 | " + self.cfg["business"]["name"], "",
                             home_path=route("home", "it"), noindex=True)
        self._write("/404.html", self._render("notfound.html", ctx))

    # ---- sitemap and robots --------------------------------------------------------------------
    def _sitemap(self):
        pairs = [(route(k, "it"), route(k, "en")) for k in PAGES]
        pairs += [(route("product", "it", p.slug), route("product", "en", p.slug)) for p in self.products]
        rows = []
        for it, en in pairs:
            for loc in (it, en):
                rows.append(
                    f"  <url>\n    <loc>{escape(self.abs(loc))}</loc>\n"
                    f'    <xhtml:link rel="alternate" hreflang="it" href="{escape(self.abs(it))}"/>\n'
                    f'    <xhtml:link rel="alternate" hreflang="en" href="{escape(self.abs(en))}"/>\n  </url>'
                )
        xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
               + "\n".join(rows) + "\n</urlset>\n")
        (self.out / "sitemap.xml").write_text(xml, encoding="utf-8")

    def _robots(self):
        if self.preview:
            text = "User-agent: *\nDisallow: /\n"
        else:
            text = f"User-agent: *\nAllow: /\n\nSitemap: {self.base_url}/sitemap.xml\n"
        (self.out / "robots.txt").write_text(text, encoding="utf-8")


def build_site(products, cfg, out_dir, photos_dir, preview=False) -> list[str]:
    return SiteBuilder(products, cfg, out_dir, photos_dir, preview).build()
