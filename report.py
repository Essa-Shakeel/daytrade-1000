"""Charts and markdown tables for the results folder."""
import logging

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter  # noqa: E402

import engine as E  # noqa: E402

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)

INK, INK2, MUTED, GRID, AXIS, SURFACE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#fcfcfb"
SERIES = ["#2a78d6", "#eb6834", "#1baf7a"]  # validated for colour-vision deficiency; lines are also direct-labelled
BENCH, BENCH2 = "#9a9993", "#c3c2b7"
plt.rcParams.update({
    "font.family": ["Segoe UI", "Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 10,
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "axes.axisbelow": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "xtick.major.size": 0, "ytick.major.size": 0,
})
FOOT = ("Daily data Jan 2003 to Nov 2026. Every trade opens and closes the same day. Net of per-side costs by "
        "ticker (1-3 bps). Backtests are not live results and do not predict future returns.")


def _spread(ys, gap):
    order = np.argsort(ys)
    out = np.array(ys, float)
    for a, b in zip(order, order[1:]):
        out[b] = max(out[b], out[a] + gap)
    return out


def equity_chart(curves, series, path, title, subtitle, size=(10, 6.4)):
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=size, sharex=True,
                                  gridspec_kw={"height_ratios": [3, 1], "hspace": 0.1})
    ends = []
    for col, label, short, color in series:
        eq = 10_000 * (1 + curves[col]).cumprod()
        lw = 1.0 if color in (BENCH, BENCH2) else 1.5
        z = 2 if color in (BENCH, BENCH2) else 3  # benchmarks sit behind the strategies
        ax.plot(eq.index, eq, color=color, lw=lw, label=label, zorder=z)
        ax2.plot(eq.index, (eq / eq.cummax() - 1) * 100, color=color, lw=lw, zorder=z)
        ends.append((np.log10(eq.iloc[-1]), f"{short}  ${eq.iloc[-1]:,.0f}", eq.index[-1]))
    ax.set_yscale("log")
    ax.yaxis.set_major_locator(LogLocator(base=10, subs=(1, 2, 5)))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v / 1000:,.0f}k"))
    ax.yaxis.set_minor_formatter(NullFormatter())
    lo, hi = ax.get_ylim()
    ys = _spread([e[0] for e in ends], (np.log10(hi) - np.log10(lo)) * 0.06)
    for (_, text, x), y in zip(ends, ys):
        ax.annotate(text, xy=(x, 10 ** y), xytext=(8, 0), textcoords="offset points",
                    va="center", fontsize=9, color=INK, annotation_clip=False)
    ax.legend(loc="upper left", frameon=False, fontsize=9, labelcolor=INK2)
    ax.set_ylabel("Growth of $10,000 (log scale)")
    ax2.set_ylabel("Drawdown %")
    ax2.axhline(0, color=AXIS, lw=0.8)
    fig.subplots_adjust(left=0.1, right=0.84, top=0.84, bottom=0.11)
    fig.text(0.1, 0.94, title, fontsize=15, weight="semibold", color=INK)
    fig.text(0.1, 0.895, subtitle, fontsize=10, color=INK2)
    fig.text(0.1, 0.015, FOOT, fontsize=7.5, color=MUTED, wrap=True)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def decay_chart(df, top, path):
    """In-sample vs out-of-sample Sharpe for every daily variant: the overfitting picture."""
    s = df[(df.data == "daily") & df.OOS_Sharpe.notna()]
    ctrl = s.family.str.contains("control")
    fig, ax = plt.subplots(figsize=(10, 6.4))
    lim = [min(s.IS_Sharpe.min(), s.OOS_Sharpe.min()) - 0.1, max(s.IS_Sharpe.max(), s.OOS_Sharpe.max()) + 0.1]
    ax.plot(lim, lim, color=AXIS, lw=0.8, ls=(0, (4, 3)), zorder=1)
    ax.axhline(0, color=AXIS, lw=0.8)
    ax.axvline(0, color=AXIS, lw=0.8)
    ax.scatter(s[~ctrl].IS_Sharpe, s[~ctrl].OOS_Sharpe, s=12, color="#a9a8a1", edgecolor="none", alpha=0.8,
               label="Rule variant")
    ax.scatter(s[ctrl].IS_Sharpe, s[ctrl].OOS_Sharpe, s=14, facecolor="none", edgecolor="#898781", lw=0.8,
               label="Control (known-weak rule)")
    for i, ((_, r), color) in enumerate(zip(top.iterrows(), SERIES)):  # the picks cluster, so label them in a column
        ax.scatter(r.IS_Sharpe, r.OOS_Sharpe, s=80, color=color, edgecolor=SURFACE, lw=1.5, zorder=3)
        ax.annotate(f"{r.id} {r['name']}", (r.IS_Sharpe, r.OOS_Sharpe), xytext=(0.72, 0.9 - i * 0.07),
                    textcoords="axes fraction", fontsize=9, color=INK, weight="semibold", va="center",
                    arrowprops={"arrowstyle": "-", "color": color, "lw": 1, "shrinkA": 3, "shrinkB": 5, "relpos": (0, 0.5)})
    ax.set_xlabel("Sharpe ratio 2003-2014 (in-sample)")
    ax.set_ylabel("Sharpe ratio 2015-2026 (out-of-sample)")
    ax.legend(loc="upper left", frameon=False, fontsize=9, labelcolor=INK2)
    fig.subplots_adjust(left=0.08, right=0.96, top=0.84, bottom=0.14)
    fig.text(0.08, 0.94, f"{len(s)} day-trading rules, before and after 2015", fontsize=15, weight="semibold",
             color=INK)
    fig.text(0.08, 0.895, "Dots on the dashed line kept their edge. Most fell toward zero. Coloured: the 3 rules "
             "shown in the README.", fontsize=10, color=INK2)
    fig.text(0.08, 0.025, FOOT, fontsize=7.5, color=MUTED, wrap=True)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def _pct(x):
    return "" if x != x else f"{x * 100:.1f}%"


