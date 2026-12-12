"""
Render a static SVG of the dashboard (assets/dashboard.svg) for the README.
Pure Python, no plotting library needed.

    python render_dashboard.py
"""

import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

import pandas as pd

import metrics as m

ROOT = Path(__file__).parent
W, H = 1600, 1000
INK, INK2, GRID, PAGE, CARD = "#191919", "#666666", "#e6e6e6", "#f9f9f9", "#ffffff"
COLORS = {"SP": "#257de0", "SB": "#f47230", "SD": "#00b894"}
AD_SALES, ORGANIC = "#6a4ce2", "#f2a600"

out = []


def add(s):
    out.append(s)


def text(x, y, s, size=13, color=INK, weight=None, anchor=None):
    a = f' font-weight="{weight}"' if weight else ""
    a += f' text-anchor="{anchor}"' if anchor else ""
    add(f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{color}"{a}>{escape(s)}</text>')


def rect(x, y, w, h, fill, stroke=None, rx=0):
    s = f' stroke="{stroke}"' if stroke else ""
    r = f' rx="{rx}"' if rx else ""
    add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"{s}{r}/>')


def money(v):
    return f"${v/1000:,.1f}K" if v >= 1000 else f"${v:,.0f}"


def card(x, y, w, h, title):
    rect(x, y, w, h, CARD, GRID, 8)
    text(x + 20, y + 32, title, 16, weight="bold")


def axis(x, y, w, h, vmax, fmt, steps=4):
    """Gridlines and y labels for a plot area (x, y = top-left)."""
    for i in range(steps + 1):
        v = vmax * i / steps
        yy = y + h - h * i / steps
        add(f'<line x1="{x}" y1="{yy:.1f}" x2="{x + w}" y2="{yy:.1f}" stroke="{GRID}"/>')
        text(x - 8, yy + 4, fmt(v), 11, INK2, anchor="end")


def xlabels(x, w, n, labels, y, every):
    step = w / n
    for i in range(0, n, every):
        text(x + step * (i + 0.5), y, labels[i], 11, INK2, anchor="middle")


def legend(x, y, items):
    for name, color in items:
        rect(x, y - 10, 12, 12, color, rx=2)
        text(x + 18, y, name, 12, INK2)
        x += 30 + 8 * len(name)


def main():
    ads = pd.read_csv(ROOT / "data/daily_ads.csv", parse_dates=["date"])
    acc = pd.read_csv(ROOT / "data/daily_account.csv", parse_dates=["date"])
    k, w, t, notes = m.kpis(ads, acc), m.weekly(ads, acc), m.by_ad_type(ads), m.insights(ads, acc)
    labels = [d.strftime("%b %d") for d in w.index]
    n = len(w)

    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">')
    rect(0, 0, W, H, PAGE)
    text(40, 58, "Amazon PPC Account Dashboard", 30, weight="bold")
    d0, d1 = acc["date"].min(), acc["date"].max()
    text(40, 86, f"Synthetic data · {d0:%b %d} – {d1:%b %d, %Y} · Sponsored Products, Brands & Display", 15, INK2)

    # KPI tiles
    tiles = [("Ad spend", money(k["Ad spend"])), ("Total sales", money(k["Total sales"])),
             ("Ad sales", money(k["Ad sales"])), ("Organic sales", money(k["Organic sales"])),
             ("Sessions", f"{k['Sessions']:,.0f}"), ("Orders", f"{k['Orders']:,.0f}"),
             ("Units", f"{k['Units']:,.0f}"), ("ACoS", f"{k['ACoS']:.1%}"),
             ("TACoS", f"{k['TACoS']:.1%}"), ("ROAS", f"{k['ROAS']:.2f}")]
    tw = (W - 80 - 9 * 12) / 10
    for i, (name, val) in enumerate(tiles):
        x = 40 + i * (tw + 12)
        rect(x, 110, tw, 84, CARD, GRID, 8)
        text(x + 14, 138, name, 13, INK2)
        text(x + 14, 175, val, 22, weight="bold")

    # 1. Weekly ad spend by ad type
    cx, cy, cw, ch = 40, 216, 754, 360
    card(cx, cy, cw, ch, "Weekly ad spend by ad type")
    px, py, pw, ph = cx + 70, cy + 80, cw - 95, ch - 125
    total = w[["SP", "SB", "SD"]].sum(axis=1)
    vmax = 6000
    axis(px, py, pw, ph, vmax, money, 3)
    step = pw / n
    for i, (_, r) in enumerate(w.iterrows()):
        base = py + ph
        for a in ["SP", "SB", "SD"]:
            hh = ph * r[a] / vmax
            rect(px + step * i + step * 0.15, base - hh, step * 0.7, max(hh - 2, 0), COLORS[a])
            base -= hh
    xlabels(px, pw, n, labels, py + ph + 20, 2)
    legend(cx + 20, cy + 60, [("SP", COLORS["SP"]), ("SB", COLORS["SB"]), ("SD", COLORS["SD"])])
    up = next(i for i in range(n) if w["SB"].iloc[i] > w["SB"].iloc[:8].mean() * 1.4)
    ax_, ay_ = px + step * (up + 0.5), py + ph - ph * total.iloc[up] / vmax - 6
    add(f'<line x1="{ax_ - 70:.0f}" y1="{ay_ - 28:.0f}" x2="{ax_:.0f}" y2="{ay_:.0f}" stroke="{INK2}"/>')
    text(ax_ - 75, ay_ - 32, "SB budget scaled up", 12, anchor="end")

    # 2. ACoS vs TACoS
    cx = 806
    card(cx, cy, cw, ch, "ACoS vs TACoS (weekly)")
    px, pw = cx + 60, cw - 160
    axis(px, py, pw, ph, 0.45, lambda v: f"{v:.0%}", 3)
    text(cx + 20, cy + 60, "ACoS = ad spend ÷ ad sales · TACoS = ad spend ÷ total sales", 12, INK2)
    step = pw / n
    for col, color in [("ACoS", COLORS["SP"]), ("TACoS", COLORS["SB"])]:
        pts = [(px + step * (i + 0.5), py + ph - ph * v / 0.45) for i, v in enumerate(w[col])]
        add(f'<polyline fill="none" stroke="{color}" stroke-width="2.5" points="'
            + " ".join(f"{x:.0f},{y:.0f}" for x, y in pts) + '"/>')
        for x, y in pts:
            add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="4.5" fill="{color}" stroke="{CARD}" stroke-width="2"/>')
        text(pts[-1][0] + 12, pts[-1][1] + 4, f"{col} {w[col].iloc[-1]:.0%}", 13, weight="bold")
    xlabels(px, pw, n, labels, py + ph + 20, 2)

    # 3. Sales: ad vs organic
    cx, cy, cw, ch = 40, 588, 500, 372
    card(cx, cy, cw, ch, "Sales: ad vs organic (weekly)")
    px, py, pw, ph = cx + 70, cy + 80, cw - 95, ch - 125
    vmax = 60000
    axis(px, py, pw, ph, vmax, money, 3)
    step = pw / n
    for i, (_, r) in enumerate(w.iterrows()):
        h1 = ph * r["ad_sales"] / vmax
        h2 = ph * r["organic_sales"] / vmax
        rect(px + step * i + step * 0.15, py + ph - h1, step * 0.7, h1, AD_SALES)
        rect(px + step * i + step * 0.15, py + ph - h1 - h2, step * 0.7, h2 - 2, ORGANIC)
    xlabels(px, pw, n, labels, py + ph + 20, 3)
    legend(cx + 20, cy + 60, [("Ad sales", AD_SALES), ("Organic sales", ORGANIC)])

    # 4. Spend and ACoS by ad type
    cx, cw = 552, 500
    card(cx, cy, cw, ch, "Spend and ACoS by ad type (full period)")
    smax = t["spend"].max()
    for i, (a, r) in enumerate(t.iterrows()):
        y = cy + 80 + i * 92
        text(cx + 20, y + 32, a, 14, INK2, weight="bold")
        bw = 260 * r["spend"] / smax
        rect(cx + 60, y + 10, bw, 34, COLORS[a], rx=3)
        text(cx + 70 + bw, y + 32, f"{money(r['spend'])} · ACoS {r['ACoS']:.0%}", 14)

    # 5. What this means
    cx, cw = 1064, 496
    card(cx, cy, cw, ch, "What this means")
    y = cy + 70
    for note in notes:
        lines = textwrap.wrap(note, 54)
        text(cx + 22, y, "•", 16)
        for line in lines:
            text(cx + 40, y, line, 14)
            y += 21
        y += 22

    add("</svg>")
    path = ROOT / "assets"
    path.mkdir(exist_ok=True)
    (path / "dashboard.svg").write_text("\n".join(out), encoding="utf-8")
    print("Saved", path / "dashboard.svg")


if __name__ == "__main__":
    main()
