# Notes from my PPC research

Roughly what I worked through before writing the build roadmap for the in-house module. Part of it is from reading, part from working with our Senior PPC Manager.

[Back to the dashboard](../README.md)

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
