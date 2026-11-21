#!/usr/bin/env python3
"""Weekly KPI report from ops/orders.csv. Standard library only.

  python ops/report.py                      this week, using today's date
  python ops/report.py --date 2026-11-20    the week containing that date

One row per piece sold. A row with an empty sku is a spend-only row (advertising money that produced no
sale yet): it adds to the campaign's spend but is not counted as a unit.
Gross margin = (price paid - landed cost - shipping cost) / price paid. Ad spend is NOT in gross margin;
it shows up in cost per sale per campaign instead.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
import tomllib
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path

HERE = Path(__file__).resolve().parent
UNIT_TARGET = 50
TARGET_DATE = date(2026, 12, 24)
MARGIN_GATE = Decimal("40")
STRANGER_GATE = Decimal("30")
KILL_ABOVE = Decimal("15")
COLUMNS = ["date", "sku", "channel", "price_paid_eur", "landed_cost_eur", "shipping_cost_eur",
           "buyer_type", "ad_campaign", "ad_spend_attributed_eur"]
ZERO = Decimal("0")
CONTACT_MSG = "Customer contact details never go in this repo. Keep them in WhatsApp."
PERSONAL_COLUMN_WORDS = ("name", "nome", "phone", "telefono", "email", "address", "indirizzo", "instagram", "handle")
_EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}")
_PHONE = re.compile(r"\+?\d(?:[ ()]?\d){6,}")  # 7 or more digits, single spaces or brackets allowed between them


class OrderError(ValueError):
    pass


@dataclass(frozen=True)
class Order:
    day: date
    sku: str
    channel: str
    paid: Decimal
    landed: Decimal
    shipping: Decimal
    buyer: str
    campaign: str
    spend: Decimal

    @property
    def is_sale(self) -> bool:
        return bool(self.sku)


@dataclass(frozen=True)
class Campaign:
    name: str
    units: int
    spend: Decimal
    cost_per_sale: Decimal | None
    kill: bool


@dataclass(frozen=True)
class Report:
    today: date
    week_start: date
    week_end: date
    units: int
    revenue: Decimal
    cost: Decimal
    margin_pct: Decimal | None
    stranger_pct: Decimal | None
    remaining: int
    week_units: int
    week_revenue: Decimal
    week_margin_pct: Decimal | None
    by_channel: dict
    campaigns: list


@dataclass(frozen=True)
class Gate:
    name: str
    status: str
    detail: str


# ---- loading -------------------------------------------------------------------------------------
def _num(raw, field, line, required):
    raw = (raw or "").strip()
    if not raw:
        if required:
            raise OrderError(f"orders.csv line {line}: '{field}' is required for a sale")
        return ZERO
    try:
        value = Decimal(raw)
    except InvalidOperation:
        raise OrderError(f"orders.csv line {line}: '{field}' is not a number: {raw!r}") from None
    if value < 0:
        raise OrderError(f"orders.csv line {line}: '{field}' cannot be negative: {raw!r}")
    return value


def load_orders(path) -> list[Order]:
    orders = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        for col in reader.fieldnames or []:
            if any(w in col.lower().replace("-", "") for w in PERSONAL_COLUMN_WORDS):
                raise OrderError(f"orders.csv: column '{col}' looks like personal data. {CONTACT_MSG}")
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise OrderError(f"orders.csv: missing columns: {', '.join(missing)}")
        for line, row in enumerate(reader, start=2):
            if not any((v or "").strip() for v in row.values()):
                continue
            for col, value in row.items():
                if _EMAIL.search(value or "") or _PHONE.search(value or ""):
                    # never echo the value: it would put the contact detail in a terminal or log
                    raise OrderError(f"orders.csv line {line}, column '{col}': {CONTACT_MSG}")
            sale = bool((row["sku"] or "").strip())
            try:
                day = datetime.strptime((row["date"] or "").strip(), "%Y-%m-%d").date()
            except ValueError:
                raise OrderError(f"orders.csv line {line}: 'date' must look like 2026-11-24, got {row['date']!r}") from None
            buyer = (row["buyer_type"] or "").strip().lower()
            if sale and buyer not in ("warm", "stranger"):
                raise OrderError(f"orders.csv line {line}: 'buyer_type' must be warm or stranger, got {row['buyer_type']!r}")
            orders.append(Order(
                day=day, sku=(row["sku"] or "").strip(), channel=(row["channel"] or "").strip().lower(),
                paid=_num(row["price_paid_eur"], "price_paid_eur", line, sale),
                landed=_num(row["landed_cost_eur"], "landed_cost_eur", line, sale),
                shipping=_num(row["shipping_cost_eur"], "shipping_cost_eur", line, False),
                buyer=buyer, campaign=(row["ad_campaign"] or "").strip(),
                spend=_num(row["ad_spend_attributed_eur"], "ad_spend_attributed_eur", line, False),
            ))
    return orders


# ---- maths --------------------------------------------------------------------------------------
def _pct(part: Decimal, whole: Decimal):
    if whole == 0:
        return None
    return (part * 100 / whole).quantize(Decimal("0.1"))


def compute(orders: list[Order], today: date) -> Report:
    start = today - timedelta(days=today.weekday())
    end = start + timedelta(days=6)
    sales = [o for o in orders if o.is_sale]
    week = [o for o in sales if start <= o.day <= end]

    def totals(rows):
        revenue = sum((o.paid for o in rows), ZERO)
        cost = sum((o.landed + o.shipping for o in rows), ZERO)
        return revenue, cost

    revenue, cost = totals(sales)
    week_revenue, week_cost = totals(week)
    stranger = sum(1 for o in sales if o.buyer == "stranger")
    by_channel: dict = {}
    for o in sales:
        by_channel[o.channel or "unknown"] = by_channel.get(o.channel or "unknown", 0) + 1

    names = sorted({o.campaign for o in orders if o.campaign})
    campaigns = []
    for name in names:
        rows = [o for o in orders if o.campaign == name]
        units = sum(1 for o in rows if o.is_sale)
        spend = sum((o.spend for o in rows), ZERO)
        if units:
            cps = (spend / units).quantize(Decimal("0.01"))
            kill = cps > KILL_ABOVE
        else:
            cps, kill = None, spend > 0
        campaigns.append(Campaign(name, units, spend, cps, kill))

    return Report(
        today=today, week_start=start, week_end=end, units=len(sales), revenue=revenue, cost=cost,
        margin_pct=_pct(revenue - cost, revenue), stranger_pct=_pct(Decimal(stranger), Decimal(len(sales))),
        remaining=max(UNIT_TARGET - len(sales), 0), week_units=len(week), week_revenue=week_revenue,
        week_margin_pct=_pct(week_revenue - week_cost, week_revenue), by_channel=by_channel, campaigns=campaigns,
    )


def gates(r: Report, popup_success: bool) -> list[Gate]:
    def status(ok):
        return "PASS" if ok else "FAIL"

    margin_ok = r.margin_pct is not None and r.margin_pct >= MARGIN_GATE
    stranger_ok = r.stranger_pct is not None and r.stranger_pct >= STRANGER_GATE
    return [
        Gate("50+ units sold", status(r.units >= UNIT_TARGET), f"{r.units} / {UNIT_TARGET}"),
        Gate("Gross margin >= 40%", status(margin_ok), "n/a" if r.margin_pct is None else f"{r.margin_pct}%"),
        Gate(">= 30% stranger buyers", status(stranger_ok), "n/a" if r.stranger_pct is None else f"{r.stranger_pct}%"),
        Gate("One successful pop-up (manual flag)", status(popup_success), "set in ops/phase2_flags.toml"),
    ]


# ---- output --------------------------------------------------------------------------------------
def _pct_text(value):
    return "n/a" if value is None else f"{value}%"


def format_report(r: Report, gate_rows: list[Gate]) -> str:
    iso = r.week_start.isocalendar()
    days_left = (TARGET_DATE - r.today).days
    lines = [
        f"ZOON E LUNA WEEKLY REPORT   {r.today}",
        "=" * 64,
        f"Units sold vs target : {r.units} / {UNIT_TARGET}   ({r.remaining} to go, "
        f"{max(days_left, 0)} days to {TARGET_DATE})",
        f"This week            : week {iso.year}-W{iso.week:02d} ({r.week_start} to {r.week_end})",
        f"  units              : {r.week_units}",
        f"  revenue            : EUR {r.week_revenue}",
        f"  gross margin       : {_pct_text(r.week_margin_pct)}",
        f"All time             : revenue EUR {r.revenue}, gross margin {_pct_text(r.margin_pct)}, "
        f"stranger buyers {_pct_text(r.stranger_pct)}",
    ]
    if r.by_channel:
        lines.append("Units by channel     : " + ", ".join(f"{k} {v}" for k, v in sorted(r.by_channel.items())))
    lines += ["", "Cost per sale by ad campaign (flagged above EUR 15)", "-" * 64]
    if not r.campaigns:
        lines.append("  no campaigns recorded")
    for c in r.campaigns:
        cps = "no sales" if c.cost_per_sale is None else f"EUR {c.cost_per_sale}"
        flag = "   KILL" if c.kill else ""
        lines.append(f"  {c.name:<24} spend EUR {c.spend:<8} sales {c.units:<4} per sale {cps}{flag}")
    lines += ["", "Phase 2 gates (physical shop)", "-" * 64]
    for g in gate_rows:
        lines.append(f"  {g.status:<5} {g.name:<40} {g.detail}")
    lines.append(f"  Overall: {'ALL GATES PASS' if all(g.status == 'PASS' for g in gate_rows) else 'NOT YET'}")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--orders", default=str(HERE / "orders.csv"))
    ap.add_argument("--flags", default=str(HERE / "phase2_flags.toml"))
    ap.add_argument("--date", default=None, help="report for the week containing this date (YYYY-MM-DD)")
    args = ap.parse_args(argv)
    try:
        today = datetime.strptime(args.date, "%Y-%m-%d").date() if args.date else date.today()
        orders = load_orders(args.orders)
    except (OrderError, ValueError, FileNotFoundError) as exc:
        print(f"REPORT FAILED: {exc}", file=sys.stderr)
        return 2
    popup = False
    if Path(args.flags).exists():
        with open(args.flags, "rb") as fh:
            popup = bool(tomllib.load(fh).get("popup_success", False))
    r = compute(orders, today)
    print(format_report(r, gates(r, popup)), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
