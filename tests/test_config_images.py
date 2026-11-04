from pathlib import Path

import pytest
from PIL import Image

from zel.config import ConfigError, load_config
from zel.i18n import PAGES, route
from zel.images import OG_SIZE, make_default_og, process_photo

ROOT = Path(__file__).resolve().parent.parent


def write_toml(tmp_path, text):
    f = tmp_path / "site.toml"
    f.write_text(text, encoding="utf-8")
    return f


def test_real_config_loads_with_safe_defaults():
    cfg = load_config(ROOT / "site.toml")
    assert cfg["business"]["name"] == "Zoon e Luna"
    assert cfg["analytics"]["provider"] == "none"          # analytics off by default
    assert "[TO BE FILLED]" in cfg["business"]["vat_number"]
    assert "[TO BE FILLED]" in cfg["business"]["address"]
    assert cfg["whatsapp"]["number"] == ""                 # never invent a number


@pytest.mark.parametrize(
    "base_url,expected",
    [
        ("https://hissansadiq.github.io/zoon-e-luna/", "/zoon-e-luna"),
        ("https://hissansadiq.github.io/zoon-e-luna", "/zoon-e-luna"),
        ("https://example.com", ""),
        ("http://localhost:8000/", ""),
    ],
)
def test_base_path_comes_from_base_url(tmp_path, base_url, expected):
    f = write_toml(tmp_path, f'[site]\nbase_url = "{base_url}"\n')
    cfg = load_config(f)
    assert cfg["site"]["base_path"] == expected
    assert not cfg["site"]["base_url"].endswith("/")


def test_cli_base_url_override(tmp_path):
    f = write_toml(tmp_path, '[site]\nbase_url = "https://a.example/x"\n')
    cfg = load_config(f, base_url="http://localhost:9000")
    assert cfg["site"]["base_url"] == "http://localhost:9000" and cfg["site"]["base_path"] == ""


def test_analytics_flag_validation(tmp_path):
    with pytest.raises(ConfigError):
        load_config(write_toml(tmp_path, '[analytics]\nprovider = "google"\n'))
    with pytest.raises(ConfigError):
        load_config(write_toml(tmp_path, '[analytics]\nprovider = "goatcounter"\n'))
    with pytest.raises(ConfigError):
        load_config(write_toml(tmp_path, '[analytics]\nprovider = "cloudflare"\n'))
    ok = load_config(write_toml(tmp_path, '[analytics]\nprovider = "goatcounter"\ngoatcounter_code = "zoon"\n'))
    assert ok["analytics"]["provider"] == "goatcounter"


def test_routes_are_symmetric_and_language_prefixed():
    assert route("home", "it") == "/" and route("home", "en") == "/en/"
    assert route("shop", "en").startswith("/en/") and not route("shop", "it").startswith("/en/")
    assert route("product", "it", "zl-1") == "/prodotto/zl-1/"
    assert route("product", "en", "zl-1") == "/en/product/zl-1/"
    for key in PAGES:
        assert route(key, "it").endswith("/") and route(key, "en").endswith("/")
    assert len({route(k, l) for k in PAGES for l in ("it", "en")}) == len(PAGES) * 2


# ---- images ------------------------------------------------------------------
def test_process_photo_makes_webp_variants_without_upscaling(tmp_path):
    src = tmp_path / "p.jpg"
    Image.new("RGB", (900, 1125), (10, 20, 80)).save(src)
    result = process_photo(src, tmp_path / "out", "p")
    assert result.widths == [400, 800]                    # 1200 would upscale a 900px source
    assert (result.src_width, result.src_height) == (900, 1125)
    for w in result.widths:
        im = Image.open(tmp_path / "out" / f"p-{w}.webp")
        assert im.width == w and im.format == "WEBP"
        assert abs(im.height - round(w * 1125 / 900)) <= 1


def test_process_photo_small_source_keeps_its_own_size(tmp_path):
    src = tmp_path / "s.jpg"
    Image.new("RGB", (300, 300), (1, 2, 3)).save(src)
    assert process_photo(src, tmp_path / "o", "s").widths == [300]


def test_og_image_is_1200_by_630(tmp_path):
    src = tmp_path / "p.jpg"
    Image.new("RGB", (1200, 1500), (10, 20, 80)).save(src)
    result = process_photo(src, tmp_path / "out", "p")
    og = Image.open(tmp_path / "out" / result.og_name)
    assert og.size == OG_SIZE == (1200, 630) and og.format == "JPEG"


def test_default_og_image(tmp_path):
    dest = tmp_path / "og.jpg"
    make_default_og(dest, "Zoon e Luna", "Kashmiri crafts")
    assert Image.open(dest).size == (1200, 630)
