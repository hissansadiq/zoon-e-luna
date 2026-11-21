"""ops/orders.csv never holds customer contact details: the loader refuses personal columns and contact-looking cells.

Each refusal has a negative control: realistic order rows (dates, SKUs, amounts, campaign names) still load.
"""
import csv

import pytest

from ops import report

MSG = "Customer contact details never go in this repo. Keep them in WhatsApp."
GOOD = {"date": "2026-11-03", "sku": "ZL-0012", "channel": "instagram", "price_paid_eur": "69",
        "landed_cost_eur": "28", "shipping_cost_eur": "6.50", "buyer_type": "stranger",
        "ad_campaign": "ig-reels-2026-11", "ad_spend_attributed_eur": "10"}


def write(tmp_path, rows, extra_cols=()):
    f = tmp_path / "orders.csv"
    with open(f, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(report.COLUMNS) + list(extra_cols))
        w.writeheader()
        w.writerows(rows)
    return f


@pytest.mark.parametrize("col", ["name", "Nome", "customer_name", "phone", "Telefono", "email", "E-mail",
                                 "address", "indirizzo", "instagram", "handle"])
def test_personal_data_column_is_refused(tmp_path, col):
    with pytest.raises(report.OrderError, match=MSG):
        report.load_orders(write(tmp_path, [dict(GOOD, **{col: ""})], extra_cols=[col]))


@pytest.mark.parametrize("cell", ["mario.rossi@gmail.com", "+39 333 123 4567", "3331234567", "+393331234567",
                                  "1234567", "chiamare (333) 1234567"])
def test_contact_looking_cell_is_refused_in_any_column(tmp_path, cell):
    with pytest.raises(report.OrderError, match=MSG):
        report.load_orders(write(tmp_path, [dict(GOOD, note=cell)], extra_cols=["note"]))


def test_contact_in_a_standard_column_is_refused(tmp_path):
    with pytest.raises(report.OrderError, match=MSG):
        report.load_orders(write(tmp_path, [dict(GOOD, ad_campaign="giulia@example.it")]))


def test_report_cli_refuses_and_never_prints_the_contact(tmp_path, capsys):
    code = report.main(["--orders", str(write(tmp_path, [dict(GOOD, note="+39 333 123 4567")], ["note"]))])
    err = capsys.readouterr().err
    assert code == 2 and MSG in err and "333" not in err


def test_negative_control_realistic_rows_load(tmp_path):
    rows = [GOOD, dict(GOOD, sku="", price_paid_eur="", landed_cost_eur="", buyer_type="", ad_spend_attributed_eur="12.40")]
    assert len(report.load_orders(write(tmp_path, rows))) == 2


def test_negative_control_harmless_extra_column_with_six_digits_loads(tmp_path):
    rows = [dict(GOOD, note="regalo, ordine 123456, @ritirato")]
    assert report.load_orders(write(tmp_path, rows, extra_cols=["note"]))[0].sku == "ZL-0012"
