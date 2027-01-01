# The coding round
part: Get hired
blurb: Implement it in NumPy. Short answers, each checked against scikit-learn.

You may be asked to write an algorithm without libraries. They want clean, vectorised code and correct edge cases. You have met linear and logistic regression, trees, boosting, k-means, NDCG and matrix factorisation in earlier chapters. Here are the rest.

{{code:scratch.py#all}}

The lab compares every one with scikit-learn on the breast cancer data, and all agree.

## What they will ask next

| Code | Follow-up | Answer |
|---|---|---|
| kNN | Why expand the square? | It turns loops into one matrix multiply. Rounding can give tiny negatives; clip before a square root |
| kNN | Ten million rows? | Approximate index such as HNSW |
| AUC | Why ranks? | Counting all pairs is n². Sorting is n log n |
| AUC | What about ties? | Each counts as half, so average the ranks |
| PCA | Why SVD? | Squaring X squares its condition number and loses precision |
| Naive Bayes | Why add 1e-9? | A constant feature has zero variance, and you would divide by zero |
| k-means | An empty cluster? | Keep the old centre, or restart it at a far point |

## Complexity to know

n rows, d features, k clusters, T trees.

| Algorithm | Train | Predict one row |
|---|---|---|
| Linear, exact | n d² + d³ | d |
| Logistic, each step | n d | d |
| Tree | d n log n per level | depth |
| Random forest | T × tree | T × depth |
| kNN | none | n d |
| k-means, each step | n k d | k d |

## pandas and SQL tasks

Expect one. Practise: latest row per group, 7-day rolling average, month-on-month change, users active on three days in a row, and a join that accidentally duplicates rows. After every join, **check the row count**.

```python
# Average spend over each user's previous 7 days, without including today
df = df.sort_values("date")
df["avg7"] = (df.set_index("date").groupby("user")["spend"]
                .transform(lambda s: s.rolling("7D", closed="left").mean()).values)
```

`closed="left"` leaves out the current row. Without it, you leak today's answer. This pattern assumes one row per user per date.

## Thirty minutes, well used

1. Say the shapes: "X is n by d, labels are n."
2. Write the loop version aloud if you are stuck, then vectorise it.
3. Test on four rows you can check by hand.
4. Mention the edge case before they do.
5. State the cost.
