# Honest validation
part: Getting it right
blurb: Splits, cross-validation, tuning and the winner's curse.

A model's score is a claim about the future. Validation is how you test that claim without waiting.

```dia
a 0 0 Training|fit the model
b 1 0 Validation|choose between models
c 2 0 *Test|report once
a > b
b > c
```
caption: Every time you look at the test set and change something, it becomes a validation set.

## Split the way the model will be used

| Situation | Split |
|---|---|
| Rows are independent | Random, keeping class shares (stratified) |
| Same person or machine repeats | By group: nobody in both sides |
| Predicting the future | By time, train on the past |
| New shops or cities | Hold out entire shops or cities |

Ask: *in production, what will be new?* Then make that new in your test.

**k-fold cross-validation**: split into five parts, train on four, test on the fifth, rotate. You get a mean and a spread. Use it on small data. Folds share training rows, so the spread is only a rough guide.

## The winner's curse

Here are 100 "models" that are pure coin flips. I choose the best on validation and then test it.

{{code:bench.py#winner}}

The winner scored **58%** on validation and **48.5%** on test. There was nothing to find. The best of many always looks better than it is, and the more you try, the worse this gets. This is why Kaggle's public leaderboard misleads and why you hold back a test set.

**Nested cross-validation** solves it for small data: an inner loop tunes, an outer loop scores.

## Tuning without wasting a week

1. **Random search beats grid search** when only a few settings matter. A 5 × 5 grid tries just five values of the important one. 25 random points try 25.
2. Search rates and penalties on a **log scale**.
3. Bayesian tools such as Optuna learn from earlier trials; worth it when each run is slow.
4. Kill bad runs early (successive halving).

Tuning usually gives small gains. Better features and cleaner labels give large ones.

## Learning curves: more data or a better model?

Train on 10%, 30% and 100% of the data and plot both errors.

- Training and validation are close and both poor: **more data will not help**. Improve the model or the features.
- A large gap that is still shrinking: **get more data**.

## Error analysis beats tuning

Take 50 mistakes. Write a cause next to each. Count them. Typical finding: a third are *wrong labels*, a third share one missing feature, and the rest are truly hard. Now you know what to do on Monday.

> [!say] "Your validation score is great but production is poor."
> I'd check four things in order. Leakage: is a feature unavailable or different at prediction time? The split: was it random when it should be by time or by user? Skew: I'd log live features and compare them with training for the same entities. Then real change in the population. The quickest test is to score recent production rows, with labels, through the training code and see which part disagrees.
