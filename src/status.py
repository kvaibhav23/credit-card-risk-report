"""Step 4: compare every metric with its limit."""
import pandas as pd

import settings as s


def grade(value, direction, amber, red):
    if pd.isna(value):
        return "No data"
    if direction == "max":
        return "Red" if value > red else "Amber" if value > amber else "Green"
    return "Red" if value < red else "Amber" if value < amber else "Green"


def build(metrics, limits):
    names = [*s.CARD_METRICS, *s.BANK_METRICS]
    df = metrics.melt(id_vars=["bank", "quarter"], value_vars=names, var_name="metric")
    df = df.merge(limits[["metric", "direction", "amber", "red"]], on="metric", validate="m:1")
    df["status"] = [grade(*r) for r in df[["value", "direction", "amber", "red"]].itertuples(index=False)]
    df = df.sort_values(["bank", "metric", "quarter"])
    df["year_ago"] = df.groupby(["bank", "metric"])["value"].shift(4)
    df["change_1y"] = (df["value"] - df["year_ago"]).round(4)
    return df


def main():
    metrics = pd.read_csv(s.OUT / "metrics.csv", dtype={"quarter": str})
    limits = pd.read_csv(s.CONFIG / "limits.csv")
    df = build(metrics, limits)
    df.to_csv(s.OUT / "status.csv", index=False)
    latest = df[df["quarter"] == df["quarter"].max()]
    print(latest["status"].value_counts().to_string())


if __name__ == "__main__":
    main()
