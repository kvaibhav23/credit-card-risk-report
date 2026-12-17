"""Step 1: download FDIC quarterly filings and keep the untouched response.

One file is kept per FDIC data build, so a later revision never overwrites
the numbers an earlier report was based on.
"""
import json

import requests

import settings as s


def main():
    certs = " OR ".join(str(c) for c in [*s.BANKS, *s.PREDECESSORS])
    params = {
        "filters": f"CERT:({certs}) AND REPDTE:[{s.FIRST_QUARTER} TO *]",
        "fields": ",".join(s.FIELDS),
        "sort_by": "REPDTE", "sort_order": "ASC", "limit": 5000,
    }
    resp = requests.get(s.API, params=params, timeout=120)
    resp.raise_for_status()
    body = resp.json()
    got, total = len(body["data"]), body["meta"]["total"]
    if got != total or got == 0:
        raise SystemExit(f"Received {got} of {total} rows. Nothing was saved.")

    build = body["meta"]["index"]["createTimestamp"][:10]
    s.RAW.mkdir(parents=True, exist_ok=True)
    path = s.RAW / f"fdic_build_{build}.json"
    path.write_text(json.dumps(body, indent=1, sort_keys=True), encoding="utf-8")
    print(f"Saved {got} rows to {path.relative_to(s.ROOT)} (FDIC build {build})")


if __name__ == "__main__":
    main()
