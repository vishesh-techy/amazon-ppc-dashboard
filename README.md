# Amazon PPC account dashboard

A dashboard for Amazon ads (Sponsored Products, Sponsored Brands and Sponsored Display) that looks at the whole account, not just the ads. ACoS sits next to TACoS, ad sales next to organic sales, and you can see how fast the monthly budget is going.

I built it while learning Amazon advertising at work. Before I helped build an in-house PPC module to replace the paid third-party software we were using, I spent weeks just learning how PPC decisions actually get made. Lots of reading, and lots of hands-on work with our Senior PPC Manager. This repo is me putting that into practice.

Everything here runs on made-up data. Nothing in it comes from the company.

![Amazon PPC account dashboard on synthetic data](assets/dashboard.svg)

## Why look at the whole account

Most PPC reports show one campaign at a time. That hides a few things:

- A campaign at 40% ACoS looks like it's failing. But if account TACoS is flat, that spend might be lifting organic sales.
- A campaign can look great while the account runs out of budget before the month ends.
- Ad sales on their own don't tell you whether the business is getting less dependent on ads over time.

So I put both side by side, and added a small "What this means" panel that says what changed in plain words.

## What's on it

| Section | What it shows |
|---|---|
| KPI tiles | Ad spend, total sales, ad sales, organic sales, sessions, orders, units, ACoS, TACoS, ROAS |
| Weekly ad spend by ad type | Sponsored Products (SP), Sponsored Brands (SB), Sponsored Display (SD) |
| ACoS vs TACoS | How efficient the ads are on their own vs. what they cost against all sales |
| Sales: ad vs organic | How much revenue comes from ads and how much from organic search |
| By ad type | Spend, sales, CTR, CPC, CVR, ACoS and ROAS for SP, SB and SD |
| What this means | Rule-based notes, e.g. *"SB spend is up 62% and its ACoS rose, but account TACoS held steady"*, and budget pacing (*"budget runs out on Dec 29"*) |

I built one situation into the fake data on purpose. In mid-November the Sponsored Brands budget goes up. SB's ACoS rises, but organic sales grow and account TACoS stays flat. If you only look at the campaign report, SB got worse. Look at the account and it's fine. That's exactly the case I wanted the dashboard to catch.

## Run it

```bash
git clone https://github.com/vishesh-techy/amazon-ppc-dashboard.git
cd amazon-ppc-dashboard
pip install -r requirements.txt
python generate_data.py        # writes data/daily_ads.csv and data/daily_account.csv
streamlit run app.py           # the dashboard, with date and ad-type filters
python render_dashboard.py     # optional: redraws assets/dashboard.svg
pytest                         # 7 tests
```

| File | What it does |
|---|---|
| `generate_data.py` | Builds 13 weeks of fake daily data (seeded, so you get the same numbers every time) |
| `metrics.py` | Metric definitions, weekly rollups and the rules behind "What this means" |
| `app.py` | The Streamlit dashboard |
| `render_dashboard.py` | Draws the static image at the top of this README |
| `test_metrics.py` | Checks the data rules below, the metric formulas and that the SB case gets flagged |

The generator follows the same rules real Amazon data does, so the numbers agree with each other: sessions are far higher than orders, units are never fewer than orders, total sales = ad sales + organic sales, and TACoS is always lower than ACoS.

## Metrics

| Metric | Meaning |
|---|---|
| Impression | One time an ad is shown |
| CTR | Clicks ÷ impressions |
| CPC | Spend ÷ clicks |
| CVR | Orders ÷ clicks |
| ACoS | Ad spend ÷ ad sales |
| TACoS | Ad spend ÷ total sales (ad + organic) |
| ROAS | Ad sales ÷ ad spend |
| Organic share | Organic sales ÷ total sales |
| Break-even ACoS | Profit margin before ad spend. Above it, each ad sale loses money |

## Notes from the research

I kept my notes from before the build: how accounts are structured, targeting types, harvesting, pacing, when to negate. They got long so they have [their own page](docs/ppc-research-notes.md).

## Related

- [amazon-ppc-ngram-triage](https://github.com/vishesh-techy/amazon-ppc-ngram-triage): the n-gram and negation part, with a probability test that tells wasted spend apart from bad luck.

---

All the data here is synthetic. This is a personal learning project built on public information and general Amazon PPC concepts, there's no confidential information from any employer in it.

Vishesh Gyanchandani · [LinkedIn](https://www.linkedin.com/in/vishesh-gyanchandanii) · vigyan86@gmail.com
