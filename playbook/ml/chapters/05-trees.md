# Trees and forests
part: Supervised models
blurb: Twenty questions, asked greedily. Then three hundred trees voting.

A decision tree asks yes/no questions, one after another, until it reaches an answer. "Income above 50,000? Near the coast? Then $420,000."

## How a tree grows

At each step, try **every feature and every cut**, and keep whichever makes the two groups purest. Then repeat inside each group.

{{code:trees.py#tree}}

This lands within a hair of scikit-learn's tree on California homes ($75,000 error at depth 5). The trick is the running sum: after one sort, every cut is scored in a single pass, so a feature costs n log n and not n².

**What "pure" means:**

| Measure | Formula | Used for |
|---|---|---|
| Gini | 1 − Σp² | Classification |
| Entropy | −Σ p log p | Classification, nearly identical results |
| Variance | Average squared distance from the mean | Regression |

Work one by hand. A node has 6 yes and 4 no: Gini = 1 − 0.36 − 0.16 = 0.48. Split into (5 yes, 1 no) and (1 yes, 3 no): Ginis 0.278 and 0.375. Weighted: 0.6 × 0.278 + 0.4 × 0.375 = 0.317. Gain: 0.163.

## Why one tree is not enough

{{fig:depth|A single tree on California homes. Deep trees nearly memorise the training homes (error $7,000) while unseen homes get worse.}}

Trees also change completely when the data changes slightly. They have **low bias and high variance**. And they cannot extrapolate: a prediction is always an average of training values, so a tree never predicts a price higher than it has seen. Remember that for anything that trends upwards.

## Random forest: average many different trees

If you average independent mistakes, they cancel. But trees grown on the same data make the *same* mistakes, so a forest forces them to differ:

1. Each tree sees a **bootstrap sample** (rows drawn with replacement).
2. Each split may use only a **random subset of features**.

{{fig:forest|More trees never overfit in the usual sense. They settle. Most of the gain comes in the first 30.}}

If each tree has variance σ² and trees are correlated by ρ, the average has variance ρσ² + (1 − ρ)σ²/T. More trees T kills the second term only. That is *why* random features matter: they lower ρ.

**Free validation.** Each tree misses about 37% of rows (the limit of (1 − 1/n)ⁿ is 1/e). Score each row using only the trees that did not see it: the **out-of-bag** error.

| Setting | Effect |
|---|---|
| Number of trees | 300 or so; more is only slower |
| Features per split | Fewer makes trees more different. Try √d or d/3 |
| Minimum rows per leaf | Raise it if data is noisy |

> [!say] "Random forest or gradient boosting?"
> Forests are forgiving: few settings, hard to overfit, train in parallel. Boosting usually scores higher on tables but needs early stopping and some tuning. I use a forest as a quick strong baseline and boosting when the last few points matter.
