"""Step 2: load the newest raw file into SQLite, one row per charter per quarter."""
import json
import sqlite3

import pandas as pd

import settings as s


def newest_raw():
    files = sorted(s.RAW.glob("fdic_build_*.json"))
    if not files:
        raise SystemExit("No raw data found. Run src/download.py first.")
    return files[-1]


def main():
    path = newest_raw()
    body = json.loads(path.read_text(encoding="utf-8"))
    df = pd.DataFrame([r["data"] for r in body["data"]]).reindex(columns=s.FIELDS)
    df["CERT"] = df["CERT"].astype(int)
    df["REPDTE"] = df["REPDTE"].astype(str)
    names = {**s.BANKS, **{c: p[1] for c, p in s.PREDECESSORS.items()}}
    df["CHARTER"] = df["CERT"].map(names)
    df["GROUP_CERT"] = df["CERT"].map(lambda c: s.PREDECESSORS.get(c, (c,))[0])
    df["BANK"] = df["GROUP_CERT"].map(s.BANKS)
    df["SOURCE_FILE"] = path.name
    df["FDIC_BUILD"] = body["meta"]["index"]["createTimestamp"]
    with sqlite3.connect(s.DB) as con:
        con.execute("DROP VIEW IF EXISTS metrics")
        df.to_sql("raw_financials", con, if_exists="replace", index=False)
        con.executescript((s.ROOT / "sql" / "metrics.sql").read_text(encoding="utf-8"))
        metrics = pd.read_sql("SELECT * FROM metrics ORDER BY bank, quarter", con)
        total = pd.read_sql("SELECT * FROM nine_bank_total ORDER BY quarter", con)
    s.OUT.mkdir(exist_ok=True)
    metrics.to_csv(s.OUT / "metrics.csv", index=False)
    total.to_csv(s.OUT / "nine_bank_total.csv", index=False)
    print(f"Loaded {len(df)} filings from {path.name}; wrote {len(metrics)} metric rows")


if __name__ == "__main__":
    main()
