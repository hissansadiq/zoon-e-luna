"""Load site.toml, fill defaults, derive base_path. Needs Python 3.11+ (tomllib)."""
from __future__ import annotations

import copy
import tomllib
from pathlib import Path
from urllib.parse import urlparse

PLACEHOLDER = "[TO BE FILLED]"
ANALYTICS_PROVIDERS = ("none", "goatcounter", "cloudflare")

DEFAULTS = {
    "business": {
        "name": "Zoon e Luna", "legal_name": PLACEHOLDER, "vat_number": PLACEHOLDER,
        "address": PLACEHOLDER, "email": PLACEHOLDER, "pec": "", "city": "Napoli",
        "country_it": "Italia", "country_en": "Italy", "instagram_url": "",
    },
    "whatsapp": {"number": ""},
    "site": {"base_url": "https://example.com", "shipping_from": "Napoli"},
    "analytics": {"provider": "none", "goatcounter_code": "", "cloudflare_token": ""},
    "categories": {},
    "terms": {},
    "shop": {"band_edges": [50, 100]},
    "channels": {"etsy": False},
    "video": {"voice": "brand", "founder_name": "Hissan", "ai_voice": True},
}


class ConfigError(ValueError):
    pass


def _merge(base: dict, extra: dict) -> dict:
    out = copy.deepcopy(base)
    for key, value in extra.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _merge(out[key], value)
        else:
            out[key] = value
    return out


def load_config(path, base_url: str | None = None) -> dict:
    path = Path(path)
    data = {}
    if path.exists():
        with open(path, "rb") as fh:
            data = tomllib.load(fh)
    cfg = _merge(DEFAULTS, data)
    if base_url:
        cfg["site"]["base_url"] = base_url
    url = cfg["site"]["base_url"].strip().rstrip("/")
    cfg["site"]["base_url"] = url
    cfg["site"]["base_path"] = urlparse(url).path.rstrip("/")

    a = cfg["analytics"]
    if a["provider"] not in ANALYTICS_PROVIDERS:
        raise ConfigError(f"analytics.provider must be one of {', '.join(ANALYTICS_PROVIDERS)}")
    if a["provider"] == "goatcounter" and not a["goatcounter_code"]:
        raise ConfigError("analytics.provider=goatcounter needs goatcounter_code")
    if a["provider"] == "cloudflare" and not a["cloudflare_token"]:
        raise ConfigError("analytics.provider=cloudflare needs cloudflare_token")
    edges = cfg["shop"]["band_edges"]
    if not (isinstance(edges, list) and len(edges) == 2 and 0 < edges[0] < edges[1]):
        raise ConfigError("shop.band_edges must be two rising numbers, e.g. [50, 100]")
    if cfg["video"]["voice"] not in ("brand", "founder"):
        raise ConfigError("video.voice must be 'brand' or 'founder' (never an artisan, customer or invented person)")
    cfg["whatsapp"]["number"] = "".join(ch for ch in str(cfg["whatsapp"]["number"]) if ch.isdigit())
    return cfg


def unfilled(cfg: dict) -> list[str]:
    """Settings still holding the placeholder, for build warnings."""
    out = [f"business.{k}" for k, v in cfg["business"].items() if PLACEHOLDER in str(v)]
    if not cfg["whatsapp"]["number"]:
        out.append("whatsapp.number")
    return out
