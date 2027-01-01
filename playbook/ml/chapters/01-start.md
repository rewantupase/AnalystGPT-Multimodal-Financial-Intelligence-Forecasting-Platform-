# Start here
part: The plan
blurb: What machine learning is, which problems it fits, and an eight-week route.

Ordinary software: you write the rules, the computer gives answers. Machine learning: you give examples with answers, the computer finds the rules. That swap is useful only when the rules are too messy to write, the examples exist, and being right *most* of the time is good enough.

```dia
a 0 0 Problem|what decision changes?
b 1 0 Data|what was known then?
c 2 0 Baseline|the dumb answer
d 3 0 *Model
e 3 1 Evaluate|honestly
f 2 1 Ship
g 1 1 Monitor
a > b
b > c
c > d
d > e
e > f
f > g
g >> b : the world changes
```
caption: Most beginners live in the yellow box. Most of the value, and most of the failures, are in the others.

## Three kinds of learning

| Kind | You have | Example |
|---|---|---|
| Supervised | Inputs with answers | Will this customer leave? What will this house sell for? |
| Unsupervised | Inputs only | What groups of customers exist? Which payment looks odd? |
| Reinforcement | Actions with rewards | Which offer to show next? |

Supervised splits in two: **classification** predicts a category, **regression** predicts a number. Nearly all paid ML work is supervised, on tables.

## Should this be ML at all?

Say no when a simple rule gets 95% of the value, when you cannot get labels, when a mistake cannot be tolerated or checked, or when nobody will act on the prediction. Saying this in an interview scores highly, because it is what seniors do.

## Which model first?

```dia
a 1 0 What is the input?
b 0 1 A table
c 1 1 Images, text,|sound
d 2 1 No labels
e 0 2 *Linear model, then|boosted trees
f 1 2 Pretrained|neural network
g 2 2 Cluster, or|anomaly score
a > b
a > c
a > d
b > e
c > f
d > g
```
caption: A default, not a law. The middle path is Volume 3, Deep learning.

I tested that left-hand path on three real datasets with near-default settings:

| ROC AUC | Census income | Expensive homes | Breast cancer |
|---|---|---|---|
| Logistic regression | 0.906 | 0.917 | **0.993** |
| k nearest neighbours | 0.879 | 0.924 | 0.990 |
| Random forest | 0.919 | 0.955 | 0.991 |
| LightGBM | **0.928** | **0.966** | 0.991 |
| Small neural net | 0.901 | 0.944 | 0.978 |

Boosted trees won both large tables. On 569 rows of breast cancer data, the simplest model won. A tuned neural net could do better than mine, but a 2022 study across 45 datasets reached the same conclusion: tree models were still the best on medium-sized tables.

## The eight-week plan

| Week | Read | Do | Done when |
|---|---|---|---|
| 1 | Statistics, Data preparation | Explore one real dataset and write ten findings | You can explain a confidence interval to a friend |
| 2 | Linear models | Code both regressions in NumPy | You can derive the gradient on paper |
| 3 | Trees, Boosting | Code a tree, then beat it with LightGBM | You can explain boosting in a minute |
| 4 | Neighbours and margins, Clustering | Run every model on one dataset | You can say when each one fails |
| 5 | Validation, Metrics | Find a leak in an old project of yours | You choose metrics by cost |
| 6 | Imbalance, Time series, Recommenders | Pick the one nearest your target job | You have beaten a naive baseline honestly |
| 7 | Explaining, Experiments, Production | Put one model behind an API | It logs inputs and predictions |
| 8 | Design cases, Coding round, Interviews | Mock interviews | You finish a design in 40 minutes |

Guides to 2026 ML engineer interviews describe four main rounds: ML concepts, coding, ML system design and behavioural. Some now add LLM questions, which Volume 1 covers.
