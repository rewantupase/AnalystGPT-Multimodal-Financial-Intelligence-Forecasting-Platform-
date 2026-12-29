"""Classical ML: overfitting, thresholds and the leakage trap, each measured."""
import numpy as np
from sklearn.datasets import make_classification
from sklearn.ensemble import GradientBoostingClassifier, RandomForestRegressor
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_curve, roc_auc_score, average_precision_score
from sklearn.model_selection import KFold, TimeSeriesSplit, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from plot import *
def main():
    rng = np.random.default_rng(1)
    f = lambda x: np.sin(2.2 * x)
    xt = np.linspace(-1.5, 1.5, 200); degs = range(1, 14); tr, te = [], []
    for d in degs:
        a, b = [], []
        for _ in range(200):
            x = rng.uniform(-1.5, 1.5, 22); y = f(x) + rng.normal(0, .3, 22)
            P = np.polynomial.Polynomial.fit(x, y, d)
            a.append(np.mean((P(x) - y) ** 2)); b.append(np.mean((P(xt) - f(xt)) ** 2) + .09)
        tr.append(np.median(a)); te.append(np.median(b))
    fig, ax = plt.subplots(); ax.plot(degs, tr, color=B); ax.plot(degs, te, color=O)
    ax.set(yscale="log", xlabel="Model complexity (polynomial degree)", ylabel="Mean squared error (log)")
    best = int(np.argmin(te)); ax.plot(degs[best], te[best], "o", ms=9, color=O)
    ax.annotate(f"sweet spot: degree {degs[best]}", (degs[best], te[best]), xytext=(0, 42), textcoords="offset points", ha="center", arrowprops=dict(arrowstyle="-", color=MUTE))
    ax.text(11, te[-3] * 1.6, "unseen data", ha="right"); ax.text(11, tr[-3] * .62, "training data", ha="right"); save(fig, "overfit")
    # imbalanced classification
    X, y = make_classification(20000, 20, n_informative=6, weights=[.98], class_sep=1.0, flip_y=.004, random_state=3)
    Xa, Xb, ya, yb = train_test_split(X, y, stratify=y, random_state=0)
    s = GradientBoostingClassifier(random_state=0).fit(Xa, ya).predict_proba(Xb)[:, 1]
    p, r, t = precision_recall_curve(yb, s)
    fig, ax = plt.subplots(); ax.plot(t, p[:-1], color=B); ax.plot(t, r[:-1], color=O)
    ax.set(xlabel="Decision threshold", ylabel="Score", xlim=(0, 1), ylim=(0, 1.04))
    i = np.searchsorted(t, .8); ax.text(.8, p[i] - .1, "precision", ha="center"); ax.text(.8, r[i] + .08, "recall", ha="center"); save(fig, "threshold")
    # region leak
    # Pure noise: 100 rows, 5,000 random features, random labels. True skill is 50%.
    Xn, yn = rng.normal(size=(100, 5000)), rng.integers(0, 2, 100)
    cv = KFold(5, shuffle=True, random_state=0)

    # WRONG: choose the "best" features using every label, then cross-validate.
    picked = SelectKBest(f_classif, k=20).fit_transform(Xn, yn)
    leaky = cross_val_score(LogisticRegression(), picked, yn, cv=cv).mean()

    # RIGHT: the selection step lives inside the pipeline, so each fold re-learns it.
    honest = cross_val_score(make_pipeline(SelectKBest(f_classif, k=20),
                                           LogisticRegression()), Xn, yn, cv=cv).mean()
    # endregion
    # random split vs. time split on a random walk
    w = np.cumsum(rng.normal(size=1500)); T = np.arange(1500)[:, None]
    m = lambda: RandomForestRegressor(60, random_state=0, n_jobs=2)
    shuf = cross_val_score(m(), T, w, cv=KFold(5, shuffle=True, random_state=0), scoring="r2").mean()
    walk = cross_val_score(m(), T, w, cv=TimeSeriesSplit(5), scoring="r2").mean()
    record("classic", best_degree=degs[best], base_rate=float(yb.mean()), all_negative_accuracy=float(1 - yb.mean()), roc_auc=roc_auc_score(yb, s), pr_auc=average_precision_score(yb, s),
           p50=float(((s > .5) & (yb == 1)).sum() / (s > .5).sum()), r50=float(((s > .5) & (yb == 1)).sum() / yb.sum()), leaky=leaky, honest=honest, shuffled_r2=shuf, walk_forward_r2=walk)
if __name__ == "__main__": main()
