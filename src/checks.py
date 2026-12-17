"""Step 3: seven data controls, run on the raw filings before any reporting.

Each check returns (charter, quarter, issue) rows. Known exceptions are matched
to config/exception_notes.csv; anything new is logged as Open.
"""
import sqlite3

import pandas as pd

import settings as s

DOLLARS = ["ASSET", "LNLSGR", "LNCRCD", "P3CRCD", "P9CRCD", "NACRCD"]
RATIOS = ["RBCT1CER", "RBCRWAJ", "RBC1AAJ"]


def completeness(df):
    """Every charter filed every quarter it should have, with no blank fields."""
    last = df["REPDTE"].max()
    quarters = [d.strftime("%Y%m%d") for d in pd.date_range(s.FIRST_QUARTER, last, freq="QE")]
    have = set(zip(df["CERT"], df["REPDTE"]))
    expected = {c: (n, last) for c, n in s.BANKS.items()}
    expected |= {c: (n, end) for c, (_, n, end) in s.PREDECESSORS.items()}
    out = [(name, q, "Filing missing") for c, (name, end) in expected.items()
           for q in quarters if q <= end and (c, q) not in have]
    for f in s.FIELDS:
        out += [(r.CHARTER, r.REPDTE, f"{f} is blank") for r in df[df[f].isna()].itertuples()]
    return out


def duplicates(df):
    """One filing per charter per quarter."""
    d = df[df.duplicated(["CERT", "REPDTE"])]
    return [(r.CHARTER, r.REPDTE, "Duplicate filing") for r in d.itertuples()]


def valid_range(df):
    """No negative balances, capital ratios from 0 to 100, card loans within total loans."""
    out = []
    for f in DOLLARS:
        out += [(r.CHARTER, r.REPDTE, f"{f} is negative") for r in df[df[f] < 0].itertuples()]
    for f in RATIOS:
        out += [(r.CHARTER, r.REPDTE, f"{f} outside 0-100") for r in df[~df[f].between(0, 100)].itertuples()]
    out += [(r.CHARTER, r.REPDTE, "Card loans exceed total loans")
            for r in df[df["LNCRCD"] > df["LNLSGR"]].itertuples()]
    return out


def ytd_reconciles(df):
    """The change in year-to-date charge-offs equals the quarterly figure."""
    df = df.sort_values(["CERT", "REPDTE"]).reset_index(drop=True)
    prev = df.groupby(["CERT", df["REPDTE"].str[:4]])["NTCRCD"].shift()
    is_q1 = df["REPDTE"].str[4:6] == "03"
    gap = df["NTCRCD"] - prev.where(~is_q1, 0) - df["NTCRCDQ"]
    bad = df[gap.abs() > 1]  # blank gap = first quarter loaded, nothing to compare
    return [(r.CHARTER, r.REPDTE, f"Year-to-date change differs from the quarter by ${abs(gap[r.Index]):,.0f}K")
            for r in bad.itertuples()]


def zero_charge_offs(df):
    """A card book above $1bn should show some charge-offs."""
    bad = df[(df["LNCRCD"] > 1_000_000) & (df["NTCRCDQ"] == 0)]
    return [(r.CHARTER, r.REPDTE, f"Zero charge-offs on ${r.LNCRCD / 1e6:,.1f}bn of card loans")
            for r in bad.itertuples()]


def big_movement(df):
    """Card loans should not move more than 25% in one quarter."""
    df = df.sort_values(["CERT", "REPDTE"]).reset_index(drop=True)
    prev = df.groupby("CERT")["LNCRCD"].shift()
    bad = df[((df["LNCRCD"] / prev - 1).abs() > 0.25) & (prev > 0)]
    return [(r.CHARTER, r.REPDTE, f"Card loans moved from ${prev[r.Index] / 1e6:,.1f}bn to ${r.LNCRCD / 1e6:,.1f}bn")
            for r in bad.itertuples()]


def currency(df):
    """No quarter that ended more than 75 days before the FDIC build is missing."""
    build = pd.Timestamp(df["FDIC_BUILD"].iloc[0][:10])
    due = pd.date_range(end=build - pd.Timedelta(days=75), periods=1, freq="QE")[0].strftime("%Y%m%d")
    newest = df["REPDTE"].max()
    return [] if newest >= due else [("All", due, f"Newest filing is {newest}")]


CHECKS = [
    ("Completeness", completeness), ("Completeness", duplicates),
    ("Accuracy", valid_range), ("Accuracy", ytd_reconciles),
    ("Accuracy", zero_charge_offs), ("Accuracy", big_movement),
    ("Timeliness", currency),
]


def run(df, notes):
    results, log = [], []
    for dimension, check in CHECKS:
        failed = check(df)
        results.append({"dimension": dimension, "check": check.__name__,
                        "rule": check.__doc__.strip(), "exceptions": len(failed)})
        log += [{"check": check.__name__, "charter": c, "quarter": q, "issue": i} for c, q, i in failed]
    log = pd.DataFrame(log, columns=["check", "charter", "quarter", "issue"])
    log = log.merge(notes, on=["check", "charter", "quarter"], how="left")
    log["status"] = log["status"].fillna("Open")
    return pd.DataFrame(results), log.fillna("")


def main():
    with sqlite3.connect(s.DB) as con:
        df = pd.read_sql("SELECT * FROM raw_financials", con)
    notes = pd.read_csv(s.CONFIG / "exception_notes.csv", dtype=str)
    results, log = run(df, notes)
    results.to_csv(s.OUT / "check_results.csv", index=False)
    log.to_csv(s.OUT / "exceptions_log.csv", index=False)
    print(results[["check", "exceptions"]].to_string(index=False))
    print(f"{len(log)} exceptions, {(log['status'] == 'Open').sum()} open")
    # Missing or duplicated filings make the report wrong, so stop here.
    blocking = results.loc[results["dimension"] == "Completeness", "exceptions"].sum()
    if blocking:
        raise SystemExit("Completeness failed: the report was not refreshed.")


if __name__ == "__main__":
    main()
