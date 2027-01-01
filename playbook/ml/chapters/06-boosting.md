# Gradient boosting
part: Supervised models
blurb: The method that wins on tables, built in ten lines and then tuned properly.

Think of a golfer. The first shot gets near the hole. The next shot aims at the distance *remaining*. So does the next. Boosting adds small trees, each fitted to what the previous ones still get wrong.

```dia
a 0 0 Start with|the average
b 1 0 Find the errors
c 2 0 *Fit a small tree|to the errors
d 3 0 Add a fraction|of it
a > b
b > c
c > d
d >> b : repeat
```
caption: Each round corrects the sum of all earlier rounds.

{{code:trees.py#boost}}

That is the entire algorithm. With 100 rounds on just 6,000 homes, it reaches $52,000 of error, against $63,000 for the best single tree trained on 15,000.

## Why "gradient"?

For squared error, "actual minus predicted" is exactly the negative gradient of the loss. Replace it with the gradient of *any* loss and the same loop handles classification, ranking or quantiles. It is gradient descent, where each step is a tree and not a change in weights.

## The setting that matters most

{{fig:boostlr|LightGBM on California homes. Big steps are fast but stop at a worse place and then overfit. Small steps need more rounds.}}

| Learning rate | Best error | At round |
|---|---|---|
| 0.5 | 0.493 | 43 |
| 0.1 | 0.452 | 351 |
| 0.02 | **0.447** | 1,500, still improving |

**Recipe**: fix the learning rate at 0.05, set a very large number of rounds, and use **early stopping** on validation data. Then tune the shape of the trees. Lower the learning rate at the very end.

One warning: I picked these "best rounds" on the same data I report, which flatters them a little. Use a separate validation set to stop and a test set to report.

| Setting | Start | If overfitting |
|---|---|---|
| num_leaves | 31 to 63 | Lower |
| min_child_samples | 20 | Raise |
| subsample, colsample | 0.8 | Lower |
| reg_lambda | 1 | Raise |

## XGBoost, LightGBM, CatBoost

| | Known for |
|---|---|
| **XGBoost** | Second-order gradients and a penalty inside the split score. Its paper notes 17 of 29 winning Kaggle solutions in 2015 used it |
| **LightGBM** | Bins values into histograms and grows the best leaf first. Usually the fastest |
| **CatBoost** | Ordered target encoding, so many-valued categories work without leaking |

On most problems the three are close. Choose by speed and category handling, then spend your time on features.

**Second-order** means using the slope and the curvature. For a leaf with gradient sum G and curvature sum H, the best value is −G / (H + λ). That λ is why a leaf with few rows is pulled towards zero.

> [!say] "Explain XGBoost to me."
> It builds trees one after another, each one fitted to the gradient of the loss, so it targets current mistakes. Each tree is shrunk by a learning rate. What it adds over basic boosting is curvature information for better leaf values, a penalty on leaf count and size inside the split score, row and column sampling, and engineering for missing values and speed.

## When not to use it

- Images, sound and raw text: use neural networks.
- Values beyond the training range: trees cannot extrapolate. Predict the *change*, or use a linear model for the trend.
- A few hundred rows: a regularised linear model may be steadier.
