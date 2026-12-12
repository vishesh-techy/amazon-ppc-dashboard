# Amazon PPC Account Dashboard

**Learning a domain well enough to build for it.** Before I helped build an in-house PPC module to replace paid third-party software, I spent weeks learning Amazon advertising from the ground up: hours of research, plus hands-on work alongside a Senior PPC Manager. This repo shows what that research turned into: an account-level dashboard that puts every campaign number in context.

Everything here runs on **synthetic data**. No company data, numbers, names or internal details are included.

![Amazon PPC account dashboard on synthetic data](assets/dashboard.svg)

## The idea: a campaign only makes sense next to the whole account

Many PPC reports show one campaign at a time. That hides the questions that actually matter:

- A campaign at 40% ACoS looks like it's failing. But if account **TACoS** is flat, that spend may be lifting organic sales.
- A campaign can look efficient while the account **runs out of budget** before month end.
- Ad sales alone don't show whether the business is becoming **less dependent on ads** over time.

So this dashboard shows campaign-level metrics next to account-level ones and adds a short **"What this means"** panel with plain-language findings.

## What's on the dashboard

| Section | What it shows |
|---|---|
| KPI tiles | Ad spend, total sales, ad sales, organic sales, sessions, orders, units, ACoS, TACoS, ROAS |
| Weekly ad spend by ad type | Sponsored Products (SP), Sponsored Brands (SB), Sponsored Display (SD) |
| ACoS vs TACoS | Efficiency of ads alone vs. their cost against all sales |
| Sales: ad vs organic | How much revenue comes from ads vs. organic search |
| By ad type | Spend, sales, CTR, CPC, CVR, ACoS, ROAS for SP / SB / SD |
| What this means | Rule-based flags, e.g. *"SB spend is up 62% and its ACoS rose, but account TACoS held steady"* and budget pacing (*"budget runs out on Dec 29"*) |

The synthetic data has a story built in: Sponsored Brands budget is scaled up in mid-November. SB's ACoS rises, organic sales grow and account TACoS stays flat. That's the "one campaign looks bad, the account looks fine" situation the dashboard is built to catch.

## Run it

```bash
pip install -r requirements.txt
python generate_data.py        # writes data/daily_ads.csv and data/daily_account.csv
streamlit run app.py           # interactive dashboard with date and ad-type filters
python render_dashboard.py     # optional: re-renders assets/dashboard.svg
```

| File | Purpose |
|---|---|
| `generate_data.py` | Builds 13 weeks of realistic fake data (seeded, reproducible) |
| `metrics.py` | Metric definitions, weekly rollups and the insight rules |
| `app.py` | Streamlit dashboard |
| `render_dashboard.py` | Static image for this README |

The fake data follows the same rules real Amazon data does, so the numbers hold together: sessions are far above orders, units are at least equal to orders, total sales = ad sales + organic sales, and TACoS is always lower than ACoS.

## Metrics used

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

## The research behind it

Before writing the build roadmap, I studied how PPC decisions are actually made, both from research and from working alongside our Senior PPC Manager.

**The funnel.** Awareness → clicks → consideration (add to cart) → purchase → repeat → loyalty. SB and SB Video work near the top, SP closer to the purchase, and SD brings back shoppers who already showed interest.

**Campaign architecture.**
- Hierarchy: portfolio → campaign → ad group → ads and targets
- Structure and naming conventions, so a campaign's job is clear from its name
- Campaign clashes: two of your own campaigns chasing the same search term

**Campaign and targeting types.**
- Ad types: Sponsored Products, Sponsored Brands (incl. video), Sponsored Display
- Auto targeting: close match, loose match, substitutes, complements
- Manual keyword targeting: broad, phrase, exact
- Product targeting: individual ASINs and categories
- Negatives: negative exact, negative phrase, negative products
- Campaigns by goal: research, performance, brand defense, competitor, launch

**Advanced analysis.**
1. Search term cannibalization: where your own campaigns split one search term
2. Keyword harvesting & migration: moving winners from auto/broad to exact, then negating them at the source
3. Placement-level bids: top of search vs. rest of search vs. product pages
4. Dayparting: which hours and days actually convert
5. N-gram analysis: splitting search terms into word patterns to spot waste at scale
6. ASIN targeting & product conquesting: showing up on competitor product pages
7. Match-type overlap: which match type really wins each search term
8. Organic rank & PPC correlation: how ad sales and organic rank move together
9. Budget pacing & allocation: so the best campaigns don't run dry early
10. Search term negation reasoning: when a term has had enough clicks to judge, or just needs more time

**Studying paid tools before building.** Before writing the spec for our in-house version, I studied public walkthroughs and documentation of established PPC software to understand why teams pay for it. The goal wasn't to copy every feature, just to find the core ones that protect margin, like bulk keyword extraction, n-gram analysis and clear action buckets (negate vs. pause), and build a lighter version for our own workflow.

## Related

- [amazon-ppc-ngram-triage](https://github.com/vishesh-techy/amazon-ppc-ngram-triage): n-gram analysis and negation reasoning (items 5 and 10 above), with a probability test to tell wasted spend from bad luck.

---

*All data in this repository is synthetic. It is a personal learning project based on public information and general Amazon PPC concepts, and contains no confidential information from any employer.*
