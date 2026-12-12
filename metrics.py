"""Shared metric definitions and the rule-based insights used by the dashboard."""

import pandas as pd


def safe_div(a, b):
    return a / b if b else 0.0


def kpis(ads: pd.DataFrame, account: pd.DataFrame) -> dict:
    spend = ads["spend"].sum()
    ad_sales = ads["sales"].sum()
    total_sales = account["total_sales"].sum()
    return {
        "Ad spend": spend,
        "Total sales": total_sales,
        "Ad sales": ad_sales,
        "Organic sales": account["organic_sales"].sum(),
        "Sessions": account["sessions"].sum(),
        "Orders": account["orders"].sum(),
        "Units": account["units"].sum(),
        "ACoS": safe_div(spend, ad_sales),
        "TACoS": safe_div(spend, total_sales),
        "ROAS": safe_div(ad_sales, spend),
        "Organic share": safe_div(account["organic_sales"].sum(), total_sales),
    }


def by_ad_type(ads: pd.DataFrame) -> pd.DataFrame:
    g = ads.groupby("ad_type")[["impressions", "clicks", "spend", "orders", "units", "sales"]].sum()
    g["CTR"] = g["clicks"] / g["impressions"]
    g["CPC"] = g["spend"] / g["clicks"]
    g["CVR"] = g["orders"] / g["clicks"]
    g["ACoS"] = g["spend"] / g["sales"]
    g["ROAS"] = g["sales"] / g["spend"]
    return g.reindex(["SP", "SB", "SD"])


def weekly(ads: pd.DataFrame, account: pd.DataFrame) -> pd.DataFrame:
    """Weekly account view: spend by ad type, sales split, ACoS and TACoS."""
    spend = ads.pivot_table(index="date", columns="ad_type", values="spend", aggfunc="sum")
    df = account.set_index("date").join(spend)
    w = df.resample("W-SUN").sum(numeric_only=True)
    w["ACoS"] = w["ad_spend"] / w["ad_sales"]
    w["TACoS"] = w["ad_spend"] / w["total_sales"]
    w["Organic share"] = w["organic_sales"] / w["total_sales"]
    return w


def insights(ads: pd.DataFrame, account: pd.DataFrame, monthly_budget: float = 20000.0) -> list[str]:
    """Plain-language flags. Each compares the last 4 weeks with the 4 weeks before."""
    out = []
    end = account["date"].max()
    recent = lambda d: d[d["date"] > end - pd.Timedelta(days=28)]
    prior = lambda d: d[(d["date"] <= end - pd.Timedelta(days=28)) & (d["date"] > end - pd.Timedelta(days=56))]

    # 1. ACoS vs TACoS: is a "bad" ACoS actually hurting the account?
    for ad_type in ["SP", "SB", "SD"]:
        a_now, a_then = recent(ads[ads.ad_type == ad_type]), prior(ads[ads.ad_type == ad_type])
        spend_chg = safe_div(a_now.spend.sum(), a_then.spend.sum()) - 1
        acos_now = safe_div(a_now.spend.sum(), a_now.sales.sum())
        acos_then = safe_div(a_then.spend.sum(), a_then.sales.sum())
        if spend_chg > 0.25 and acos_now > acos_then:
            t_now = safe_div(recent(account).ad_spend.sum(), recent(account).total_sales.sum())
            t_then = safe_div(prior(account).ad_spend.sum(), prior(account).total_sales.sum())
            verdict = ("account TACoS held steady, so the extra spend looks like it is supporting organic sales"
                       if t_now <= t_then + 0.01 else
                       "account TACoS rose too, so review this spend")
            out.append(f"{ad_type} spend is up {spend_chg:.0%} and its ACoS rose from {acos_then:.0%} to "
                       f"{acos_now:.0%}, but {verdict} ({t_then:.1%} to {t_now:.1%}).")

    # 2. Organic share trend
    o_now = safe_div(recent(account).organic_sales.sum(), recent(account).total_sales.sum())
    o_then = safe_div(prior(account).organic_sales.sum(), prior(account).total_sales.sum())
    direction = "up" if o_now > o_then else "down"
    out.append(f"Organic share of sales is {direction}: {o_then:.0%} to {o_now:.0%} over the last 4 weeks.")

    # 3. Budget pacing for the current month
    month = account[account["date"].dt.to_period("M") == end.to_period("M")]
    if len(month):
        daily_rate = month["ad_spend"].tail(7).mean()
        spent = month["ad_spend"].sum()
        remaining_days = int((monthly_budget - spent) // daily_rate) if daily_rate else 0
        runout = end + pd.Timedelta(days=remaining_days)
        days_in_month = end.days_in_month
        if runout.month == end.month and runout.day < days_in_month:
            out.append(f"At the last 7 days' spend rate, the {end:%B} budget runs out on "
                       f"{runout:%b} {runout.day}, {days_in_month - runout.day} day{'s' if days_in_month - runout.day != 1 else ''} before month end.")
        else:
            out.append(f"At the current rate, the {end:%B} budget lasts the full month.")
    return out
