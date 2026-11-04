import csv
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from ops import report

COLS = ["date", "sku", "channel", "price_paid_eur", "landed_cost_eur", "shipping_cost_eur",
        "buyer_type", "ad_campaign", "ad_spend_attributed_eur"]
TODAY = date(2026, 11, 4)   # a Wednesday; ISO week Monday 2026-11-02 to Sunday 2026-11-08


def row(d="2026-11-03", sku="A", channel="instagram", paid="50", landed="20", ship="5", buyer="warm", camp="", spend=""):
    return dict(zip(COLS, [d, sku, channel, paid, landed, ship, buyer, camp, spend]))


def write(tmp_path, rows):
    f = tmp_path / "orders.csv"
    with open(f, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    return f


def run(tmp_path, rows, popup=False, today=TODAY):
    orders = report.load_orders(write(tmp_path, rows))
    return report.compute(orders, today), report.gates(report.compute(orders, today), popup)


# Hand-calculated fixture (see comments), independent of the code under test.
HAND = [
    row("2026-11-02", "A", "etsy", "69", "28", "6", "stranger", "ig-reels", "10"),   # this week
    row("2026-11-03", "B", "instagram", "45", "18", "5", "warm"),                    # this week
    row("2026-11-04", "C", "instagram", "55", "22", "5", "stranger", "ig-reels", "8"),  # this week
    row("2026-10-27", "D", "whatsapp", "29", "11", "4", "warm"),                     # last week
]


def test_cumulative_kpis_match_hand_calculation(tmp_path):
    r, _ = run(tmp_path, HAND)
    assert r.units == 4
    assert r.revenue == Decimal("198")                   # 69 + 45 + 55 + 29
    assert r.cost == Decimal("99")                       # landed 79 + shipping 20
    assert r.margin_pct == Decimal("50.0")               # (198 - 99) / 198
    assert r.stranger_pct == Decimal("50.0")             # 2 of 4
    assert r.remaining == 46


def test_weekly_kpis_use_the_iso_week_of_the_given_date(tmp_path):
    r, _ = run(tmp_path, HAND)
    assert (r.week_start, r.week_end) == (date(2026, 11, 2), date(2026, 11, 8))
    assert r.week_units == 3
    assert r.week_revenue == Decimal("169")
    assert r.week_margin_pct == Decimal("50.3")          # (169 - 84) / 169 = 50.29
    r2 = report.compute(report.load_orders(write(tmp_path, HAND)), date(2026, 10, 28))
    assert r2.week_units == 1 and r2.week_start == date(2026, 10, 26)


def test_campaign_cost_per_sale(tmp_path):
    r, _ = run(tmp_path, HAND)
    c = {x.name: x for x in r.campaigns}
    assert c["ig-reels"].units == 2 and c["ig-reels"].spend == Decimal("18")
    assert c["ig-reels"].cost_per_sale == Decimal("9.00") and not c["ig-reels"].kill


def test_kill_flag_is_strictly_above_15_euro(tmp_path):
    rows = [row(camp="at-15", spend="15.00"), row(sku="B", camp="above", spend="15.01"),
            row(sku="C", camp="below", spend="14.99")]
    r, _ = run(tmp_path, rows)
    kill = {c.name: c.kill for c in r.campaigns}
    assert kill == {"at-15": False, "above": True, "below": False}


def test_spend_without_any_sale_is_a_kill(tmp_path):
    rows = [row(), row(sku="", paid="", landed="", ship="", buyer="", camp="dead-ad", spend="12")]
    r, _ = run(tmp_path, rows)
    dead = [c for c in r.campaigns if c.name == "dead-ad"][0]
    assert dead.units == 0 and dead.kill and dead.cost_per_sale is None
    assert r.units == 1   # a spend-only row is not a unit sold


def test_spend_across_several_rows_is_summed(tmp_path):
    rows = [row(sku="A", camp="x", spend="10"), row(sku="B", camp="x", spend="10"), row(sku="C", camp="x", spend="10")]
    r, _ = run(tmp_path, rows)
    assert r.campaigns[0].cost_per_sale == Decimal("10.00")


def test_empty_file_does_not_crash(tmp_path):
    r, g = run(tmp_path, [])
    assert r.units == 0 and r.margin_pct is None and r.stranger_pct is None and r.remaining == 50
    assert [x.status for x in g] == ["FAIL"] * 4


def fifty_rows(stranger, paid, landed, ship="0"):
    return [row(d="2026-11-01", sku=f"S{i}", paid=paid, landed=landed, ship=ship,
                buyer="stranger" if i < stranger else "warm") for i in range(50)]


def test_gates_all_pass_at_exact_thresholds(tmp_path):
    # 50 units, 15 stranger = 30.0%, margin (100 - 60) / 100 = 40.0%
    _, g = run(tmp_path, fifty_rows(15, "100", "60"), popup=True)
    assert [x.status for x in g] == ["PASS"] * 4


@pytest.mark.parametrize(
    "rows,popup,failing",
    [
        (lambda: fifty_rows(15, "100", "60")[:49], True, 0),     # 49 units
        (lambda: fifty_rows(15, "100", "60.1"), True, 1),        # margin 39.9%
        (lambda: fifty_rows(14, "100", "60"), True, 2),          # 28% stranger
        (lambda: fifty_rows(15, "100", "60"), False, 3),         # no pop-up flag
    ],
)
def test_each_gate_fails_on_its_own(tmp_path, rows, popup, failing):
    _, g = run(tmp_path, rows(), popup=popup)
    statuses = [x.status for x in g]
    assert statuses[failing] == "FAIL"
    assert statuses.count("FAIL") == 1


def test_shipping_cost_counts_against_gross_margin(tmp_path):
    r, _ = run(tmp_path, [row(paid="100", landed="30", ship="30")])
    assert r.margin_pct == Decimal("40.0")


def test_bad_rows_name_the_line(tmp_path):
    for bad in (row(d="03/11/2026"), row(buyer="friend"), row(paid="abc"), row(camp="x", spend="-4")):
        with pytest.raises(report.OrderError, match="line 2"):
            report.load_orders(write(tmp_path, [bad]))


def test_text_report_has_kpis_kill_and_gate_table(tmp_path):
    rows = HAND + [row(sku="E", camp="bad-ad", spend="40")]
    orders = report.load_orders(write(tmp_path, rows))
    text = report.format_report(report.compute(orders, TODAY), report.gates(report.compute(orders, TODAY), False))
    assert "5 / 50" in text and "KILL" in text and "bad-ad" in text
    assert "ig-reels" in text
    for line in ("Phase 2 gates", "PASS", "FAIL", "pop-up"):
        assert line in text
    assert text.count("KILL") == 1   # only the bad campaign


def test_cli_and_shipped_files(tmp_path, capsys):
    f = write(tmp_path, HAND)
    flags = tmp_path / "flags.toml"
    flags.write_text("popup_success = true\n")
    assert report.main(["--orders", str(f), "--flags", str(flags), "--date", "2026-11-04"]) == 0
    out = capsys.readouterr().out
    assert "4 / 50" in out and "pop-up" in out
    bad = write(tmp_path, [row(buyer="friend")])
    assert report.main(["--orders", str(bad), "--flags", str(flags)]) == 2
    root = Path(__file__).resolve().parent.parent / "ops"
    assert report.main(["--orders", str(root / "orders.csv"), "--flags", str(root / "phase2_flags.toml")]) == 0
    assert (root / "orders.csv").read_text().strip().split("\n") == [",".join(COLS)]   # header only: no invented sales
