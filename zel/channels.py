"""Channel content generator: python build.py --channels

Writes out/channels/<sku>/ with ready-to-paste text for Vinted, Subito, Instagram (IT, EN),
video scripts (IT, EN) and WhatsApp Status. Everything is built only from public catalogue fields:
landed cost and internal notes are never read here. Every generated file passes the honest-labelling lint.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from .catalogue import Product
from .guards import PLACEHOLDER, lint_text
from .i18n import STRINGS, TECHNIQUE_KEYS, translate_terms
from .pronunciation import apply_respellings, write_pls
from .site import fmt_eur

ETSY_TITLE_MAX = 140   # characters. Checked against current Etsy guides in Nov 2026, re-check in your Etsy seller help.
ETSY_TAGS_MAX = 13     # tags per listing
ETSY_TAG_LEN = 20      # characters per tag
VINTED_TITLE_MAX = 50  # conservative: kept short so it fits Vinted and Subito whatever the current site limit is
WORDS_PER_SECOND = 2.5  # spoken pace used to size voiceovers for text-to-speech
VIDEO_MIN_S, VIDEO_MAX_S = 20, 30
VIDEO_SHOT_TOTAL_S = 25

ETSY_FILE = "etsy.txt"   # only written when [channels] etsy = true in site.toml (off by default)
FILES = (
    "vinted.txt", "subito.txt", "instagram_it.txt", "instagram_en.txt",
    "video_script_it.txt", "video_script_en.txt", "whatsapp_status.txt",
)
AI_LABEL = "Voce generata con AI / AI-generated voice"   # last line of every caption that goes with an AI-voiced video
CRAFT_TECHNIQUES = ("sozni", "aari", "kani", "papier-mache")  # the only ones we describe as handmade


class ChannelError(ValueError):
    pass


# ---- small helpers -------------------------------------------------------------------------
def _clip(text: str, limit: int) -> str:
    """Cut at a word boundary so the result is at most `limit` characters."""
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0]
    return (cut or text[:limit]).rstrip(" ,;:-|")


def _tr(text: str, cfg: dict, lang: str) -> str:
    return translate_terms(text, cfg["terms"], lang)


def _technique(p: Product, lang: str) -> str:
    key = TECHNIQUE_KEYS.get(p.technique)
    return STRINGS[lang][key] if key else ""


def _size(p: Product, lang: str = "en") -> str:
    return f"{p.dimensions_cm.replace('x', ' x ')} cm" if p.dimensions_cm else ""


def _material_line(p: Product, cfg: dict, lang: str) -> str:
    """Material with its composition on the SAME line, so a blend line always carries 'pashmina blend'."""
    mat = _tr(p.material, cfg, lang)
    comp = _tr(p.composition_pct, cfg, lang)
    if mat and comp:
        return f"{mat} ({comp})"
    return mat or comp


def _real_cert_ref(p: Product) -> str:
    ref = p.gi_cert_ref.strip()
    return ref if p.gi_certified and ref and PLACEHOLDER not in ref.upper() and "TO BE FILLED" not in ref.upper() else ""


def _city(cfg: dict, lang: str) -> str:
    city = cfg["site"]["shipping_from"]
    return "Naples" if lang == "en" and city.lower() == "napoli" else city


def _is_handmade(p: Product) -> bool:
    return p.technique in CRAFT_TECHNIQUES


def _is_object(p: Product) -> bool:
    return p.category == "papier-mache" or p.technique == "papier-mache"


def _is_blend(p: Product) -> bool:
    text = " ".join((p.name_en, p.name_it, p.desc_en, p.desc_it, p.material)).lower()
    return (not p.gi_certified) and bool(re.search(r"pashmina\s+blend|misto\s+pashmina", text))


_TECH_WORD = {"sozni": "sozni", "aari": "aari", "kani": "kani", "papier-mache": "papier mache"}


def _plain(text: str) -> str:
    text = unicodedata.normalize("NFD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[\s\-]+", " ", text.lower())


def _name_has_technique(p: Product, lang: str) -> bool:
    """True when the product name already says the technique, so the voiceover must not repeat it."""
    word = _TECH_WORD.get(p.technique)
    return bool(word) and word in _plain(p.name(lang))


def _clean_for_speech(text: str) -> str:
    text = re.sub(r"\s*\([^)]*\)", "", text)          # drops "(SAMPLE)" and any other bracketed aside
    text = re.sub(r"[#*_<>\[\]()]", "", text)
    return " ".join(text.split())


def _first_sentence(text: str) -> str:
    m = re.match(r"(.+?[.!?])(\s|$)", text.strip())
    return (m.group(1) if m else text.strip())


def _uniq(items):
    seen, out = set(), []
    for item in items:
        key = item.lower()
        if item and key not in seen:
            seen.add(key)
            out.append(item)
    return out


# ---- Etsy -----------------------------------------------------------------------------------
@dataclass(frozen=True)
class EtsyListing:
    title: str
    tags: list
    description: str


CATEGORY_TAGS_EN = {
    "stole": ["kashmiri stole", "wool stole", "stole for women"],
    "muffler": ["wool muffler", "kashmiri muffler", "winter scarf"],
    "papier-mache": ["papier mache", "kashmiri decor", "home decor"],
}
TECHNIQUE_TAGS_EN = {
    "sozni": ["sozni embroidery", "hand embroidered"],
    "aari": ["aari embroidery", "hand embroidered"],
    "kani": ["kani weave", "handwoven"],
    "papier-mache": ["papier mache craft"],
}


def _tag(raw: str) -> str:
    return re.sub(r"[^a-z0-9 '\-]", "", raw.lower()).strip(" -'")


def etsy_listing(p: Product, cfg: dict) -> EtsyListing:
    name = p.name_en
    parts = [name]
    extras = []
    if p.material and p.material.lower() not in name.lower():
        extras.append(p.material)
    tech = _technique(p, "en")
    if tech and tech.lower() not in name.lower():
        extras.append(tech)
    if p.origin_region:
        extras.append(f"Handmade in {p.origin_region}" if _is_handmade(p) else f"From {p.origin_region}")
    title = _clip(name, ETSY_TITLE_MAX)
    for extra in extras:
        candidate = " | ".join(parts + [extra])
        if len(candidate) > ETSY_TITLE_MAX:
            break
        parts.append(extra)
        title = candidate

    cands = list(CATEGORY_TAGS_EN.get(p.category, [f"kashmiri {p.category}"] if p.category else []))
    cands += TECHNIQUE_TAGS_EN.get(p.technique, [])
    if p.gi_certified:
        cands += ["pashmina", "kashmir pashmina", "pashmina stole" if p.category == "stole" else "pashmina gift", "gi certified"]
    elif _is_blend(p):
        cands.append("pashmina blend")
    material = p.material.lower()
    if p.gi_certified or "pashmina" not in material:
        cands.append(material)
    if p.origin_region:
        cands.append(f"made in {p.origin_region}")
    cands += ["kashmiri craft", "christmas gift", "gift for her"]
    tags = []
    for raw in cands:
        t = _tag(raw)
        if t and len(t) <= ETSY_TAG_LEN and not lint_text(t, p.gi_certified, p.composition_pct):
            tags.append(t)
    tags = _uniq(tags)[:ETSY_TAGS_MAX]

    lines = [p.desc_en, "", "DETAILS"]
    details = [
        ("Item code", p.sku), ("Material", _material_line(p, cfg, "en")), ("Technique", tech),
        ("Size", _size(p)), ("Weight", f"{p.weight_g} g" if p.weight_g else ""),
        ("Origin", p.origin_region), ("Care", p.care_en),
    ]
    lines += [f"- {label}: {value}" for label, value in details if value]
    lines.append("")
    ref = _real_cert_ref(p)
    if p.gi_certified:
        lines.append("This piece is GI certified." + (f" Certificate reference: {ref}." if ref else ""))
    else:
        lines.append("Honest labelling: what is written here is what the piece is made of.")
    lines.append(f"Shipped from {_city(cfg, 'en')}, Italy.")
    return EtsyListing(title, tags, "\n".join(lines))


def _etsy_file(p, cfg):
    e = etsy_listing(p, cfg)
    price = fmt_eur(p.price_eur, "en") if p.price_eur is not None else ""
    return (
        f"TITLE (max {ETSY_TITLE_MAX} characters, now {len(e.title)})\n{e.title}\n\n"
        f"TAGS (max {ETSY_TAGS_MAX}, each max {ETSY_TAG_LEN} characters), one per line\n" + "\n".join(e.tags) + "\n\n"
        f"DESCRIPTION\n{e.description}\n\n"
        f"LISTING PRICE: {price}\nQUANTITY: {p.stock_qty if p.stock_qty is not None else ''}\n"
    )


# ---- Vinted and Subito (Italian, short) -----------------------------------------------------------
def _it_block(p, cfg):
    tech = _technique(p, "it")
    rows = [
        ("Materiale", _material_line(p, cfg, "it")), ("Lavorazione", tech), ("Misure", _size(p)),
        ("Peso", f"{p.weight_g} g" if p.weight_g else ""), ("Cura e lavaggio", p.care_it),
    ]
    return [f"{label}: {value}" for label, value in rows if value]


def _vinted_file(p, cfg):
    price = fmt_eur(p.price_eur, "it")
    ref = _real_cert_ref(p)
    body = [p.desc_it, ""] + _it_block(p, cfg)
    if ref:
        body.append(f"Certificazione GI, riferimento: {ref}")
    body += ["Condizioni: nuovo", f"Spedizione da {_city(cfg, 'it')}.", f"Prezzo: {price}", f"Codice: {p.sku}"]
    return f"TITOLO (max {VINTED_TITLE_MAX} caratteri)\n{_clip(p.name_it, VINTED_TITLE_MAX)}\n\nDESCRIZIONE\n" + "\n".join(body) + "\n"


def _subito_file(p, cfg):
    price = fmt_eur(p.price_eur, "it")
    body = [p.desc_it, ""] + _it_block(p, cfg)
    body += ["Nuovo, mai usato.", f"Spedizione da {_city(cfg, 'it')}. Scrivimi per informazioni e foto aggiuntive.",
             f"Prezzo: {price}", f"Codice: {p.sku}"]
    return f"TITOLO (max {VINTED_TITLE_MAX} caratteri)\n{_clip(p.name_it, VINTED_TITLE_MAX)}\n\nTESTO ANNUNCIO\n" + "\n".join(body) + "\n"


def _ai_label(cfg: dict) -> list:
    """The AI-voice disclosure, as the final line of a caption (switch off with video.ai_voice = false)."""
    return ["", AI_LABEL] if cfg["video"]["ai_voice"] else []


# ---- Instagram --------------------------------------------------------------------------------------
HASHTAGS = {
    "it": {
        "base": ["#zoonEluna", "#kashmir", "#artigianato", "#idearegalo", "#regalodinatale", "#napoli", "#modainverno"],
        "origin": ["#madeinkashmir"],
        "handmade": ["#fattoamano"],
        "category": {"stole": ["#stola", "#stolalana"], "muffler": ["#sciarpa", "#sciarpalana"],
                     "papier-mache": ["#papiermache", "#decorazione"]},
        "technique": {"sozni": ["#sozni", "#ricamoamano"], "aari": ["#aari", "#ricamoamano"], "kani": ["#kani"]},
        "certified": ["#pashmina", "#pashminacertificata"],
    },
    "en": {
        "base": ["#zoonEluna", "#kashmir", "#kashmiricraft", "#giftideas", "#christmasgift", "#naples", "#italy"],
        "origin": ["#madeinkashmir"],
        "handmade": ["#handmade"],
        "category": {"stole": ["#stole", "#woolstole"], "muffler": ["#muffler", "#woolscarf"],
                     "papier-mache": ["#papiermache", "#homedecor"]},
        "technique": {"sozni": ["#sozni", "#handembroidery"], "aari": ["#aari", "#handembroidery"], "kani": ["#kani", "#handwoven"]},
        "certified": ["#pashmina", "#certifiedpashmina"],
    },
}


def _hashtags(p: Product, lang: str) -> list:
    h = HASHTAGS[lang]
    tags = list(h["base"])
    if "kashmir" in p.origin_region.lower():
        tags += h["origin"]
    if _is_handmade(p):
        tags += h["handmade"]
    tags += h["category"].get(p.category, [])
    tags += h["technique"].get(p.technique, [])
    if p.gi_certified:
        tags += h["certified"]
    return _uniq(tags)[:30]


def _instagram_file(p, cfg, lang):
    price = fmt_eur(p.price_eur, lang)
    tech = _technique(p, lang)
    facts = [x[:1].upper() + x[1:] for x in (_material_line(p, cfg, lang), tech, _size(p)) if x]
    cta = {
        "it": f"Per ordinare, scrivici su WhatsApp (link in bio) con il codice {p.sku}.",
        "en": f"To order, message us on WhatsApp (link in bio) with the code {p.sku}.",
    }[lang]
    ref = _real_cert_ref(p)
    cert = ""
    if p.gi_certified:
        cert = ("Certificazione GI" + (f", riferimento {ref}" if ref else "")) if lang == "it" else ("GI certified" + (f", reference {ref}" if ref else ""))
    parts = [p.name(lang), "", p.desc(lang), "", " | ".join(facts)]
    if cert:
        parts.append(cert)
    parts += [price, "", cta, "", " ".join(_hashtags(p, lang))]
    return "\n".join(parts + _ai_label(cfg)) + "\n"


# ---- WhatsApp status -----------------------------------------------------------------------------------
def _whatsapp_file(p, cfg):
    size = _size(p)
    it = [p.name_it, _first_sentence(p.desc_it), f"{fmt_eur(p.price_eur, 'it')}" + (f", {size}" if size else ""),
          f"Scrivimi per info, codice {p.sku}."]
    en = [p.name_en, f"{fmt_eur(p.price_eur, 'en')}. Message me for info, code {p.sku}."]
    return "\n".join(it) + "\n\n" + "\n".join(en + _ai_label(cfg)) + "\n"


# ---- Video scripts -----------------------------------------------------------------------------------------
@dataclass(frozen=True)
class VideoScript:
    shots: list        # [(seconds, text)]
    voiceover: str     # exactly what the voice says (Italian: with the respellings applied)
    seconds: float     # estimated spoken length
    words: int
    plain: str         # the same text before respelling, used for the honest-labelling lint


def estimate_seconds(text: str) -> float:
    return round(len(text.split()) / WORDS_PER_SECOND, 1)


# Who may speak: the brand ("we") or the founder ("I"). Nobody else exists in these videos.
_SPEAKER_BAN = [
    re.compile(r"[\"\u201c\u201d\u00ab\u00bb]"),                                    # a quoted speaker
    re.compile(r"\b(client[ei]|customers?|recension\w*|reviews?|testimonials?)\b", re.I),   # a customer voice
    re.compile(r"\b(ho|abbiamo|ha)\s+(ricamat\w*|tessut\w*|cucit\w*|intrecciat\w*|dipint\w*|realizzat\w*|fatt\w*)", re.I),
    re.compile(r"\b(i|we|he|she)\s+(embroidered|wove|stitched|painted|crafted|made|handmade|hand-made)\b", re.I),
]


def lint_voiceover(text: str) -> list:
    """Return the offending fragments. The voice is the brand or the founder, never an artisan, a customer
    or anyone else, so a voiceover with a quote, a customer or review voice, or a first-person craft claim fails."""
    bad = []
    for pattern in _SPEAKER_BAN:
        bad += [m.group(0) for m in pattern.finditer(text)]
    return bad


_COMMON = {
    "en": {
        "origin_material": "Made in {origin}, in {material}.", "origin": "Made in {origin}.", "material": "Made in {material}.",
        "technique": {"sozni": "Finished with sozni embroidery.", "aari": "Finished with aari embroidery.",
                      "kani": "Woven in the kani technique.", "papier-mache": "A papier-mache piece from Kashmir."},
        "size": "It measures {size}.", "care": "Care: {care}",
        "certified": "GI certified, and the certificate reference is on the page.",
        "fillers": ["Photographed exactly as it is, so what you see is what arrives.",
                    "Every detail is on the page: size, composition and care.",
                    "No tricks, and no invented claims."],
        "ship": "It ships from {city}, Italy.",
        "price": "It costs {price}.", "unit_by": "by", "cm": "centimetres",
        "price_text": lambda v: f"{int(v)} euros" if v == int(v) else f"{v} euros",
        "brand": {"intro": "", "sign": "Zoon e Luna.", "honest": "We label honestly: what we write is what it is.",
                  "ask": "Ask us for extra photos or a short video before you decide.", "cta": "Message us on WhatsApp to order."},
        "founder": {"intro": "I am {name}, from Zoon e Luna.", "sign": "", "honest": "I label honestly: what I write is what it is.",
                    "ask": "Ask me for extra photos or a short video before you decide.", "cta": "Message me on WhatsApp to order."},
    },
    "it": {
        "origin_material": "Nasce in {origin}, ed è in {material}.", "origin": "Nasce in {origin}.", "material": "È in {material}.",
        "technique": {"sozni": "Ha un ricamo sozni.", "aari": "Ha un ricamo aari.",
                      "kani": "È una tessitura kani.", "papier-mache": "Un pezzo in papier-mâché del Kashmir."},
        "size": "Misura {size}.", "care": "Per la cura: {care}",
        "certified": "Ha la certificazione GI: il riferimento del certificato è nella scheda prodotto.",
        "fillers": ["Quello che vedi in foto è esattamente quello che ti arriva.",
                    "Nella scheda trovi tutto: misure, composizione, cura e lavaggio.",
                    "Niente trucchi, niente promesse inventate."],
        "ship": "Parte da {city}.",
        "price": "Costa {price}.", "unit_by": "per", "cm": "centimetri",
        "price_text": lambda v: f"{int(v)} euro" if v == int(v) else f"{v} euro",
        "brand": {"intro": "", "sign": "Zoon e Luna.", "honest": "In etichetta scriviamo solo quello che c\u2019è davvero.",
                  "ask": "Chiedici altre foto o un breve video prima di decidere.", "cta": "Scrivici su WhatsApp per ordinare."},
        "founder": {"intro": "Sono {name}, di Zoon e Luna.", "sign": "", "honest": "In etichetta scrivo solo quello che c\u2019è davvero.",
                    "ask": "Chiedimi altre foto o un breve video prima di decidere.", "cta": "Scrivimi su WhatsApp per ordinare."},
    },
}
MIN_WORDS = int(VIDEO_MIN_S * WORDS_PER_SECOND) + 4    # 54 words, about 21.6 s: clear margin above 20 s
MAX_WORDS = int(VIDEO_MAX_S * WORDS_PER_SECOND) - 4    # 71 words, about 28.4 s: clear margin below 30 s


def _voiceover(p: Product, lang: str, cfg: dict) -> str:
    v = _COMMON[lang]
    who = v[cfg["video"]["voice"]]
    name = _clean_for_speech(p.name(lang))
    material = _clean_for_speech(_tr(p.material, cfg, lang))
    origin = p.origin_region
    size = ""
    if p.dimensions_cm:
        size = _clean_for_speech(p.dimensions_cm.replace("x", f" {v['unit_by']} ")) + f" {v['cm']}"
    care = _clean_for_speech(_first_sentence(p.care(lang)))
    care = care[:1].lower() + care[1:]
    price = v["price"].format(price=v["price_text"](p.price_eur)) if p.price_eur is not None else ""
    if origin and material:
        om = v["origin_material"].format(origin=origin, material=material)
    elif origin:
        om = v["origin"].format(origin=origin)
    else:
        om = v["material"].format(material=material) if material else ""

    slots = {  # narrative order -> sentence ('' when the field is empty)
        "intro": who["intro"].format(name=cfg["video"]["founder_name"]),
        "name": f"{name}.",
        "om": om,
        "technique": "" if _name_has_technique(p, lang) else v["technique"].get(p.technique, ""),
        "size": v["size"].format(size=size) if size else "",
        "care": v["care"].format(care=care) if care and len(care.split()) <= 14 else "",
        "honest": v["certified"] if p.gi_certified else who["honest"],
        "f0": v["fillers"][0], "f1": v["fillers"][1], "f2": v["fillers"][2],
        "f3": who["ask"], "f4": v["ship"].format(city=_city(cfg, lang)),
        "price": price,
        "cta": who["cta"],
        "sign": who["sign"],
    }
    bad = lint_voiceover(" ".join(slots.values()))   # every candidate sentence, chosen or not
    if bad:
        raise ChannelError(f"{p.sku} voiceover ({lang}) must speak only as the brand or the founder: {bad[0]!r}")
    chosen = {"intro", "name", "price", "cta", "sign"}
    words = sum(len(slots[k].split()) for k in chosen)
    for key in ["om", "technique", "size", "honest", "care", "f0", "f1", "f2", "f3", "f4"]:
        if words >= MIN_WORDS:
            break
        n = len(slots[key].split())
        if slots[key] and words + n <= MAX_WORDS:
            chosen.add(key)
            words += n
    return " ".join(slots[k] for k in slots if k in chosen and slots[k])


SHOTS = {
    "en": {
        "textile": [
            (3, "HOOK: close-up of {detail}, slow push-in, natural window light. On screen: the product name."),
            (5, "Full piece unfolded and held up so the size is clear{size}."),
            (6, "Macro of the texture and the edge of the fabric, hand moving slowly across it."),
            (5, "Draped over the shoulders or over a chair, so the movement of the fabric shows."),
            (6, "Label or tag in frame, then end card: price {price}, 'Order on WhatsApp', code {sku}."),
        ],
        "object": [
            (3, "HOOK: close-up of {detail}, slow push-in, natural window light. On screen: the product name."),
            (5, "The whole piece on a neutral surface, hand for scale{size}."),
            (6, "Macro of the surface and the decoration, slow pan."),
            (5, "Hands turn the piece to show every side, then the underside."),
            (6, "Label or tag in frame, then end card: price {price}, 'Order on WhatsApp', code {sku}."),
        ],
        "detail_tech": "the {tech} detail", "detail_plain": "the weave and the edge of the piece", "size": " ({size})",
        "words": "WORDS: {w}, ESTIMATED DURATION: {s} s (target 20 to 30 s)",
        "head": "VIDEO SCRIPT (EN)", "length": "Target length: {s} s, vertical 9:16 (Reels, Stories, WhatsApp Status).",
        "voice_brand": "Voice: brand. Zoon e Luna speaks in the first person plural. Never an artisan, a customer or any other person.",
        "voice_founder": "Voice: founder. {name} speaks in the first person. Never an artisan, a customer or any other person.",
        "model": "ElevenLabs voice and model for English: not decided yet (see README). Italian respellings are not applied here.",
        "label": "Caption: end it with \"{label}\" and switch on Instagram's AI label when you post.",
        "shots": "SHOT LIST", "vo": "VOICEOVER (ElevenLabs text-to-speech, {w} words, about {s} s)",
        "note": "Paste only the VOICEOVER text into the text-to-speech tool. Check the generated audio runs 20 to 30 seconds.",
    },
    "it": {
        "textile": [
            (3, "APERTURA: primo piano {detail}, lento avvicinamento, luce naturale da finestra. In sovrimpressione: il nome del prodotto."),
            (5, "Il pezzo intero aperto e sollevato, così si capisce la misura{size}."),
            (6, "Macro della trama e del bordo del tessuto, la mano scorre lenta."),
            (5, "Appoggiato sulle spalle o su una sedia, per mostrare la caduta del tessuto."),
            (6, "Etichetta in primo piano, poi cartello finale: prezzo {price}, «Ordina su WhatsApp», codice {sku}."),
        ],
        "object": [
            (3, "APERTURA: primo piano {detail}, lento avvicinamento, luce naturale da finestra. In sovrimpressione: il nome del prodotto."),
            (5, "Il pezzo intero su una superficie neutra, con una mano accanto per dare la proporzione{size}."),
            (6, "Macro della superficie e della decorazione, panoramica lenta."),
            (5, "Le mani girano il pezzo per mostrare ogni lato, poi la base."),
            (6, "Etichetta in primo piano, poi cartello finale: prezzo {price}, «Ordina su WhatsApp», codice {sku}."),
        ],
        "detail_tech": "del dettaglio di lavorazione ({tech})", "detail_plain": "della trama e del bordo del pezzo", "size": " ({size})",
        "words": "PAROLE: {w}, DURATA STIMATA: {s} s (obiettivo da 20 a 30 s)",
        "head": "COPIONE VIDEO (IT)", "length": "Durata prevista: {s} s, verticale 9:16 (Reel, Storie, Stato di WhatsApp).",
        "voice_brand": "Voce: brand. Parla Zoon e Luna in prima persona plurale. Mai un artigiano, un cliente o un\u2019altra persona.",
        "voice_founder": "Voce: fondatore. Parla {name} in prima persona. Mai un artigiano, un cliente o un\u2019altra persona.",
        "model": "Modello ElevenLabs consigliato: eleven_multilingual_v2 (provare anche eleven_v3). Dizionario di pronuncia: pronunciation_it.pls.",
        "pron": "Pronuncia: il testo della voce usa le grafie di catalogue/pronunciation.csv.",
        "label": "Didascalia: chiudila con \"{label}\" e attiva l\u2019etichetta AI di Instagram quando pubblichi.",
        "shots": "ELENCO INQUADRATURE", "vo": "VOCE FUORI CAMPO (ElevenLabs text-to-speech, {w} parole, circa {s} s)",
        "note": "Incolla in ElevenLabs solo il testo della VOCE FUORI CAMPO. Controlla che l\u2019audio generato duri da 20 a 30 secondi.",
    },
}


def video_script(p: Product, lang: str, cfg: dict, respellings=()) -> VideoScript:
    c = SHOTS[lang]
    tech = _technique(p, lang)
    detail = c["detail_tech"].format(tech=tech.lower()) if tech and p.technique != "plain" else c["detail_plain"]
    size = c["size"].format(size=_size(p)) if p.dimensions_cm else ""
    price = fmt_eur(p.price_eur, lang)
    template = c["object"] if _is_object(p) else c["textile"]
    shots = [(sec, text.format(detail=detail, size=size, price=price, sku=p.sku)) for sec, text in template]
    plain = _voiceover(p, lang, cfg)
    spoken = apply_respellings(plain, respellings) if lang == "it" else plain
    return VideoScript(shots, spoken, estimate_seconds(spoken), len(spoken.split()), plain)


def _video_file(p, cfg, lang, respellings):
    c = SHOTS[lang]
    s = video_script(p, lang, cfg, respellings)
    total = sum(sec for sec, _ in s.shots)
    rows, start = [], 0
    for i, (sec, text) in enumerate(s.shots, start=1):
        rows.append(f"{i}. {start:02d}-{start + sec:02d} s | {text}")
        start += sec
    voice = c["voice_founder" if cfg["video"]["voice"] == "founder" else "voice_brand"].format(name=cfg["video"]["founder_name"])
    top = [c["words"].format(w=s.words, s=s.seconds), f"{c['head']} - {_clean_for_speech(p.name(lang))}", voice, c["model"]]
    if "pron" in c:
        top.append(c["pron"])
    if cfg["video"]["ai_voice"]:
        top.append(c["label"].format(label=AI_LABEL))
    return (
        "\n".join(top) + f"\n{c['length'].format(s=total)}\n\n"
        f"{c['shots']}\n" + "\n".join(rows) + "\n\n"
        f"{c['vo'].format(w=s.words, s=s.seconds)}\n{s.voiceover}\n\n{c['note']}\n"
    )


# ---- public API --------------------------------------------------------------------------------------------
def render_channels(p: Product, cfg: dict, respellings=()) -> dict:
    """All channel files for one product, as {filename: text}. Raises ChannelError on a lint failure."""
    out = {
        "vinted.txt": _vinted_file(p, cfg),
        "subito.txt": _subito_file(p, cfg),
        "instagram_it.txt": _instagram_file(p, cfg, "it"),
        "instagram_en.txt": _instagram_file(p, cfg, "en"),
        "video_script_it.txt": _video_file(p, cfg, "it", respellings),
        "video_script_en.txt": _video_file(p, cfg, "en", respellings),
        "whatsapp_status.txt": _whatsapp_file(p, cfg),
    }
    if cfg["channels"]["etsy"]:
        out[ETSY_FILE] = _etsy_file(p, cfg)
    checked = dict(out)
    for lang in ("it", "en"):   # the spoken text is judged before respelling, so a respelled word cannot hide a pashmina claim
        checked[f"voiceover_{lang}"] = video_script(p, lang, cfg, respellings).plain
    for name, text in checked.items():
        bad = lint_text(text, p.gi_certified, p.composition_pct)
        if bad:
            raise ChannelError(
                f"{p.sku} {name}: honest-labelling rule broken (pashmina without certification or "
                f"'pashmina blend' + composition): {bad[0]!r}"
            )
    return out


def write_channels(products, cfg: dict, out_dir, include_draft: bool = False, respellings=()) -> list:
    wanted = [p for p in products if p.status == "live" or (include_draft and p.status == "draft")]
    rendered = {p.sku: render_channels(p, cfg, respellings) for p in wanted}   # render and lint everything before writing anything
    written = []
    for sku, files in rendered.items():
        folder = Path(out_dir) / sku
        folder.mkdir(parents=True, exist_ok=True)
        for name, text in files.items():
            path = folder / name
            path.write_text(text, encoding="utf-8")
            written.append(path)
    if respellings and rendered:
        pls = Path(out_dir) / "pronunciation_it.pls"
        write_pls(respellings, pls)
        written.append(pls)
    return written
