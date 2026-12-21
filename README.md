# Amazon PPC account dashboard

An account-level dashboard for Amazon ads (Sponsored Products, Sponsored Brands and Sponsored Display). It puts each campaign's numbers next to the whole account's: ACoS next to TACoS, ad sales next to organic sales, and how fast the monthly budget is being used.

I built it while learning Amazon advertising at work. Before I helped build an in-house PPC module to replace the paid third-party software we were using, I spent weeks learning how PPC decisions actually get made. That meant a lot of reading and hands-on work alongside our Senior PPC Manager. This repo is where I put that into practice. My notes from that research are at the bottom.

Everything here runs on made-up data. No company data, numbers, names or internal details are included.

![Amazon PPC account dashboard on synthetic data](assets/dashboard.svg)

## Why look at the whole account

Most PPC reports show one campaign at a time, and that hides a few things:

- A campaign at 40% ACoS looks like it's failing. If account TACoS is flat, though, that spend may be lifting organic sales.
- A campaign can look efficient while the account as a whole runs out of budget before the month ends.
- Ad sales on their own don't tell you whether the business is getting less dependent on ads over time.

So the dashboard shows campaign metrics next to account metrics, and a short "What this means" panel says in plain words what changed.

## What's on it

| Section | What it shows |
|---|---|
| KPI tiles | Ad spend, total sales, ad sales, organic sales, sessions, orders, units, ACoS, TACoS, ROAS |
| Weekly ad spend by ad type | Sponsored Products (SP), Sponsored Brands (SB), Sponsored Display (SD) |
| ACoS vs TACoS | How efficient the ads are on their own vs. what they cost against all sales |
| Sales: ad vs organic | How much revenue comes from ads and how much from organic search |
| By ad type | Spend, sales, CTR, CPC, CVR, ACoS and ROAS for SP, SB and SD |
| What this means | Rule-based notes, e.g. *"SB spend is up 62% and its ACoS rose, but account TACoS held steady"*, and budget pacing (*"budget runs out on Dec 29"*) |

The fake data has one situation built in on purpose. In mid-November the Sponsored Brands budget goes up: SB's ACoS rises, but organic sales grow and account TACoS stays flat. On a campaign report SB looks worse. At the account level it's fine. That's the case the dashboard is meant to catch.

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

This is roughly what I worked through before writing the build roadmap for the in-house module, partly from reading and partly from working with our Senior PPC Manager.

**The funnel.** Awareness, then clicks, add to cart, purchase, repeat purchase and loyalty. SB and SB Video do most of their work near the top, SP sits closer to the purchase, and SD brings back shoppers who already showed interest.

**How an account is structured.** Portfolio → campaign → ad group → ads and targets. Naming matters more than it sounds, because a good name tells you what a campaign is for without opening it. It's also easy to end up with two of your own campaigns bidding on the same search term.

**Campaign and targeting types.**
- Ad types: Sponsored Products, Sponsored Brands (including video), Sponsored Display
- Auto targeting: close match, loose match, substitutes, complements
- Manual keywords: broad, phrase, exact
- Product targeting: single ASINs and whole categories
- Negatives: negative exact, negative phrase, negative products
- Campaigns by goal: research, performance, brand defense, competitor, launch

**Deeper analysis.**
1. Search term cannibalization: your own campaigns splitting one search term
2. Keyword harvesting and migration: moving winners from auto or broad into exact, then negating them where they came from
3. Placement bids: top of search vs. rest of search vs. product pages
4. Dayparting: which hours and days actually convert
5. N-gram analysis: splitting search terms into word patterns to find waste at scale
6. ASIN targeting and conquesting: showing up on competitors' product pages
7. Match-type overlap: which match type really wins a given search term
8. Organic rank and PPC: how ad sales and organic rank move together
9. Budget pacing and allocation: so the best campaigns don't run dry early
10. When to negate a search term: has it had enough clicks to judge, or does it just need more time?

**Looking at paid tools first.** Before writing the spec for our own version, I went through public walkthroughs and documentation of established PPC software to see what teams actually pay for. We didn't need most of it. The features I cared about were the ones that protect margin, like bulk keyword extraction, n-gram analysis and clear action buckets (negate vs. pause), and the plan was a lighter version built around how our team works.

## Related

- [amazon-ppc-ngram-triage](https://github.com/vishesh-techy/amazon-ppc-ngram-triage): the n-gram analysis and negation logic from items 5 and 10, with a probability test that tells wasted spend apart from bad luck.

---

All data in this repo is synthetic. It's a personal learning project built on public information and general Amazon PPC concepts, and it contains no confidential information from any employer.

Vishesh Gyanchandani · [LinkedIn](https://www.linkedin.com/in/vishesh-gyanchandanii) · vigyan86@gmail.com
