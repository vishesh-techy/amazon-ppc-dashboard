"""
Render a static PNG of the dashboard (assets/dashboard.png) for the README.

    python render_dashboard.py
"""

import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd

import metrics as m

ROOT = Path(__file__).parent
INK, INK2, GRID, PAGE, CARD = "#191919", "#666666", "#e6e6e6", "#f9f9f9", "#ffffff"
COLORS = {"SP": "#257de0", "SB": "#f47230", "SD": "#00b894"}
AD_SALES, ORGANIC = "#6a4ce2", "#f2a600"
ACOS_C, TACOS_C = "#257de0", "#f47230"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
    "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
})


def money(v):
    return f"${v/1000:,.1f}K" if v >= 1000 else f"${v:,.0f}"


def style(ax, title):
    ax.set_facecolor(CARD)
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=INK, pad=10)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def main():
    ads = pd.read_csv(ROOT / "data/daily_ads.csv", parse_dates=["date"])
    acc = pd.read_csv(ROOT / "data/daily_account.csv", parse_dates=["date"])
    k = m.kpis(ads, acc)
    w = m.weekly(ads, acc)
    t = m.by_ad_type(ads)
    notes = m.insights(ads, acc)
    labels = [d.strftime("%b %d") for d in w.index]
    x = range(len(w))

    fig = plt.figure(figsize=(16, 10.4), dpi=110, facecolor=PAGE)
    gs = fig.add_gridspec(3, 6, height_ratios=[0.5, 1.5, 1.5], hspace=0.5, wspace=0.55,
                          left=0.04, right=0.97, top=0.88, bottom=0.06)

    d0, d1 = acc["date"].min(), acc["date"].max()
    fig.text(0.04, 0.955, "Amazon PPC Account Dashboard", fontsize=22, fontweight="bold")
    fig.text(0.04, 0.925, f"Synthetic data  ·  {d0:%b %d} – {d1:%b %d, %Y}  ·  Sponsored Products, Brands & Display",
             fontsize=11, color=INK2)

    # KPI tiles
    tiles = [("Ad spend", money(k["Ad spend"])), ("Total sales", money(k["Total sales"])),
             ("Ad sales", money(k["Ad sales"])), ("Organic sales", money(k["Organic sales"])),
             ("Sessions", f"{k['Sessions']:,.0f}"), ("Orders", f"{k['Orders']:,.0f}"),
             ("Units", f"{k['Units']:,.0f}"), ("ACoS", f"{k['ACoS']:.1%}"),
             ("TACoS", f"{k['TACoS']:.1%}"), ("ROAS", f"{k['ROAS']:.2f}")]
    tile_ax = fig.add_subplot(gs[0, :])
    tile_ax.axis("off")
    n = len(tiles)
    for i, (name, val) in enumerate(tiles):
        x0 = i / n
        tile_ax.add_patch(plt.Rectangle((x0 + 0.003, 0), 1 / n - 0.008, 1, transform=tile_ax.transAxes,
                                        facecolor=CARD, edgecolor=GRID, linewidth=1))
        tile_ax.text(x0 + 0.012, 0.68, name, transform=tile_ax.transAxes, fontsize=10, color=INK2)
        tile_ax.text(x0 + 0.012, 0.2, val, transform=tile_ax.transAxes, fontsize=17, fontweight="bold")

    # 1. Weekly ad spend by ad type (stacked)
    ax = fig.add_subplot(gs[1, :3])
    style(ax, "Weekly ad spend by ad type")
    bottom = pd.Series(0.0, index=w.index)
    for a in ["SP", "SB", "SD"]:
        ax.bar(x, w[a], bottom=bottom, color=COLORS[a], width=0.7, edgecolor=CARD, linewidth=2, label=a)
        bottom += w[a]
    ax.set_xticks(list(x)[::2], labels[::2])
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: money(v)))
    ax.legend(ncol=3, frameon=False, loc="upper left", bbox_to_anchor=(0, 1.0))
    ax.set_ylim(0, bottom.max() * 1.25)
    sb_up = w.index.get_loc(w[w["SB"] > w["SB"].iloc[:8].mean() * 1.4].index[0])
    ax.annotate("SB budget scaled up", xy=(sb_up, bottom.iloc[sb_up]), xytext=(sb_up - 4.5, bottom.max() * 1.13),
                fontsize=9.5, color=INK, arrowprops=dict(arrowstyle="->", color=INK2))

    # 2. ACoS vs TACoS
    ax = fig.add_subplot(gs[1, 3:])
    style(ax, "ACoS vs TACoS (weekly)")
    ax.plot(x, w["ACoS"], color=ACOS_C, linewidth=2.2, marker="o", markersize=5)
    ax.plot(x, w["TACoS"], color=TACOS_C, linewidth=2.2, marker="o", markersize=5)
    last = len(w) - 1
    ax.text(last + 0.3, w["ACoS"].iloc[-1], f"ACoS {w['ACoS'].iloc[-1]:.0%}", va="center", fontsize=10)
    ax.text(last + 0.3, w["TACoS"].iloc[-1], f"TACoS {w['TACoS'].iloc[-1]:.0%}", va="center", fontsize=10)
    ax.set_xlim(-0.5, last + 2.6)
    ax.set_ylim(0, 0.45)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0, decimals=0))
    ax.set_xticks(list(x)[::2], labels[::2])
    ax.text(0, 0.41, "ACoS = ad spend ÷ ad sales     TACoS = ad spend ÷ total sales", fontsize=9, color=INK2)

    # 3. Ad vs organic sales
    ax = fig.add_subplot(gs[2, :2])
    style(ax, "Sales: ad vs organic (weekly)")
    ax.bar(x, w["ad_sales"], color=AD_SALES, width=0.7, edgecolor=CARD, linewidth=2, label="Ad sales")
    ax.bar(x, w["organic_sales"], bottom=w["ad_sales"], color=ORGANIC, width=0.7, edgecolor=CARD,
           linewidth=2, label="Organic sales")
    ax.set_xticks(list(x)[::3], labels[::3])
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: money(v)))
    ax.set_ylim(0, w["total_sales"].max() * 1.3)
    ax.legend(ncol=2, frameon=False, loc="upper left")

    # 4. Spend and ACoS by ad type
    ax = fig.add_subplot(gs[2, 2:4])
    style(ax, "Spend and ACoS by ad type (full period)")
    ax.grid(False)
    ys = range(3)
    ax.barh(ys, t["spend"], color=[COLORS[a] for a in t.index], height=0.55)
    for i, (a, r) in enumerate(t.iterrows()):
        ax.text(r["spend"] + t["spend"].max() * 0.02, i, f"{money(r['spend'])}  ·  ACoS {r['ACoS']:.0%}",
                va="center", fontsize=10)
    ax.set_yticks(list(ys), ["SP", "SB", "SD"])
    ax.invert_yaxis()
    ax.set_xlim(0, t["spend"].max() * 1.7)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)

    # 5. Insights
    ax = fig.add_subplot(gs[2, 4:])
    ax.set_facecolor(CARD)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(True); s.set_color(GRID)
    ax.set_title("What this means", loc="left", fontsize=12, fontweight="bold", pad=10)
    y = 0.93
    for note in notes:
        wrapped = textwrap.fill(note, 52)
        ax.text(0.04, y, "•", fontsize=11, va="top", transform=ax.transAxes)
        ax.text(0.09, y, wrapped, fontsize=9.6, va="top", transform=ax.transAxes, linespacing=1.4)
        y -= 0.1 + 0.083 * wrapped.count("\n") + 0.08

    out = ROOT / "assets"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "dashboard.png", facecolor=PAGE)
    print("Saved", out / "dashboard.png")


if __name__ == "__main__":
    main()
