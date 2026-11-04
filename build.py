#!/usr/bin/env python3
"""Zoon e Luna build tool.

  python build.py                 check the guards, then build the public site into site/ (Cloudflare Pages output)
  python build.py --preview       same, but INCLUDE drafts (SAMPLE products), hidden from search engines
  python build.py --check         only run the guards
  python build.py --channels      write ready-to-paste posts into out/channels/<sku>/ (live products)
  python build.py --channels --include-draft    same, but for drafts too (to review copy before launch)

The build exits with a non-zero code, and writes nothing, if any guard fails.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from zel.catalogue import CatalogueError, load_products  # noqa: E402
from zel.config import ConfigError, load_config, unfilled  # noqa: E402
from zel.guards import check_catalogue  # noqa: E402


def parse_args(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--catalogue", default=str(ROOT / "catalogue" / "products.csv"))
    ap.add_argument("--photos", default=str(ROOT / "catalogue" / "photos"))
    ap.add_argument("--config", default=str(ROOT / "site.toml"))
    ap.add_argument("--pronunciation", default=str(ROOT / "catalogue" / "pronunciation.csv"))
    ap.add_argument("--out", default=None, help="output folder (default site/, out/preview or out/channels)")
    ap.add_argument("--base-url", default=None, help="override site.base_url, e.g. http://localhost:8000")
    ap.add_argument("--preview", action="store_true", help="include drafts, add noindex")
    ap.add_argument("--check", action="store_true", help="run the guards only")
    ap.add_argument("--channels", action="store_true", help="generate channel posts instead of the site")
    ap.add_argument("--include-draft", action="store_true", help="with --channels: also drafts")
    return ap.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    try:
        cfg = load_config(args.config, base_url=args.base_url)
        products = load_products(args.catalogue)
    except (CatalogueError, ConfigError, FileNotFoundError) as exc:
        print(f"BUILD FAILED: {exc}", file=sys.stderr)
        return 2

    violations = check_catalogue(products, args.photos)
    if violations:
        print(f"BUILD FAILED: {len(violations)} guard violation(s)", file=sys.stderr)
        for v in violations:
            print(f"  {v}", file=sys.stderr)
        return 1
    live = sum(p.status == "live" for p in products)
    print(f"Guards OK: {len(products)} products ({live} live, "
          f"{sum(p.status == 'draft' for p in products)} draft, {sum(p.status == 'sold_out' for p in products)} sold out)")
    if args.check:
        return 0

    if args.channels:
        from zel.channels import ChannelError, write_channels
        from zel.pronunciation import load_pronunciation
        out = Path(args.out) if args.out else ROOT / "out" / "channels"
        try:
            respellings = load_pronunciation(args.pronunciation) if Path(args.pronunciation).exists() else []
            written = write_channels(products, cfg, out, include_draft=args.include_draft, respellings=respellings)
        except ChannelError as exc:
            print(f"BUILD FAILED: {exc}", file=sys.stderr)
            return 1
        skus = sorted({p.parent.name for p in written if p.suffix == '.txt'})
        print(f"Wrote {len(written)} files for {len(skus)} products into {out}")
        if not skus:
            print("No live products yet. Use --include-draft to preview the posts for drafts.")
        return 0

    from zel.site import build_site
    default_out = ROOT / "out" / "preview" if args.preview else ROOT / "site"
    out = Path(args.out) if args.out else default_out
    pages = build_site(products, cfg, out, args.photos, preview=args.preview)
    print(f"Built {len(pages)} pages into {out}" + (" (PREVIEW: drafts included, noindex)" if args.preview else ""))
    todo = unfilled(cfg)
    if todo:
        print("Still to fill in site.toml: " + ", ".join(todo), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
