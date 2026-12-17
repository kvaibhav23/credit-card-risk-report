# Lineage

```mermaid
flowchart LR
  A[Bank files Call Report] --> B[FDIC BankFind API]
  B -->|src/download.py| C[data/raw/fdic_build_DATE.json]
  C -->|src/load.py| D[(SQLite: raw_financials)]
  D -->|src/checks.py| E[exceptions_log.csv]
  D -->|sql/metrics.sql| F[metrics.csv]
  F -->|src/status.py + config/limits.csv| G[status.csv]
  E --> H[report.html]
  G -->|src/report.py| H
```

Every database row keeps the raw file name and the FDIC build time it came from.

## One number traced back
**American Express, net charge-off rate, Q3 2026: 2.03%**

| Step | Value |
|---|---|
| Report cell | 2.03% Green |
| `status.csv` | below the 4.01% amber limit |
| `sql/metrics.sql` | 578,121 x 4 / average(113,861,899 and 113,444,029) = 2.03% |
| Charge-offs, `NTCRCDQ`, 2026-09-30 | $578,121K |
| Card loans, `LNCRCD`, 2026-09-30 and 2026-06-30 | $113,861,899K and $113,444,029K |
| Raw file | `fdic_build_2026-11-19.json`, record `27471_20260930` |

## Why the FDIC's own ratio is not used
The FDIC publishes a ready-made quarterly ratio, `NTCRCDQR`. For American Express in Q3 2026 it is 1.08%. That equals charge-offs over average *total assets*, so it understates card losses for any bank with other assets.
