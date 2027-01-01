# ML in production
part: Production
blurb: Serving, skew, drift and retraining. What happens after the notebook.

The model is a small box in a large system. Most outages come from the boxes around it.

```dia
a 0 0 Raw data
b 1 0 *Feature code|one version
c 2 0 Train + test
d 3 0 Registry|model, data, code
e 1 1 Live request|same features
f 3 1 Serve
g 3 2 Log everything
a > b
b > c
c > d
b > e
e > f
d > f
f > g
```
caption: The same feature code feeds training and serving. That one decision prevents the most common bug.

## Batch or live?

| | Batch | Online |
|---|---|---|
| How | Score everyone each night, store it | Score on request |
| Good for | Churn lists, daily recommendations | Fraud, search, pricing |
| Hard part | Stale by evening | Speed, and live features |

Choose batch unless the answer depends on something that just happened. It is far simpler.

## Training-serving skew

Same model, different inputs. Causes: features written twice in two languages, different defaults for missing values, a timezone, or training on data that was corrected later. Detect it by logging live features, then recomputing them offline for the same requests and comparing.

**Point-in-time correct** means: for each training row, use the value *as it was known at that moment*. A feature store mainly exists to do this.

## Drift

{{code:bench.py#psi}}

| Shift in a normal feature | PSI | Usual reading |
|---|---|---|
| None | 0.003 | Stable |
| A quarter of a standard deviation | 0.06 | Small |
| 0.8 of a standard deviation | 0.60 | Large |

People often treat below 0.1 as fine and above 0.25 as serious. These are conventions. A large shift in a useless feature does not matter, so watch important ones, and always prefer real outcomes when you have them.

**When to retrain?** On a schedule (simple), when performance drops (needs labels), or when inputs shift. Start with a schedule. Always compare the new model with the current one on the *same recent* data before switching.

## Releasing

Shadow, then a small share, then everyone, with one-step rollback. Keep the old model warm. Have a fallback that needs no model: a rule, an average, or the last good answer.

## Record enough to rebuild

Code version, data snapshot, settings, environment, metrics. MLflow or Weights & Biases will do it. The test: could a colleague reproduce last March's model?

## Tests worth writing

- Input ranges, types and missing rates.
- **Directional**: raise income, and credit score should not fall.
- **Invariance**: change a name, and the result should not change.
- Minimum score on important groups, not only overall.
- One known row in, one known number out.

## Fairness

Check error rates by group. Dropping the sensitive column does not remove bias, since postcode may stand in for it. Different definitions of fairness usually **cannot all hold at once** when base rates differ, so someone has to choose, and it should not be you alone.

> [!say] "How do you know when a model needs attention?"
> I watch three layers. System: errors and latency. Data: missing rates, ranges and shifts in the top features. Outcome: the real metric, once labels arrive, by segment. Since labels are late, I use the prediction distribution and a business proxy as early signs. Each alert has an owner and a first step, otherwise people learn to ignore it.
