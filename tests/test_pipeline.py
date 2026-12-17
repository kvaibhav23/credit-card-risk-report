"""Tests use small made-up filings, plus a few real figures checked by hand."""
import json
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import checks  # noqa: E402
import settings as s  # noqa: E402
import status  # noqa: E402


def filing(cert=27471, quarter="20240331", group=None, **over):
    row = dict(CERT=cert, NAME="X", REPDTE=quarter, ASSET=9e6, LNLSGR=8e6, LNCRCD=4e6,
               NTCRCD=40_000, NTCRCDQ=40_000, P3CRCD=40_000, P9CRCD=30_000, NACRCD=10_000,
               RBCT1CER=12.0, RBCRWAJ=14.0, RBC1AAJ=9.0, CHARTER=f"C{cert}",
               GROUP_CERT=group or cert, BANK=f"B{group or cert}", FDIC_BUILD="2024-11-19T00:00:00Z")
    return {**row, **over}


def metrics(rows):
    with sqlite3.connect(":memory:") as con:
        pd.DataFrame(rows).to_sql("raw_financials", con, index=False)
        con.executescript((ROOT / "sql" / "metrics.sql").read_text(encoding="utf-8"))
        return pd.read_sql("SELECT * FROM metrics", con)


def test_charge_off_rate_is_annualised_over_average_card_loans():
    m = metrics([filing(), filing(quarter="20240630", LNCRCD=6e6, NTCRCDQ=50_000)])
    assert m["nco_rate"].tolist() == [4.0]  # 50,000 x 4 / average(4m, 6m)


def test_merged_charter_is_added_but_its_capital_ratio_is_not():
    m = metrics([filing(4297), filing(33954, group=4297, RBCT1CER=30.0),
                 filing(4297, "20240630", LNCRCD=8e6, NTCRCDQ=80_000)])
    assert m["nco_rate"].tolist() == [4.0]  # no false jump: 8m before, 8m after
    assert m["cet1"].tolist() == [12.0]


def test_zero_charge_offs_give_no_rate_rather_than_zero():
    m = metrics([filing(), filing(quarter="20240630", NTCRCDQ=0)])
    assert m["nco_rate"].isna().all()


def test_year_to_date_check_finds_a_broken_quarter_and_resets_in_q1():
    rows = [filing(quarter="20240331"), filing(quarter="20240630", NTCRCD=80_000),
            filing(quarter="20240930", NTCRCD=999_000), filing(quarter="20250331")]
    assert [x[1] for x in checks.ytd_reconciles(pd.DataFrame(rows))] == ["20240930"]


def test_other_controls_find_bad_rows():
    assert checks.duplicates(pd.DataFrame([filing(), filing()]))
    assert checks.valid_range(pd.DataFrame([filing(P3CRCD=-1)]))
    assert checks.valid_range(pd.DataFrame([filing(LNCRCD=9e6)]))
    assert checks.zero_charge_offs(pd.DataFrame([filing(NTCRCDQ=0)]))
    assert checks.big_movement(pd.DataFrame([filing(), filing(quarter="20240630", LNCRCD=6e6)]))
    assert checks.completeness(pd.DataFrame([filing()]))
    assert checks.currency(pd.DataFrame([filing(quarter="20240331")]))
    assert not checks.currency(pd.DataFrame([filing(quarter="20240930")]))


@pytest.mark.parametrize("value,direction,expected", [
    (4.0, "max", "Green"), (4.5, "max", "Amber"), (6.0, "max", "Red"), (None, "max", "No data")])
def test_grading_for_maximum_limits(value, direction, expected):
    assert status.grade(value, direction, 4.0, 5.0) == expected


def test_grading_for_minimum_limits():
    assert [status.grade(v, "min", 9.0, 6.5) for v in (9.0, 8.0, 6.0)] == ["Green", "Amber", "Red"]


def test_real_figures_match_hand_calculations():
    m = pd.read_csv(s.OUT / "metrics.csv", dtype={"quarter": str}).set_index(["bank", "quarter"])
    by_hand = {
        ("American Express", "20260930"): 578121 * 400 / ((113861899 + 113444029) / 2),
        # Capital One + Capital One Bank (USA) + Discover Bank, in both quarters
        ("Capital One", "20221231"): (1019147 + 515126) * 400
        / ((126365021 + 89952398 + 16790130 + 98973973 + 83462160) / 2),
        ("Capital One", "20250630"): 2590269 * 400 / ((245827607 + 143440421 + 98890692) / 2),
    }
    for key, expected in by_hand.items():
        assert m.loc[key, "nco_rate"] == pytest.approx(expected, abs=0.01)


def test_every_raw_filing_reaches_the_database():
    raw = json.loads(sorted(s.RAW.glob("fdic_build_*.json"))[-1].read_text(encoding="utf-8"))
    with sqlite3.connect(s.DB) as con:
        n, loans = con.execute("SELECT COUNT(*), SUM(LNCRCD) FROM raw_financials").fetchone()
    assert n == raw["meta"]["total"]
    assert loans == sum(r["data"]["LNCRCD"] for r in raw["data"])


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_report_script_is_valid(tmp_path):
    html = (s.OUT / "report.html").read_text(encoding="utf-8")
    script = tmp_path / "report.js"
    script.write_text(html.split("<script>")[1].split("</script>")[0], encoding="utf-8")
    done = subprocess.run(["node", "--check", str(script)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
