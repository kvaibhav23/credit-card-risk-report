"""Scope of the report. Banks and dates are set here and nowhere else."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DB = ROOT / "data" / "risk.db"
OUT = ROOT / "output"
CONFIG = ROOT / "config"

API = "https://api.fdic.gov/banks/financials"
FIRST_QUARTER = "20190630"  # loaded only so that Q3 2019 has a prior-quarter balance

# FDIC certificate number -> short name
BANKS = {
    27471: "American Express", 4297: "Capital One", 628: "JPMorgan Chase",
    7213: "Citibank", 3510: "Bank of America", 27314: "Synchrony",
    3511: "Wells Fargo", 6548: "U.S. Bank", 57203: "Barclays Delaware",
    33124: "Goldman Sachs",
}

# Charters later merged into a bank above: certificate -> (merged into, name, last filing)
PREDECESSORS = {
    33954: (4297, "Capital One Bank (USA)", "20220930"),
    5649: (4297, "Discover Bank", "20250331"),
}

# Dollar fields are in thousands of US dollars; ratio fields are percentages.
FIELDS = ["CERT", "NAME", "REPDTE", "ASSET", "LNLSGR", "LNCRCD", "NTCRCD",
          "NTCRCDQ", "P3CRCD", "P9CRCD", "NACRCD", "RBCT1CER", "RBCRWAJ", "RBC1AAJ"]

# Limits were set on this window and then held fixed. See docs/limits.md.
CALIBRATION = ("20190930", "20241231")

CARD_METRICS = ["nco_rate", "early_delinquency", "serious_delinquency"]
BANK_METRICS = ["cet1", "total_capital", "leverage"]
LABELS = {
    "nco_rate": "Net charge-off rate",
    "early_delinquency": "30-89 days past due",
    "serious_delinquency": "90+ days past due or nonaccrual",
    "cet1": "CET1 ratio",
    "total_capital": "Total capital ratio",
    "leverage": "Leverage ratio",
}
