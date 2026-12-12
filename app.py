"""
Amazon PPC account dashboard (Streamlit).

    pip install -r requirements.txt
    python generate_data.py
    streamlit run app.py
"""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

import metrics as m

ROOT = Path(__file__).parent
COLORS = {"SP": "#257de0", "SB": "#f47230", "SD": "#00b894"}

st.set_page_config(page_title="Amazon PPC Account Dashboard", layout="wide")


@st.cache_data
def load():
    data = ROOT / "data"
    if not (data / "daily_ads.csv").exists():
        import generate_data
        generate_data.main()
    ads = pd.read_csv(data / "daily_ads.csv", parse_dates=["date"])
    acc = pd.read_csv(data / "daily_account.csv", parse_dates=["date"])
    return ads, acc


ads_all, acc_all = load()

st.title("Amazon PPC Account Dashboard")
st.caption("Synthetic data only. Built to show campaign numbers in account-level context.")

# Filters
c1, c2 = st.columns([2, 3])
d_min, d_max = acc_all["date"].min().date(), acc_all["date"].max().date()
start, end = c1.date_input("Date range", (d_min, d_max), min_value=d_min, max_value=d_max)
types = c2.multiselect("Ad types", ["SP", "SB", "SD"], default=["SP", "SB", "SD"])

mask = lambda d: d[(d["date"].dt.date >= start) & (d["date"].dt.date <= end)]
ads = mask(ads_all[ads_all["ad_type"].isin(types)])
acc = mask(acc_all).copy()
# Recompute account ad columns for the selected ad types
daily_sel = ads.groupby("date")[["spend", "sales"]].sum()
acc = acc.set_index("date")
acc["ad_spend"] = daily_sel["spend"].reindex(acc.index).fillna(0)
acc["ad_sales"] = daily_sel["sales"].reindex(acc.index).fillna(0)
acc["total_sales"] = acc["ad_sales"] + acc["organic_sales"]
acc = acc.reset_index()

# KPI tiles
k = m.kpis(ads, acc)
cols = st.columns(5)
fmt = {"ACoS": "{:.1%}", "TACoS": "{:.1%}", "Organic share": "{:.1%}", "ROAS": "{:.2f}",
       "Sessions": "{:,.0f}", "Orders": "{:,.0f}", "Units": "{:,.0f}"}
for i, (name, val) in enumerate(k.items()):
    if name == "Organic share":
        continue
    cols[i % 5].metric(name, fmt.get(name, "${:,.0f}").format(val))

w = m.weekly(ads, acc).reset_index()

left, right = st.columns(2)
with left:
    st.subheader("Weekly ad spend by ad type")
    spend = w.melt("date", [t for t in types if t in w], var_name="Ad type", value_name="Spend")
    st.altair_chart(
        alt.Chart(spend).mark_bar().encode(
            x=alt.X("date:T", title=None),
            y=alt.Y("Spend:Q", title="Spend ($)"),
            color=alt.Color("Ad type:N", scale=alt.Scale(domain=list(COLORS), range=list(COLORS.values()))),
            tooltip=["date:T", "Ad type", alt.Tooltip("Spend:Q", format="$,.0f")],
        ), width="stretch")
with right:
    st.subheader("ACoS vs TACoS (weekly)")
    eff = w.melt("date", ["ACoS", "TACoS"], var_name="Metric", value_name="Value")
    st.altair_chart(
        alt.Chart(eff).mark_line(point=True).encode(
            x=alt.X("date:T", title=None),
            y=alt.Y("Value:Q", axis=alt.Axis(format="%"), title=None),
            color=alt.Color("Metric:N", scale=alt.Scale(range=["#257de0", "#f47230"])),
            tooltip=["date:T", "Metric", alt.Tooltip("Value:Q", format=".1%")],
        ), width="stretch")
    st.caption("ACoS = ad spend ÷ ad sales. TACoS = ad spend ÷ total sales. "
               "Rising ACoS with flat TACoS usually means ads are also lifting organic sales.")

left, mid, right = st.columns([3, 2, 2])
with left:
    st.subheader("Sales: ad vs organic")
    sales = w.rename(columns={"ad_sales": "Ad sales", "organic_sales": "Organic sales"}) \
             .melt("date", ["Ad sales", "Organic sales"], var_name="Source", value_name="Sales")
    st.altair_chart(
        alt.Chart(sales).mark_bar().encode(
            x=alt.X("date:T", title=None),
            y=alt.Y("Sales:Q", title="Sales ($)"),
            color=alt.Color("Source:N", scale=alt.Scale(range=["#6a4ce2", "#f2a600"])),
            tooltip=["date:T", "Source", alt.Tooltip("Sales:Q", format="$,.0f")],
        ), width="stretch")
with mid:
    st.subheader("By ad type")
    t = m.by_ad_type(ads).dropna(how="all")
    st.dataframe(
        t[["spend", "sales", "CTR", "CPC", "CVR", "ACoS", "ROAS"]].style.format({
            "spend": "${:,.0f}", "sales": "${:,.0f}", "CTR": "{:.2%}", "CPC": "${:.2f}",
            "CVR": "{:.1%}", "ACoS": "{:.1%}", "ROAS": "{:.2f}"}),
        width="stretch")
with right:
    st.subheader("What this means")
    for note in m.insights(ads, acc):
        st.markdown(f"- {note}")

with st.expander("Raw data"):
    st.dataframe(acc, width="stretch")
