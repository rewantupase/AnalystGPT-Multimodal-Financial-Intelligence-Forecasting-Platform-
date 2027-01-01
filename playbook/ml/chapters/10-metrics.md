# Metrics and money
part: Getting it right
blurb: Thresholds, calibration and choosing what to measure. Play with real fraud data.

Your metric is your definition of good. Choose badly and the model works hard at the wrong thing.

## From four counts

| | Said fraud | Said fine |
|---|---|---|
| **Was fraud** | True positive | False negative, missed |
| **Was fine** | False positive, false alarm | True negative |

- **Precision** = TP / (TP + FP). Of my alarms, how many were real?
- **Recall** = TP / (TP + FN). Of real cases, how many did I catch?
- **F1** = their harmonic mean. Low if either is low. It assumes both errors matter equally, which is rarely true.
- **ROC AUC** = the chance that a random positive scores above a random negative. 0.5 is guessing.

## Set the threshold with money

The model gives a score. *You* decide the cut-off. 0.5 is a default and nothing more.

{{code:fraud.py#cost}}

Here a missed fraud costs $120 and a false alarm costs $3 (a text message). These two prices are my assumption; the 56,962 payments with 75 frauds are real.

{{fig:cost|A cut-off chosen on earlier data cost $1,983, against $2,538 for the default 0.5 and $9,000 for no model at all.}}

### Try it

{{widget:threshold}}

If the model is well calibrated there is a shortcut: act when **p > cost of alarm / (cost of alarm + cost of miss)**. Here 3 / 123 = 0.024.

## Calibration: does 70% mean 70%?

{{fig:calib|Census income. LightGBM's probabilities can be taken at face value. When naive Bayes says 65%, it happens about 20% of the time.}}

You need calibration whenever the *number* is used: expected loss, pricing, showing a percentage to a doctor. You do not need it only to rank.

Fixes, fitted on held-out data: **Platt scaling** (a small logistic regression, for little data), **isotonic regression** (any rising curve, for lots of data), and **temperature scaling** for neural networks. A well-known 2017 paper showed that modern neural networks tend to be poorly calibrated, and that this single number often fixes it.

**Brier score** is the mean squared error of probabilities: 0.088 for LightGBM here, 0.170 for naive Bayes.

## Regression

| Metric | Behaviour |
|---|---|
| MAE | Typical error, in real units. Predicts the median |
| RMSE | Punishes big misses. Predicts the mean |
| MAPE | Percentage. Breaks near zero and favours predicting too low |
| R² | Share of variation explained. Can be negative |
| Pinball loss | For "I want the 90th percentile", such as stock levels |

## Offline is not the goal

A better AUC does not always mean more money. Write down the chain: *model metric → product metric → business metric*. Then test the last link with an experiment.

> [!say] "Which metric would you use for churn?"
> It depends on the action. If we can call 1,000 customers a month, I want precision in the top 1,000, or better, the number saved. Overall AUC includes customers we'd never call. And the customers most likely to leave aren't always the ones a call can keep, so eventually I'd model *who changes their mind if contacted*, which needs an experiment.
