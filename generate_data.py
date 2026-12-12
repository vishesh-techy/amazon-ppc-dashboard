"""
Generate a synthetic Amazon advertising dataset for the dashboard.

Every number here is made up. The generator follows the rules real Amazon
data follows, so the dashboard behaves like the real thing:

  * sessions  >  orders        (most visitors don't buy)
  * units     >= orders        (an order can hold more than one unit)
  * total sales = ad sales + organic sales
  * ACoS  = ad spend / ad sales
  * TACoS = ad spend / total sales   (so TACoS is always lower than ACoS)

The story built into the data: Sponsored Brands spend is scaled up partway
through the period. ACoS rises, but organic sales grow and TACoS stays flat,
which is the "one campaign looks bad, the account looks fine" case.

Usage:
    python generate_data.py            # writes data/daily_ads.csv and data/daily_account.csv
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
START = "2026-09-14"
DAYS = 91
SB_SCALE_UP_DAY = 63          # day Sponsored Brands budget is increased

# Base daily profile per ad type: (spend, CPC, CTR, CVR, avg order value, units per order)
AD_TYPES = {
    "SP": dict(spend=420.0, cpc=0.95, ctr=0.0045, cvr=0.115, aov=31.0, upo=1.18),
    "SB": dict(spend=110.0, cpc=1.30, ctr=0.0030, cvr=0.075, aov=44.0, upo=1.22),
    "SD": dict(spend=60.0,  cpc=0.70, ctr=0.0018, cvr=0.055, aov=29.0, upo=1.10),
}


def weekly_wave(day_index: np.ndarray, amplitude: float) -> np.ndarray:
    """Weekend lift: shoppers browse more on Saturday and Sunday."""
    dates = pd.date_range(START, periods=len(day_index))
    weekend = dates.dayofweek.isin([5, 6]).astype(float)
    return 1 + amplitude * weekend


def generate(seed: int = SEED):
    rng = np.random.default_rng(seed)
    days = np.arange(DAYS)
    dates = pd.date_range(START, periods=DAYS)
    wave = weekly_wave(days, 0.12)

    ad_rows = []
    for ad_type, p in AD_TYPES.items():
        spend = p["spend"] * wave * rng.normal(1, 0.08, DAYS)
        cpc = p["cpc"] * rng.normal(1, 0.05, DAYS)
        cvr = p["cvr"] * rng.normal(1, 0.10, DAYS)

        if ad_type == "SB":
            # Budget scaled up: spend rises 70%, CPC rises (pushing into pricier
            # auctions) and CVR dips a little on the new, broader traffic.
            after = days >= SB_SCALE_UP_DAY
            spend = np.where(after, spend * 1.7, spend)
            cpc = np.where(after, cpc * 1.12, cpc)
            cvr = np.where(after, cvr * 0.9, cvr)

        clicks = np.maximum(1, np.round(spend / cpc)).astype(int)
        spend = clicks * cpc                               # keep spend = clicks x CPC
        impressions = np.round(clicks / (p["ctr"] * rng.normal(1, 0.06, DAYS))).astype(int)
        orders = rng.binomial(clicks, np.clip(cvr, 0.005, 0.5))
        units = orders + rng.binomial(orders, p["upo"] - 1)
        sales = orders * p["aov"] * rng.normal(1, 0.04, DAYS)

        ad_rows.append(pd.DataFrame({
            "date": dates, "ad_type": ad_type,
            "impressions": impressions, "clicks": clicks,
            "spend": spend.round(2), "orders": orders, "units": units,
            "sales": sales.round(2),
        }))

    ads = pd.concat(ad_rows, ignore_index=True)

    # Organic side. Branded awareness from SB lifts organic demand with a lag,
    # and organic slowly grows as ad-driven sales improve ranking.
    trend = 1 + 0.0025 * days
    halo = np.where(days >= SB_SCALE_UP_DAY + 7, 1.14, 1.0)
    organic_orders = rng.poisson(118 * wave * trend * halo)
    organic_units = organic_orders + rng.binomial(organic_orders, 0.17)
    organic_sales = organic_orders * 30.5 * rng.normal(1, 0.03, DAYS)

    daily_ads = ads.groupby("date")[["spend", "orders", "units", "sales"]].sum()
    total_orders = daily_ads["orders"].values + organic_orders
    # Unit session percentage around 11-13%: sessions are far above orders.
    sessions = np.round(total_orders / rng.normal(0.12, 0.006, DAYS)).astype(int)

    account = pd.DataFrame({
        "date": dates,
        "sessions": sessions,
        "orders": total_orders,
        "units": daily_ads["units"].values + organic_units,
        "ad_sales": daily_ads["sales"].values.round(2),
        "organic_sales": organic_sales.round(2),
        "ad_spend": daily_ads["spend"].values.round(2),
    })
    account["total_sales"] = (account["ad_sales"] + account["organic_sales"]).round(2)
    return ads, account


def main():
    out = Path(__file__).parent / "data"
    out.mkdir(exist_ok=True)
    ads, account = generate()
    ads.to_csv(out / "daily_ads.csv", index=False)
    account.to_csv(out / "daily_account.csv", index=False)
    print(f"Wrote {len(ads)} ad rows and {len(account)} account rows to {out}/")


if __name__ == "__main__":
    main()
