"""Step 5: write the HTML report and the README picture from the output files."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

import settings as s

COLOURS = {"Red": "#dc3c3d", "Amber": "#fbb315", "Green": "#0aac23", "No data": "#b5b5b5"}
TINTS = {"Red": "#f7cfcf", "Amber": "#fdeac0", "Green": "#d3f0d7", "No data": "#eeeeee"}


def q_label(q):
    return f"Q{(int(q[4:6]) + 2) // 3} {q[:4]}"


def read(name):
    return pd.read_csv(s.OUT / name, dtype={"quarter": str})


def headline(status, total):
    """One sentence, worked out from the data so a refresh cannot leave it stale."""
    q = status["quarter"].max()
    now, then = total["nco_rate"].iloc[-1], total["nco_rate"].iloc[-5]
    cet1 = status[(status["quarter"] == q) & (status["metric"] == "cet1")]
    lower = int((cet1["change_1y"] < 0).sum())
    move = "eased" if now < then else "rose"
    count = "all ten banks have" if lower == 10 else f"{lower} of ten banks {'has' if lower == 1 else 'have'}"
    join = "but" if move == "eased" and lower > 5 else "and"
    return (f"Card losses {move} to {now:.2f}% from {then:.2f}% a year earlier, "
            f"{join} {count} a lower CET1 capital ratio than a year ago.")


def picture(status, total, line):
    q = status["quarter"].max()
    cur = status[status["quarter"] == q]
    names = [*s.CARD_METRICS, *s.BANK_METRICS]
    banks = sorted(cur["bank"].unique())
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig, (a, b) = plt.subplots(1, 2, figsize=(15, 5.6), width_ratios=[1.55, 1], dpi=130)
    cell = cur.set_index(["bank", "metric"])
    for i, bank in enumerate(banks):
        for j, m in enumerate(names):
            r = cell.loc[(bank, m)]
            x = j + (0.25 if j > 2 else 0)
            a.add_patch(plt.Rectangle((x + .03, i + .05), .94, .9, color=TINTS[r["status"]], lw=0))
            text = "no rate" if pd.isna(r["value"]) else f"{r['value']:.2f}%  {r['status'][0]}"
            a.text(x + .5, i + .5, text, ha="center", va="center", color="#191919",
                   fontweight="bold" if r["status"] == "Red" else "normal")
    a.set(xlim=(0, 6.25), ylim=(10, 0))
    short = ["Net charge-off\nrate", "30-89 days\npast due", "90+ days or\nnonaccrual",
             "CET1", "Total\ncapital", "Leverage"]
    a.set_xticks([j + .5 + (.25 if j > 2 else 0) for j in range(6)], short)
    a.set_yticks([i + .5 for i in range(10)], banks)
    a.xaxis.tick_top()
    a.tick_params(length=0)
    a.set_title(f"Status against limits, {q_label(q)}   (R red, A amber, G green)",
                loc="left", fontweight="bold", pad=14)
    b.plot(range(len(total)), total["nco_rate"], color="#257de0", lw=2)
    peak = int(total["nco_rate"].idxmax())
    for i in (peak, len(total) - 1):
        b.plot(i, total["nco_rate"][i], "o", color="#257de0", ms=8, mec="white", mew=2)
        b.annotate(f"{total['nco_rate'][i]:.2f}%\n{q_label(total['quarter'][i])}",
                   (i, total["nco_rate"][i]), xytext=(0, 10 if i == peak else -12), textcoords="offset points",
                   ha="center", va="bottom" if i == peak else "top")
    ticks = [i for i, v in enumerate(total["quarter"]) if v.endswith("1231")]
    b.set_xticks(ticks, [q_label(total["quarter"][i]) for i in ticks], fontsize=9)
    b.set_ylim(0, total["nco_rate"].max() * 1.22)
    b.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    b.grid(axis="y", color="#e6e6e6")
    b.set_axisbelow(True)
    b.set_title("Net charge-off rate, nine banks combined", loc="left", fontweight="bold", pad=14)
    for ax in (a, b):
        for side in ax.spines.values():
            side.set_visible(False)
    fig.suptitle(line, x=.01, ha="left", fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, .97))
    fig.savefig(s.OUT / "summary.png")
    plt.close(fig)


def main():
    status, total = read("status.csv"), read("nine_bank_total.csv")
    log, checks = read("exceptions_log.csv"), pd.read_csv(s.OUT / "check_results.csv")
    metrics = read("metrics.csv")
    limits = pd.read_csv(s.CONFIG / "limits.csv")
    notes = pd.read_csv(s.CONFIG / "commentary.csv", dtype={"quarter": str})
    line = headline(status, total)
    picture(status, total, line)
    raw = json.loads(sorted(s.RAW.glob("fdic_build_*.json"))[-1].read_text(encoding="utf-8"))

    def rows(df):
        return json.loads(df.to_json(orient="records"))

    data = {
        "headline": line, "build": raw["meta"]["index"]["createTimestamp"][:10],
        "labels": s.LABELS, "card": s.CARD_METRICS, "bank": s.BANK_METRICS,
        "status": rows(status[["bank", "quarter", "metric", "value", "status", "change_1y"]]),
        "total": rows(total), "limits": rows(limits), "log": rows(log.fillna("")),
        "checks": rows(checks), "notes": rows(notes),
        "concentration": rows(metrics[["bank", "quarter", "card_concentration"]]),
    }
    html = (s.ROOT / "src" / "template.html").read_text(encoding="utf-8")
    payload = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    (s.OUT / "report.html").write_text(html.replace("__DATA__", payload), encoding="utf-8")
    print(line)


if __name__ == "__main__":
    main()
