# Recommenders and ranking
part: Beyond labels
blurb: Taste as geometry, ranking metrics, and the loops that quietly ruin recommendations.

## The idea: taste is a direction

Give each person and each item a short list of numbers. If they line up, recommend it. No one names the numbers. They turn out to mean things such as "serious versus funny".

{{code:recsys.py#mf}}

On simulated ratings with hidden tastes (400 people, 250 items, 20% of ratings visible):

| | Rating error | NDCG@10 |
|---|---|---|
| Random order | | 0.39 |
| Most liked overall | 0.97 | 0.63 |
| Matrix factorisation | **0.40** | **0.93** |

These are made-up tastes that fit the method perfectly, so the gap is flattering. In real systems "most popular" is a surprisingly strong baseline and you should always report it.

## Three sources of signal

| Approach | Uses | Weak at |
|---|---|---|
| Collaborative | What similar people did | New people, new items |
| Content-based | What the item is | Surprise; gives more of the same |
| Hybrid | Both, as features | More to build |

**Explicit** ratings are rare. **Implicit** signals (clicks, watch time) are plentiful but one-sided: not clicking may mean "did not see it". So you must choose negatives, often by sampling, and treat them as weak evidence.

## Measuring order

{{code:recsys.py#ndcg}}

| Metric | Question |
|---|---|
| Precision@k | How many of the k shown were good? |
| Recall@k | How much of the good stuff did we show? |
| MRR | How far down was the first good one? |
| NDCG | Were the best ones near the top? |

Worked: with true values 3, 2, 1, 0, the order [3, 2, 0, 1] scores 0.99. The order [0, 1, 2, 3] scores 0.55. The top matters most.

**Learning to rank**: *pointwise* predicts each score, *pairwise* learns which of two is better, *listwise* optimises the order directly. LambdaMART, boosted trees with a ranking loss, is still a very strong choice for search.

## Retrieve, then rank

You cannot score five million items in 100 ms. Get a few hundred quickly, then rank them carefully. Volume 1's "AI design cases" has the full diagram.

## Problems you only meet in production

- **Feedback loop.** You train on clicks on what you chose to show. Popular gets more popular. Keep a little random exploration.
- **Position bias.** First place gets clicks for being first. Record position, train with it, and set it to a constant when predicting.
- **Cold start.** Use content features, ask two or three questions, show popular items by region.
- **Clickbait.** Optimise watch time or return visits and not only clicks.
- **Sameness.** Ten near-identical items score well one by one and make a dull page. Re-rank for variety.

**Bandits** balance trying and using. *Epsilon-greedy* explores at random. *UCB* tries what it is unsure about. *Thompson sampling* draws from its beliefs and acts on the draw; it is simple and works well.

> [!say] "Offline NDCG went up, but the A/B test was flat."
> Offline data only contains reactions to what the old system showed, so a new item it would have loved counts as wrong, and agreement with the old ranker is rewarded. I'd check whether the gain came from places users actually see, whether latency got worse, and whether the metric matches the business goal. Then I'd look at reweighting by how likely each item was to be shown.
