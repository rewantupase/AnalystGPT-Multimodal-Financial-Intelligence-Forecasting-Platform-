# Linear models
part: Supervised models
blurb: Linear and logistic regression, ridge and lasso. The baseline you must be able to derive.

A linear model multiplies each feature by a weight and adds them up. It is quick, steady, explainable, and hard to beat with little data.

## Linear regression

$$ŷ = w<sub>1</sub>x<sub>1</sub> + w<sub>2</sub>x<sub>2</sub> + … + b$$

Choose weights to minimise the average squared error. This problem has an exact answer:

{{code:linear.py#normal}}

**Exact or gradient descent?** Exact costs about n·d² + d³, which is fine for hundreds of features. With a million features or streaming data, use gradient descent. The surface is a bowl (**convex**), so both reach the same lowest point.

On California homes, guessing the average gives an error of $115,000. Linear regression brings it to **$70,000**, with R² of 0.63. Boosted trees will reach $45,000. That gap is how much non-linearity the straight line missed.

**What it assumes**: a linear relationship, independent errors, constant spread of errors, and features that are not copies of each other. For good *predictions* you mostly need the first. For trusting the *weights and p-values* you need all of them. Plot errors against predictions; any visible shape means something was missed.

## When features are twins

I made two nearly identical features, where the real effect is 1.0 in total, and fitted on two halves of the data:

| | First half | Second half |
|---|---|---|
| Ordinary | −0.37 and **1.38** | −1.51 and **2.55** |
| Ridge | 0.50 and 0.51 | 0.50 and 0.52 |

The ordinary weights swing wildly, though their sum stays near 1 and predictions stay fine. This is **multicollinearity**. Never explain a single weight without checking for it. Ridge shares the credit and becomes stable.

## Ridge and lasso

Add a penalty for large weights:

- **Ridge (L2)**: adds λ Σw². Shrinks everything, removes nothing.
- **Lasso (L1)**: adds λ Σ|w|. Drives some weights to exactly zero.
- **Elastic net**: both. Useful with groups of related features.

{{fig:lasso|Lasso on California homes. As the penalty rises, weights drop to zero one after another. Income survives longest.}}

**Why does L1 reach zero and L2 does not?** L2's pull is proportional to the weight, so it fades as the weight gets small. L1 pulls with constant force, right down to zero.

## Logistic regression

For yes/no questions, pass the same sum through a sigmoid so that it becomes a probability.

$$p = 1 / (1 + e<sup>−(w·x + b)</sup>)$$

{{code:linear.py#logit}}

This reaches 98.8% on the breast cancer data it was trained on.

The gradient is `prediction − truth` times the input, the *same form* as linear regression. That is no accident: both come from maximum likelihood.

**Reading a weight**: one more unit of x multiplies the *odds* by e<sup>w</sup>. A weight of 0.7 doubles the odds. It does not double the probability.

**Why not use squared error here?** With a sigmoid it is no longer convex, and when the model is confidently wrong its gradient almost vanishes, exactly when you need it most.

**More than two classes**: use softmax.

> [!say] "Derive the gradient for logistic regression."
> Loss is −[y log p + (1−y) log(1−p)]. Its derivative with respect to p is (p − y) / (p(1−p)). The sigmoid's derivative with respect to z is p(1−p). Multiply and the awkward term cancels, leaving p − y. Then z = w·x + b, so the gradient for w is (p − y)x and for b is p − y.

## When linear wins

Few rows, many features, strict rules about explanation (credit decisions), very fast predictions, or sparse text counts. Also when the relationship simply is close to linear, as with breast cancer in the first chapter.
