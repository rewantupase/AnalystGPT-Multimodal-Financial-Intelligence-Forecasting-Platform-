# Explaining and experimenting
part: Getting it right
blurb: Shapley values, misleading importance, and the gap between prediction and cause.

## Shapley values: sharing out the credit

A house is predicted at $360,000 when the average is $202,000. Which features are responsible for the extra $158,000?

Borrow from game theory. Let features "arrive" one at a time, in every possible order. A feature's credit is its average effect on arrival.

{{code:explain.py#shapley}}

{{fig:shapley|One California home, exact values. Longitude (being near the coast) adds most. Bars add up exactly to the gap between this prediction and the average.}}

That last property, adding up, is why people like it. Exact calculation needs 2ⁿ combinations; the SHAP library has a fast exact method for trees and approximations elsewhere.

## Two ways importance misleads

**Twins share credit.** I shuffled the income column and measured the damage, which is called permutation importance: **0.50**. Then I added a near-copy of income and retrained. Now income scored **0.17** and the copy 0.10. Did income become unimportant? No. The model simply had a spare. Check correlated groups together.

**It explains the model, not the world.** "Longitude adds $144,000" describes what this model does. Moving the house will not earn you that.

| Method | Good for | Watch out |
|---|---|---|
| Linear weights | Simple, global | Correlated features; units |
| Permutation importance | What the model relies on | Twins; use unseen data |
| SHAP | One prediction, and summaries | Not causal; background choice matters |
| Partial dependence | Shape of an effect | Averages over impossible combinations |
| Counterfactual | "What would change the decision?" | Must be something a person can change |

## Prediction is not cause

A drug truly adds 10 points to recovery. But doctors give it mostly to the sickest.

{{code:explain.py#confound}}

| Method | Estimated effect | Truth |
|---|---|---|
| Compare the groups | **−3.3**: looks harmful | +10 |
| Reweight by chance of treatment | **+9.7** | +10 |

```dia
a 0 0 *How sick
b 1 0 Gets the drug
c 2 0 Recovery
a > b
b > c : +10
a >> c : also lowers it
```
caption: Sickness affects both. It is a confounder, and ignoring it flips the answer.

The repair worked only because we *measured* sickness. Hidden confounders cannot be fixed by any model. That is why experiments are worth their cost.

## A/B tests, properly

1. Write the hypothesis, one main metric, and a few **guardrails** (speed, complaints).
2. Compute the sample size first (see Statistics).
3. Randomise by **user**, not by page view.
4. Check the split: if you wanted 50/50 and got 52/48 with many users, something is broken. Stop.
5. Run whole weeks. Look once, or use sequential methods.
6. Report the effect with an interval.

**When you cannot randomise**: compare changes before and after against a similar group (difference-in-differences), use a cut-off rule (regression discontinuity), or match similar people. Each needs an assumption. Say it aloud.

**CUPED** uses each user's past behaviour to remove noise, which often shrinks the sample you need considerably.

> [!say] "Users who use feature X stay longer. Should we push X?"
> Not on that evidence. Keen users may both try X and stay. I'd randomise a nudge towards X and compare everyone who was offered it with everyone who wasn't, whether or not they used it. If we can't experiment, I'd compare users with similar past activity, and be clear it's weaker.
