# Running it in production
part: AI engineering
blurb: Tracing, cost, drift, safe releases, and what to do when it breaks at 2am.

## The shape of a production AI service

```dia
a 0 1 App
b 1 1 API|auth, limits
c 2 1 *Orchestrator|prompt, retrieve,|tools
d 3 1 Model gateway|route, retry, cache
e 2 0 Search + database
f 3 0 Model A
g 3 2 Model B|fallback
h 1 2 Traces + evals
a > b
b > c
c > e
c > d
d > f
d > g
c > h : every step
```
caption: One gateway for all model calls gives you a single place for keys, budgets, fallbacks and logs.

## Trace every step

Classic logs say "200 OK" while the answer is nonsense. For each request record: prompt version, model version, retrieved chunk IDs, each tool call, tokens in and out, time to first token, total time, cost, and user feedback. Redact personal data. If you cannot replay a bad answer, you cannot fix it.

| Watch | Alert on |
|---|---|
| Speed | p95 time to first token, p95 total |
| Reliability | Errors, timeouts, rate limits, fallbacks used |
| Quality | Judge score on a daily sample, "not found" rate, retries |
| Money | Cost per *successful* task, spend by customer |
| Safety | Blocked outputs, attempts at forbidden tools |

## Cost: do the sum before they ask

$$monthly cost = requests × (input tokens × input price + output tokens × output price)$$

Example with **invented round prices** of $1 per million input tokens and $5 per million output. 1 million requests a month, 3,000 tokens in, 400 out:

- Input: 3 billion × $1/M = $3,000
- Output: 400 million × $5/M = $2,000
- Total: **$5,000 a month**, half a cent per request

Now it is clear where to push: trim retrieved text (8 chunks down to 4), cache the shared prefix, shorten answers, send easy questions to a cheaper model. Always look up today's real prices.

**Semantic caching** (reuse an answer to a similar question) is tempting and risky. "Revenue in 2024" and "revenue in 2025" are very similar vectors. Exact-match caching is safe; use semantic caching only for narrow FAQs.

## Drift

- **Data drift**: inputs change. New products, new slang.
- **Concept drift**: the *right answer* changes. Fraudsters adapt.
- **Model drift**: a provider updates the model under you. Pin exact versions and re-run evals before moving.

Labels often come late, so watch inputs and prediction distributions as early warnings.

## Releasing safely

1. **Offline evals** pass in CI.
2. **Shadow**: the new version sees real traffic, but users do not see its output.
3. **Canary**: 1 to 5% of users, with automatic rollback.
4. **A/B test** for the business result.
5. **Roll out**, keeping the old version one switch away.

Prompt, model, index and code all need versions. A new embedding model means re-embedding *everything*, since vectors from two models cannot be compared. Build the new index beside the old one, then switch.

**Feature stores** exist to stop **training-serving skew**, where a feature is computed one way in training and another in production. If you have no store, share the same function in both places.

## The 2am table

| Alarm | First look | Quick relief |
|---|---|---|
| Quality fell suddenly | What changed? Prompt, model, index, upstream data | Roll back the last change |
| Quality fell slowly | Drift, stale index | Refresh index, sample new failures |
| Slow | Which span? Provider, search or longer outputs | Fallback model, cap output |
| Costs tripled | One customer? A looping agent? Cache broken? | Per-user cap, stop the loop |
| Provider is down | Status page, error type | Fail over; show a clear message |
| Empty answers | Refusals, safety filter, hit output limit | Check the stop reason |
| Data leak | Stop the feature first | Turn off, keep logs, call security |

> [!say] "Quality dropped 10% overnight and nobody deployed."
> First I'd confirm it's real: is the judge or the traffic mix different? Then what changed without a deploy: a provider model update, a failed index refresh, an upstream format change, one large new customer. I'd slice by customer, language and question type, compare traces from before and after, and replay yesterday's requests today. Meanwhile I'd fall back to a pinned model or older index if users are being hurt.
