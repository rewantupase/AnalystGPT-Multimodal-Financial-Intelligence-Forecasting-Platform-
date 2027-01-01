# Preparing data
part: Foundations
blurb: Missing values, categories, scaling and features. Where models are really won.

## Look first

Before any model: how many rows, and what is **one row**? What is the target, and when was it known? What share is missing? Any duplicates? Plot every column. Then sort by the target and read 20 rows at each end.

## Missing values

Ask *why* it is missing. "No answer" may itself be the signal.

| Option | Use when |
|---|---|
| Leave it | Your model handles missing values, as LightGBM and XGBoost do |
| Median plus an "is missing" flag | Linear models; the flag keeps the signal |
| The word "missing" | Categories |
| Drop the row | Very few, and missing at random |

## Categories

- **One-hot**: a 0/1 column for each value. Fine up to perhaps 50 values.
- **Ordinal**: 1, 2, 3, only if the order is real (small, medium, large). Trees tolerate it otherwise.
- **Target encoding**: replace each value with its average outcome. Strong for thousands of values, and **dangerous**.

How dangerous? I made a random ID with no information about income, about four rows for each value.

{{code:prep.py#target}}

| Method | AUC on training data | Truth |
|---|---|---|
| Naive target encoding | **0.82** | 0.50 |
| Out-of-fold encoding | 0.50 | 0.50 |

With few rows per value, each row's feature contains its own answer. Out-of-fold encoding uses only *other* rows. CatBoost's paper names this problem a kind of target leakage and builds its method around avoiding it.

## Scaling: necessary, except when it is not

Models that measure distance or use penalties care about units. Trees only ask "above or below?", so they do not.

{{fig:scaling|8,000 training rows. Scaling rescued nearest neighbours on homes, did nothing for the tree or logistic model, and slightly hurt nearest neighbours on census data.}}

Look at the census bars. Everyone tells you to scale for kNN, and here it *lost* two points. One column, capital gain, has huge raw values and happens to be very informative. Scaling shrank it to the same weight as the weaker columns. **Scaling is a choice about which features matter.** Default to doing it, and check.

| Model | Scale? |
|---|---|
| kNN, k-means, SVM, PCA | Yes |
| Linear with L1 or L2 penalty | Yes, so the penalty is fair |
| Linear without a penalty | Accuracy unchanged; helps training speed |
| Neural networks | Yes |
| Trees, forests, boosting | No |

Use a **log** for long-tailed values such as income. It often helps linear models more than anything else you can do.

## Features that tend to work

- **Ratios**: debt over income, price per square metre.
- **Differences from normal**: this purchase against the customer's own average.
- **Time**: days since last visit, hour of day, holiday.
- **Counts over windows**: logins in the past 7 and 30 days.
- **Cyclic values**: encode hour as sine and cosine so that 23:00 sits next to 00:00.

A good feature usually comes from asking an expert, "what do you look at?"

## Put it in a pipeline

Everything that *learns* from data, including medians, scales and category lists, must be learned on training rows only. A pipeline makes this automatic, and the same object goes to production.

{{code:prep.py#pipe}}

This gives an AUC of 0.903 on census income with 78 columns. `handle_unknown="ignore"` is what saves you when a new country appears next month.

> [!trap] Cleaning that only you do
> If you fix data by hand in a notebook, production will not. Every cleaning step must be code that runs in both places.
