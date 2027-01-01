# Sources
part: Get hired
blurb: Data, papers and books behind this volume, and its limits.

## Free books worth your time

- **An Introduction to Statistical Learning** (statlearning.com): the best first book, with Python labs
- **The Elements of Statistical Learning**: the deeper version
- **Mathematics for Machine Learning** ([mml-book.github.io](https://mml-book.github.io/))
- **Interpretable Machine Learning**, Christoph Molnar
- **Forecasting: Principles and Practice**, Hyndman and Athanasopoulos
- Google's **Rules of Machine Learning**: short, practical

I recommend these from general knowledge. Only the papers below were downloaded and checked.

## Papers checked

| Paper | Used for |
|---|---|
| [XGBoost](https://arxiv.org/abs/1603.02754) | Method; 17 of 29 winning solutions |
| [CatBoost](https://arxiv.org/abs/1706.09516) | Target leakage in encoding |
| [Why do tree-based models still outperform deep learning on tabular data?](https://arxiv.org/abs/2207.08815) | 45 datasets |
| [SHAP](https://arxiv.org/abs/1705.07874) | Additive explanations |
| [On Calibration of Modern Neural Networks](https://arxiv.org/abs/1706.04599) | Temperature scaling |
| [UMAP](https://arxiv.org/abs/1802.03426), [LIME](https://arxiv.org/abs/1602.04938) | Background |

## Data

| Dataset | Rows | Used for |
|---|---|---|
| Card fraud (ULB, TensorFlow copy) | 284,807 | Rare events, costs |
| Census income (UCI Adult) | 32,561 | Preparation, calibration |
| California housing, 1990 census | 20,640 | Linear models, trees, explanations |
| Jena climate | 70,129 hourly | Forecasting |
| MNIST, digits, breast cancer | various | Clustering, coding |

Old census data reflects its time, including its biases. It is here to teach methods and not to make decisions about people.

Interview format: [Exponent](https://www.tryexponent.com/blog/top-machine-learning-interview-questions), [ML engineer loop in 2026](https://www.f1jobs.io/resources/blog/ml-engineer-interview-loop-2026). I read search summaries of these, not the full pages.

## Limits

- Models used near-default settings. Rankings could change with tuning.
- The dollar costs in the fraud example are assumptions.
- Recommender, A/B, clustering and drug examples use simulated data, where the truth is known.
- Rules of thumb such as PSI cut-offs are conventions, not laws.
