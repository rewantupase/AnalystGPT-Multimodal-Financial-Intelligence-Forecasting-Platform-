# Rare events
part: Getting it right
blurb: Fraud at 0.17%. What class weights really do, measured on 284,807 payments.

Fraud, disease, machine failure, churn. The thing you care about is usually the rare one.

In this dataset 492 of 284,807 payments are fraud: **0.17%**. A model that says "fine" every time is 99.83% accurate. I trained on the first 60% by time, chose settings on the next 20%, and tested on the last 20%.

| Model | ROC AUC | PR AUC | Precision at 0.5 | Recall at 0.5 |
|---|---|---|---|---|
| Logistic | 0.973 | 0.70 | 74% | 52% |
| Logistic, class weights | 0.982 | 0.74 | **4%** | **89%** |
| LightGBM | **0.984** | **0.80** | 90% | 72% |
| LightGBM, weight × 50 | 0.973 | 0.78 | 68% | 79% |

Two lessons.

**1. Class weights mostly move the threshold.** With weights, logistic regression went from catching half the fraud to nearly all, and precision fell from 74% to 4%. The ability to *rank* barely changed. You could have got much the same by lowering the cut-off on the first model.

**2. Weights break the probabilities.** The true rate is 0.13% in the test period. The weighted logistic model's average prediction was **7.2%**, over fifty times too high. If anyone uses those numbers as probabilities, they are wrong.

## What to do, in order

1. Use **PR AUC**, or precision at the number of cases you can review.
2. Train normally on the real distribution.
3. **Move the threshold** using costs.
4. If training is slow, drop some negatives, then correct the probabilities.
5. Try weights. Keep them only if PR AUC improves.
6. Get more positives. Ten more real frauds beat ten thousand invented ones.

**Undersampling correction.** If you kept a fraction β of the negatives and the model says p′, the real probability is p = βp′ / (βp′ − p′ + 1).

**SMOTE** makes new positives by blending neighbours. It is popular in courses, often no better than moving the threshold with strong models, and leaks badly if you do it *before* splitting. Know it for interviews and test it before you trust it.

> [!trap] Resampling the test set
> Balance only the training folds. A balanced test set gives a precision that you will never see in real life.

## When labels are late or missing

- **Delayed**: fraud is reported weeks later. Do not treat recent payments as "fine" yet; wait, or you teach the model that new fraud is safe.
- **Selective**: you only learn the truth about payments you *allowed*. Let a tiny random share through, if you can afford it, to see what you are blocking.
- **Noisy**: two people label the same 200 cases. If they agree 85% of the time, a model at 95% is suspicious.

> [!say] "How do you handle imbalanced data?"
> I don't start with resampling. I choose a metric that suits rare events, train on the real distribution, and set the threshold from the cost of each error. Weights and resampling mostly shift the threshold and they distort probabilities, so I use them only if PR AUC really improves, and only inside training folds.
