# AI design cases
part: Software
blurb: Five AI systems designed end to end, including an honest look at AnalystGPT.

AI design adds questions that ordinary design does not have. Ask these first:

1. **What does a wrong answer cost?** This decides how much checking you need.
2. **How will we know it works?** Name the eval before the architecture.
3. **What happens when the model is unsure?** Hand off, ask, or refuse.
4. **Is there a simpler way?** Rules or a small classifier may do.
5. **How fresh, how private, how fast, how cheap?**

## Case 1: customer support assistant

**Ask**: 50,000 chats a day, 20,000 help articles, can issue refunds.

```dia
a 0 0 Message
b 1 0 Classify|intent, risk
c 2 0 *Answer from|help articles
d 3 0 Check|supported?
e 2 1 Tools|order, refund
f 3 1 Human agent
a > b
b > c : question
b > e : action
c > d
d > f : no
e > f : over limit
```
caption: Easy things are automated, risky things go to people.

- **Numbers**: 50,000 chats × 4 turns is 200,000 calls a day, about 2.3 a second on average and maybe 12 at peak. Small. Use a hosted API; no GPUs needed.
- **Retrieval**: hybrid with reranking, filtered by product and country.
- **Refunds**: the model may *request* one. Ordinary code checks the order, the policy and the amount. Under a limit it is automatic; above it, a person approves.
- **Eval**: 300 past chats with good answers. Track resolution *without a repeat contact in 7 days*. Simple "deflection" rewards annoying people until they leave.
- **Failure**: provider down means search results and a queue for a person.

## Case 2: code assistant

**Ask**: answer questions about, and change, a large private codebase.

- **Finding code**: text search and symbol lookup are very strong here because names are exact. Add embeddings for "where do we handle X?".
- **Loop**: search, read, edit, run tests, read errors, repeat.
- **Safety**: isolated sandbox, no production secrets, no open network, output is a pull request for a human.
- **Eval**: real past issues, scored by hidden tests, run several times each. Also track how many changes are merged and later reverted.
- **Autocomplete is a different product**: it needs a small model, a budget of a few hundred milliseconds, and cancelling when the user keeps typing.

## Case 3: recommendations

**Ask**: 20 million users, 5 million items, answer in 200 ms.

```dia
a 0 0 5M items
b 1 0 Candidates|two-tower + ANN|500 left
c 2 0 *Ranking|heavier model|50 left
d 3 0 Rules|variety, stock|20 shown
a > b
b > c
c > d
d >> a : clicks train the next model
```
caption: A funnel. Cheap and wide first, expensive and narrow last.

- **Two-tower model**: one network for users, one for items; the dot product is the match. Item vectors are computed ahead of time.
- **Cold start**: use content features for new items, popularity by region for new users, and keep a little exploration.
- **Bias**: people click what is at the top. Record position and correct for it.
- **Metrics**: NDCG offline, retention online. Optimising clicks alone gives you clickbait.

## Case 4: a gateway for all LLM traffic

**Ask**: 40 teams share several model providers.

- One API in front of all providers. Holds the keys, budgets per team, and logs.
- **Limits on tokens**, not only requests. Reserve an estimate, then correct it when the answer finishes.
- **Fallback** on 429, 5xx or timeout. The backup model must pass the same evals, since a prompt tuned for one model may do badly on another.
- **Careful**: once tokens have streamed to the user you cannot silently switch models. Only fail over before the first token.
- **Circuit breaker**: after repeated failures, stop trying that provider for a while.

## Case 5: AnalystGPT, your own project

Your README describes a platform that forecasts revenue, EPS, surprises and risk from filings, calls, news and prices. It is an ambitious design, and a good interviewer will go straight for these points. Have the answers ready.

**1. There is very little data.** The README names five companies. Five companies × 4 quarters × 15 years is **300 rows**. An LSTM, PatchTST, a TFT and a cross-attention fusion model will all memorise 300 rows. Use several hundred companies, and expect a linear model or LightGBM to win. Saying so yourself is a strong signal.

**2. Time leakage is everywhere.**

```dia
a 0 0 Quarter ends|31 March
b 1 0 Results call|24 April
c 2 0 *10-Q accepted|2 May
d 3 0 Restated|next year
a > b
b > c
c > d
```
caption: Example dates. A feature may use a number only from the moment it became public, never from the date it describes.

- Store `period_end` **and** `accepted_at`. Join only on `accepted_at`.
- Keep the first reported value, not the later correction.
- Include companies that failed or were delisted, or you have survivorship bias.
- Walk-forward validation only. Remember the random walk: R² of 0.997 shuffled, −3.6 honest.

**3. The LLM has already read the future.** A model trained in 2025 knows what happened in 2023. Asking it to "predict" 2023 earnings tests its memory. Evaluate only on dates after the training cut-off of every model in the pipeline, including the embedding model.

**4. The baseline is the analysts.** Beating "same as last quarter" is easy. Compare with "same quarter last year" and, if you can get it, analyst consensus. For *surprise*, consensus is the definition, so you need that data.

**5. Attention maps are not explanations.** They show where the model looked, not why it decided. Offer SHAP on the tabular model with that caveat, and cited passages for text.

**What to build first:**

| Stage | Deliver | Proof |
|---|---|---|
| 1 | Filing Q&A over 10-K and 10-Q, with citations | Recall@5 and correctness on 100 questions; try the open 150-question FinanceBench sample |
| 2 | Point-in-time feature table for 300+ companies | A test that fails if any feature is newer than the forecast date |
| 3 | LightGBM versus naive baselines, walk-forward | Error by year, with intervals |
| 4 | Add text features | Does error really fall? Publish the answer even if it is no |
| 5 | API, small dashboard, traces | A public link |

> [!real] The honest version is the impressive one
> "I added sentiment from earnings calls and it did *not* beat last year's figure once I fixed the leakage. Here is how I found out." That sentence will get you further than a claimed 95% accuracy, which any finance interviewer will take apart.
