"""Run once, by hand: suggest credit limits from the fixed calibration window.

The pipeline does not call this. Limits live in config/limits.csv, so they
change only when someone decides to change them.
"""
import pandas as pd

import settings as s

m = pd.read_csv(s.OUT / "metrics.csv", dtype={"quarter": str})
window = m[m["quarter"].between(*s.CALIBRATION)]
for name, df in [("All ten banks", window), ("Without Goldman Sachs", window[window["bank"] != "Goldman Sachs"])]:
    print(name)
    print(df[s.CARD_METRICS].quantile([0.5, 0.75, 0.9]).round(2).to_string(), "\n")