def _num(x):
    return "" if x != x else f"{x:.2f}"


def base_table(b):
    out = ["| Base | Rule | Family | Data | Variants with OOS Sharpe > 0 | Median OOS Sharpe | Median OOS Sharpe, 2x "
           "costs | Representative | Its DSR | Its P&L from best 10 days | Status |", "|" + "---|" * 11]
    for _, r in b.iterrows():
        out.append(f"| {r.base} | {r['name']} | {r.family} | {r.data} | {r.variants_pos}/10 | {_num(r.score)} "
                   f"| {_num(r.median_2x)} | {r.rep} | {_num(r.rep_DSR)} | {_pct(r.Top10_share)} | {r.status} |")
    return "\n".join(out)


def benchmarks(f):
    """SPY bought and held, and SPY bought at every open and sold at every close."""
    spy = f["Close"]["SPY"]
    hold = spy.pct_change(fill_method=None).fillna(0.0)
    day = E.daily_backtest(pd.DataFrame({"SPY": 1.0}, index=f["Close"].index), f)[0]
    return {"SPY buy & hold": hold, "SPY bought every open, sold every close": day}


def write(df, top, curves, f, out, showcase=False):
    b = df.attrs["bases"].merge(df[["id", "Top10_share"]].rename(columns={"id": "rep"}), on="rep", how="left")
    curves = {k: v[E.EVAL_START:] for k, v in {**curves, **benchmarks(f)}.items()}
    hold = curves["SPY buy & hold"]
    for (_, r), color in zip(top.iterrows(), SERIES):
        rr = curves[r.id]
        cagr = lambda x: (1 + x).prod() ** (252 / len(x)) - 1
        mdd = lambda x: ((1 + x).cumprod() / (1 + x).cumprod().cummax() - 1).min()
        equity_chart(curves, [(r.id, r["name"], "Rule", color), ("SPY buy & hold", "SPY buy & hold", "SPY", BENCH)],
                     out / f"{r.id}.png", r["name"],
                     f"CAGR {_pct(cagr(rr))} vs {_pct(cagr(hold))}  ·  Sharpe {E.sharpe(rr):.2f} vs "
                     f"{E.sharpe(hold):.2f}  ·  Max drawdown {_pct(mdd(rr))} vs {_pct(mdd(hold))}", size=(8, 8))
    series = [(r.id, f"{r.id} {r['name']}", r.id.split("-")[1], c) for (_, r), c in zip(top.iterrows(), SERIES)]
    equity_chart(curves, series + [("SPY buy & hold", "SPY buy & hold", "SPY", BENCH),
                                   ("SPY bought every open, sold every close", "SPY day-traded every day",
                                    "SPY day", BENCH2)],
                 out / "top3_equity.png", "Three day-trading rules vs SPY",
                 "Out of 1000 variants. " + ("None is significant after 1000 trials." if showcase else
                                              "Each passed every gate in SPEC.md."))
    decay_chart(df, top, out / "is_vs_oos.png")
    md = ["# Results", "",
          "Every base rule (10 variants each), sorted by median out-of-sample Sharpe (2015-2026, net of costs). "
          "The representative variant is the one with the best in-sample Sharpe; out-of-sample results are never "
          "used to choose. DSR is the Deflated Sharpe Ratio with N = 1000 trials. All 1000 variants with every "
          "metric are in [results.csv](results.csv).", "", base_table(b), ""]
    (out / "RESULTS.md").write_text("\n".join(md), encoding="utf-8")
