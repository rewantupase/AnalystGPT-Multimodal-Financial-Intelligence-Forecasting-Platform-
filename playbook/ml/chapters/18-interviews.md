# Interviews and projects
part: Get hired
blurb: Explaining ideas simply, projects that prove judgement, and the questions that catch people.

## Explain it at three levels

They will say "explain X to me", and then "now to a product manager". Prepare each major idea at three levels. For gradient boosting:

- **Child**: a team where each person fixes the mistakes of the one before.
- **Manager**: it combines many small rules, and is usually the most accurate for spreadsheet-like data. We can show which factors drove each decision.
- **Engineer**: additive trees fitted to the negative gradient, shrunk by a learning rate, with early stopping.

## Questions that catch people

> [!say] "Is more data always better?"
> Not if it's the same kind and the model is already too simple; the learning curve will be flat. Not if it's old or from a different population. And more mislabelled data can hurt. More data fixes variance, not bias.

> [!say] "You have 1,000 features and 200 rows."
> Any flexible model will memorise. I'd use strong regularisation such as ridge or elastic net, remove features only inside cross-validation, prefer expert-chosen features, and repeat the cross-validation because one split will be noisy.

> [!say] "Two models have the same AUC. Which one ships?"
> I'd look at the region we'll actually operate in, calibration, error by segment, speed, cost, and who maintains it. If those are level, the simpler one.

> [!say] "The model says deny the loan. The customer asks why."
> Give true, specific reasons they can act on, from a method that reflects the model. In many places that's a legal duty. I'd also check that the reasons aren't stand-ins for a protected characteristic.

## Three projects that show judgement

| Project | What makes it good |
|---|---|
| **Fraud or churn with costs** | Time split, threshold from money, calibration plot, and the sum it saves |
| **Forecast something local** | Electricity, air quality, mandi prices. Beat "same as last week", or show honestly that you cannot |
| **An experiment or causal study** | Most candidates have none. Even a simulation with a clear write-up stands out |

Avoid Titanic, Iris and house prices. Collect your own data if you can; the mess is the point.

**In the write-up**: the decision, the baseline, the split and why, one surprise, one thing that failed, what you would do with another month.

## A take-home that gets an offer

1. Read the question twice. Answer *that* question.
2. Baseline within the first hour.
3. Save time for error analysis and a one-page summary.
4. Put the answer first, and the method second.
5. List what you did not do, and why.

## The week before

- Take this volume's quiz, and repeat what you miss.
- Write logistic regression, k-means and AUC from memory.
- Do two design cases aloud, with a timer.
- Re-run your own project and re-read your notes.
