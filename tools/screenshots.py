"""Take Home / Shop / Product screenshots at iPhone and desktop size, in Italian and English.

Usage:  python tools/screenshots.py
Builds the PREVIEW site (drafts included) into out/preview, serves it locally, saves PNGs in docs/screenshots/.
Needs: pip install -r requirements-dev.txt  (Playwright and a Chromium browser)
"""
import functools
import http.server
import os
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

from playwright.sync_api import sync_playwright  # noqa: E402

PORT = 8765
BASE = f"http://localhost:{PORT}"
OUT = ROOT / "docs" / "screenshots"
PRODUCT_SLUG = os.environ.get("ZEL_SHOT_SKU", "zl-sample-003").lower()
GI_SLUG = os.environ.get("ZEL_SHOT_GI_SKU", "zl-sample-005").lower()
PAGES = {
    "home": {"it": "/", "en": "/en/"},
    "shop": {"it": "/negozio/", "en": "/en/shop/"},
    "product": {"it": f"/prodotto/{PRODUCT_SLUG}/", "en": f"/en/product/{PRODUCT_SLUG}/"},
    "product-gi": {"it": f"/prodotto/{GI_SLUG}/", "en": f"/en/product/{GI_SLUG}/"},
    "guide": {"it": "/come-riconoscere-la-vera-pashmina/", "en": "/en/how-to-tell-real-pashmina/"},
}
ONLY_375 = {("home", "it"), ("shop", "it"), ("product-gi", "it"), ("guide", "it")}   # the 375px Italian set
SKIP_ELSEWHERE = {"guide"}   # the guide is only shot at 375px


def serve(directory):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    handler = functools.partial(Quiet, directory=str(directory))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def scroll_through(page):
    """Scroll to the bottom in steps so lazy-loaded images load, then return to the top."""
    height = page.evaluate("document.documentElement.scrollHeight")
    for y in range(0, height, 500):
        page.evaluate(f"window.scrollTo(0, {y})")
        page.wait_for_timeout(60)
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_load_state("networkidle")


def main():
    code = build.main(["--preview", "--base-url", BASE])
    if code:
        return code
    OUT.mkdir(parents=True, exist_ok=True)
    httpd = serve(ROOT / "out" / "preview")
    exe = os.environ.get("CHROMIUM_PATH")  # optional; Playwright finds its own browser otherwise
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        devices = {
            "iphone": dict(pw.devices["iPhone 14"]),
            "desktop": {"viewport": {"width": 1440, "height": 900}, "device_scale_factor": 2},
            "375": {"viewport": {"width": 375, "height": 812}, "device_scale_factor": 2, "is_mobile": True, "has_touch": True},
        }
        for device, options in devices.items():
            ctx = browser.new_context(**options)
            page = ctx.new_page()
            for name, langs in PAGES.items():
                for lang, path in langs.items():
                    if device == "375" and (name, lang) not in ONLY_375:
                        continue
                    if device != "375" and name in SKIP_ELSEWHERE:
                        continue
                    page.goto(BASE + path, wait_until="networkidle")
                    scroll_through(page)
                    file = OUT / f"{name}-{lang}-{device}.png"
                    page.screenshot(path=str(file), full_page=True)
                    print("saved", file.relative_to(ROOT))
            ctx.close()
        browser.close()
    httpd.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
