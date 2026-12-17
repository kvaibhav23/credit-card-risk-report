# Report requirements

**Reader.** A Board risk committee member, or anyone who needs the same view in two minutes.

**Decision it supports.** Which card books and which banks need a question this quarter.

**Frequency.** Quarterly. Banks file within about 30 days of quarter-end and the FDIC publishes later. The Q3 2026 data was built 50 days after the quarter ended. The workflow runs on the 5th of March, June, September and December.

## What it must show
1. One sentence with the main finding.
2. Every bank against every limit, readable without colour.
3. For anything outside a limit: the value, the limit, the change over a year, and a question for management.
4. Whether the data passed its controls.

Raw detail, trends and the exceptions log sit on a second page, for the person who has to answer the question.

## Metrics
| Metric | Level | Formula | FDIC fields |
|---|---|---|---|
| Net charge-off rate | Card loans | Quarterly net charge-offs x 4 / average of this and last quarter's card loans | NTCRCDQ, LNCRCD |
| 30-89 days past due | Card loans | Past due 30-89 days / card loans | P3CRCD, LNCRCD |
| 90+ days past due or nonaccrual | Card loans | (Past due 90+ days + nonaccrual) / card loans | P9CRCD, NACRCD, LNCRCD |
| CET1 ratio | Whole bank | As filed | RBCT1CER |
| Total capital ratio | Whole bank | As filed | RBCRWAJ |
| Leverage ratio | Whole bank | As filed | RBC1AAJ |
| Card concentration | Context, no limit | Card loans / total loans | LNCRCD, LNLSGR |

The first three use card loans only. A universal bank's mortgages and company loans would otherwise hide what its card book is doing.

## Rules for awkward data
- **Mergers:** add the absorbed bank to the bank that absorbed it, for the whole history. Dollar amounts are added. Capital ratios are not, so the surviving bank's is used.
- **Held for sale:** show no charge-off rate. A zero would look like a perfect result.
- **New card books under $1bn:** show no rate, because a few accounts can swing it.
- **FDIC revisions:** each FDIC build is saved as its own file and never overwritten. The newest is used.

## Out of scope
Fraud, liquidity, market and operational risk. Holding-company figures. Causes that the filings cannot show.
