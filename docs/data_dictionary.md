# Data dictionary

Dollar fields are in thousands of US dollars. Source: the FDIC BankFind API [field list](https://api.fdic.gov/banks/docs/risview_properties.yaml).

| Field | Meaning | Note |
|---|---|---|
| CERT | FDIC certificate number | Identifies a bank charter |
| REPDTE | Quarter-end date | yyyymmdd |
| ASSET | Total assets | |
| LNLSGR | Total loans and leases, gross | |
| LNCRCD | Credit card loans | |
| NTCRCD | Card net charge-offs, year to date | Resets every Q1 |
| NTCRCDQ | Card net charge-offs, the quarter | Multiplied by 4 to annualise |
| P3CRCD | Card loans 30-89 days past due | |
| P9CRCD | Card loans 90+ days past due | |
| NACRCD | Card loans in nonaccrual | Added to P9CRCD, because banks split the two differently |
| RBCT1CER | CET1 ratio, % | |
| RBCRWAJ | Total risk-based capital ratio, % | |
| RBC1AAJ | Leverage ratio, % | |
| GROUP_CERT | Charter the bank belongs to today | Added by `src/load.py` |
| SOURCE_FILE, FDIC_BUILD | Raw file and FDIC build time | Added by `src/load.py` |
