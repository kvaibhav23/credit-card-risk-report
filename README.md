# Credit card risk report: ten US banks

A quarterly risk report built from public FDIC filings. It answers two questions: **which banks are outside their limits, and can the numbers be trusted?**

**[Open the Tableau dashboard](https://public.tableau.com/app/profile/vaibhav.kumar3334/viz/USCreditCardRiskReport/Boardsummary)** (Q3 2026 figures; it does not refresh with this repository)

![Status of ten banks against limits, and the combined charge-off rate](output/summary.png)

## What it found, Q3 2026
- **Card losses are easing.** The combined net charge-off rate for nine banks was 3.45%, down from 3.83% a year earlier and a peak of 4.62% in Q2 2024.
- **Capital is thinner everywhere.** All ten banks have a lower CET1 ratio than a year ago. All are still well above the US well-capitalized minimum. These filings do not show why it fell.
- **Five results are red,** all for late payments: two each at Capital One and Synchrony, one at Goldman Sachs.
- **Barclays Delaware is the one to watch.** Its charge-off rate rose 0.60 points over the year, while the other eight banks with a rate all fell.

For the full report, download [`output/report.html`](output/report.html) and open it in a browser.

## What the data controls caught
Seven controls run on 338 filings before any reporting. They raised 16 exceptions. All 16 have been traced to a cause.

| Finding | Effect if missed |
|---|---|
| Capital One's Q4 2022 charge-offs did not reconcile by $1.77bn. The gap exactly equals what Capital One Bank (USA) had reported before it merged in. | Capital One's rate would read 5.70% instead of 3.37% (2.95% in this report, which also includes Discover) |
| Discover merged into Capital One in Q2 2025. | 5.32% instead of 4.24% |
| Goldman Sachs reports zero card charge-offs in 2026, because its Apple Card book is held for sale. | It would look like the safest card lender |
| The FDIC's ready-made charge-off ratio divides by total assets, not card loans. | American Express would read 1.08% instead of 2.03% |

Capital One's corrected figures combine it with Discover throughout, as if they had always been one bank.

## Run it
```
pip install -r requirements.txt
python run.py              # use the saved data
python run.py --download   # fetch the newest FDIC data first
python -m pytest
```
GitHub Actions does the same every quarter, then commits the new data and report.

## How it is organised
| Folder | Contents |
|---|---|
| `src/`, `sql/` | Download, load, controls, metrics, status, report |
| `config/` | Limits, exception notes and commentary, kept apart from the code |
| `data/raw/` | Untouched FDIC responses, one file per FDIC build |
| `output/` | Report and the tables behind it |
| `docs/` | [Requirements](docs/requirements.md), [limits](docs/limits.md), [lineage](docs/lineage.md), [data dictionary](docs/data_dictionary.md), [BCBS 239 self-assessment](docs/bcbs239_assessment.md) |

## Limits of this work
- The red and amber limits are illustrative, not any bank's. [Changing how they are set changes two results](docs/limits.md#how-much-the-choice-matters).
- Figures are for the insured bank, not the whole group, so they differ from investor reports.
- Commentary is written by hand each quarter. After an automatic refresh, the report says so where it is missing.

Built with AI assistance (Claude).
