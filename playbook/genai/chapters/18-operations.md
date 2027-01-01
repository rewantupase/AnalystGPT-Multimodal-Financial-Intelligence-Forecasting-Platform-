# Running it
part: Ship it
blurb: Routing, caching, fallbacks, traces and the real cost of a finished task.

## One front door

Put a **gateway** between your products and the models. One place for keys, limits, budgets, logs, retries and switching provider.

```dia
a 0 0 Your apps
b 1 0 *Gateway|limits, logs, cache
c 2 0 Small model
d 2 1 Large model
e 1 1 Traces|and evals
f 3 0 Other provider
a > b
b > c
b > d
b > e
c > f : if down
```
caption: Without it, every team reinvents retries, and nobody knows the bill.

## Cheap first, then strong

{{code:cascade.py#cascade}}

{{fig:cascade|Simulated. Both small models are equally good. One knows when it is unsure.}}

Alone, the small model is right 73% of the time and the large one 90%. Sending the 30% least certain questions upwards gives **82%** for about a third of the cost, *if the small model knows when it is unsure*. With poor self-knowledge you get only 78%.

So test that first: when it says it is confident, is it right? Better signals than asking it: does the output pass validation, do two samples agree, is this a type of question you know to be hard.

FrugalGPT reported matching the best single model with up to 98% lower cost on its datasets. Expect less, and measure on yours.

## Caches

| Cache | Reuses | Danger |
|---|---|---|
| **Prefix** (by the provider) | The start of the prompt | None for quality. Use it always |
| **Exact** | The same full request | Stale answers, other users' data |
| **Semantic** | A *similar* question | **Wrong answers.** "Flights to Delhi" and "from Delhi" look alike |

## When things break

- Retry with growing, random waits, only for errors that can pass.
- Set a timeout for the *first token* and another for the total.
- Have a second model, and **run your evals on it beforehand**. An untested fallback is a second outage.
- Have a last resort that needs no model.
- Shed low-priority work first when limits are near.

## The number that matters

Not the price per token. **Cost per successful task**:

$$cost per success = (model + tools + human time) / tasks done correctly$$

| | Cheap | Strong |
|---|---|---|
| Model cost per try | $0.02 | $0.10 |
| Success | 60% | 90% |
| Cost of a failure, in staff time | $2.00 | $2.00 |
| Cost per task | **$0.82** | **$0.30** |

(Invented prices.) The "expensive" model is far cheaper. Failures are what you pay for.

## Releasing

Treat model, prompt, tools and index as **one version**. Pin the exact model name, since an alias can change beneath you. Run evals, then shadow, then 5%, then everyone. Keep rollback to one click.

Watch: success rate, cost per task, time to first token, steps per task, tool errors, refusals, thumbs down, and how often people take over. Look at the slowest 1% and the dearest 1%, as they usually share a cause.

> [!say] "Cut our model bill by half."
> First I'd see which features and which steps cost most, since it's usually two or three. Then, in order: prefix caching with a stable start, clearing old tool output, shorter outputs, batch pricing for anything not urgent, and a smaller model for the easy share, backed by evals. I'd watch cost per *successful* task, because savings that raise failures aren't savings.
