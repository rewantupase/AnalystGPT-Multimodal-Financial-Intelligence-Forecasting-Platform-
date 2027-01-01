# Classical machine learning
part: Foundations
blurb: Overfitting, leakage, metrics and boosted trees. Still half of what production ML is.

If your data is a table, start here and not with a neural network. Boosted trees remain a very hard baseline to beat on tabular data, they train in seconds, and interviewers use this material to check whether your foundations are real.

## Learning versus memorising

A model that is too simple misses the pattern (**high bias**). One that is too flexible learns the noise as if it were pattern (**high variance**).

{{fig:overfit|Polynomials fitted to 22 noisy points, median of 200 repeats. Training error only ever falls. Error on unseen data falls, then explodes.}}

| You see | Diagnosis | Try |
|---|---|---|
| Bad on training, bad on validation | Underfitting | Bigger model, better features, train longer |
| Good on training, bad on validation | Overfitting | More data, regularisation, simpler model, early stopping |
| Good on both, bad in production | Leakage or shift | Audit features and dates; compare live inputs to training |

**L2 regularisation** shrinks all weights smoothly. **L1** pushes some to exactly zero, so it also selects features.

## Leakage: the bug that looks like success

Leakage means information that would not exist at prediction time sneaks into training. Here is an experiment with *pure random noise*, where nobody can truly do better than 50%:

{{code:classic.py#leak}}

| Method | Reported accuracy | Truth |
|---|---|---|
| Select features first, then cross-validate | **88%** | 50% |
| Selection inside each fold | **43%** | 50% |

An 88% score from noise. The first version peeked at the test labels while choosing features. The second lands near 50% as it should (100 rows make it wobble).

Time does the same thing. I fitted a random forest to a random walk, which cannot be forecast from the date:

| Split | R² score |
|---|---|
| Shuffled | **0.997** |
| Walk-forward (train on past, test on future) | **−3.6** |

With shuffling, the model just interpolates between yesterday and tomorrow. If a finance project reports a brilliant score with a random split, this is the first thing to check.

> [!real] The five leaks you will actually meet
> 1. Scaling or imputing with statistics from the full dataset.
> 2. The same user, patient or company in both train and test.
> 3. A feature filled in *after* the outcome, such as "account closed date" in churn.
> 4. Random splits on time-ordered data.
> 5. Near-duplicate documents across an LLM fine-tuning set and its eval.

## Metrics: pick by the cost of being wrong

**Precision**: of what I flagged, how much was right? **Recall**: of what was there, how much did I catch? You trade one for the other by moving the threshold.

{{fig:threshold|A fraud-style dataset with 2.2% positives. Raising the threshold buys precision and pays in recall.}}

This model has a ROC AUC of 0.93, which sounds superb. Its precision-recall AUC is 0.74. Both are correct. With rare positives, ROC flatters you, because the huge pile of easy negatives keeps the false positive *rate* tiny. Use PR curves for rare events. And note that never predicting fraud would score 97.8% accuracy here.

| Situation | Use |
|---|---|
| Missing one is terrible (cancer screening) | Recall, at a fixed minimum precision |
| False alarms are costly (blocking payments) | Precision, at a fixed minimum recall |
| Ranking (search, recommendations) | NDCG, MRR, recall@k |
| Probabilities drive decisions | Calibration, log loss, Brier score |
| Regression with outliers | MAE; use RMSE if large misses hurt more |

## The models worth knowing

**Linear and logistic regression.** Fast, explainable, and the baseline you must always report.

**Random forest.** Many deep trees on random subsets, averaged. Averaging cuts variance.

**Gradient boosting** (XGBoost, LightGBM, CatBoost). Small trees added one at a time, each fixing what the previous ones got wrong. This cuts bias. It needs a tuned learning rate and early stopping.

**k-means.** Assign to nearest centre, move centre to the mean, repeat. It is also how one kind of vector index works, as you will see in the RAG chapter.

**PCA.** Finds the directions of greatest variation and keeps the top few.

> [!say] "Bagging versus boosting?"
> Bagging trains strong models independently and averages them, which reduces variance. Boosting trains weak models in sequence, each on the errors of the last, which reduces bias but can overfit if you run it too long. Random forest is the first, XGBoost the second.

## A sane workflow

1. Write down the decision the model will change and what each error costs.
2. Split the data *before* exploring it. By time if time matters, by entity if entities repeat.
3. Build the dumbest baseline: majority class, last value, or a rule.
4. Fit logistic regression, then boosted trees.
5. Read 50 errors by hand. This beats another week of tuning.
6. Only then consider something larger.
