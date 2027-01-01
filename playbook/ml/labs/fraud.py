"""284,807 real card payments, 492 of them fraud. Imbalance, calibration and cost."""
import numpy as np, lightgbm as lgb
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score, precision_recall_curve
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from data import fraud
from plot import *
# region cost
def best_threshold(y, p, miss_cost, alarm_cost):
    """Sweep every threshold; return the one that loses least money."""
    order = np.argsort(-p); hit = np.cumsum(y[order]); flagged = np.arange(1, len(y) + 1)
    cost = (y.sum() - hit) * miss_cost + (flagged - hit) * alarm_cost
    i = cost.argmin()
    return p[order][i], cost[i], cost
# endregion
if __name__ == "__main__":
    X, y = fraud(); n = int(.6 * len(X)); v = int(.8 * len(X)); cols = [c for c in X if c != "Time"]; X = X[cols]; tr, va, te = slice(0, n), slice(n, v), slice(v, None); r, P = {}, {}
    mk = lambda **k: lgb.LGBMClassifier(n_estimators=300, learning_rate=.03, num_leaves=15, min_child_samples=40, subsample=.8, subsample_freq=1, colsample_bytree=.6, reg_lambda=5, verbose=-1, n_jobs=3, random_state=0, **k)
    for nme, m in {"Logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)), "Logistic, class weights": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, class_weight="balanced")), "LightGBM": mk(), "LightGBM, weight ×50": mk(scale_pos_weight=50)}.items():
        m.fit(X[tr], y[tr]); p = m.predict_proba(X[te])[:, 1]; P[nme] = (m.predict_proba(X[va])[:, 1], p); r[nme] = dict(roc=roc_auc_score(y[te], p), pr=average_precision_score(y[te], p), mean_pred=float(p.mean()), p50=float(y[te][p > .5].mean()), r50=float((p[y[te] == 1] > .5).mean()))
    iso = -IsolationForest(n_estimators=200, random_state=0, n_jobs=3).fit(X[tr]).score_samples(X[te]); r["Isolation forest (no labels)"] = dict(roc=roc_auc_score(y[te], iso), pr=average_precision_score(y[te], iso))
    best = max(P, key=lambda k: average_precision_score(y[va], P[k][0])); pv, pt = P[best]; t, _, _ = best_threshold(y[va], pv, 120, 3); c = lambda th: float(((pt < th) & (y[te] == 1)).sum() * 120 + ((pt >= th) & (y[te] == 0)).sum() * 3)
    fig, ax = plt.subplots(); ths = np.logspace(-4, 0, 120) * .999; ax.plot(ths, [c(q) for q in ths], color=B); ax.axvline(t, color=MUTE, lw=1.2, ls="--"); ax.annotate(f"chosen on validation: {t:.3f}", (t, c(t)), xytext=(-8, 76), textcoords="offset points", ha="right"); ax.plot(.5, c(.5), "o", color=O, ms=9); ax.annotate(f"default 0.5: ${c(.5):,.0f}", (.5, c(.5)), xytext=(0, 14), textcoords="offset points", ha="right"); ax.set(xscale="log", xlabel="Decision threshold (log scale)", ylabel="Cost on the test period ($)", ylim=(0, 6000)); save(fig, "cost")
    record("fraud", results=r, best=best, threshold=float(t), cost_t=c(t), cost_half=c(.5), cost_none=float((y[te] == 1).sum() * 120), test_fraud=int(y[te].sum()), test_n=len(pt), rate=float(y.mean()))
    lo, lt = y[te].tolist(), pt; k = np.r_[np.where(y[te] == 1)[0]]; json.dump(dict(f=[round(float(q), 4) for q in sorted(pt[k])], h=[int((pt[y[te] == 0] >= q).sum()) for q in np.round(np.logspace(-3, 0, 61) * .999, 5)], q=np.round(np.logspace(-3, 0, 61) * .999, 5).tolist(), n=int((y[te] == 0).sum())), open(OUT / "thresh.json", "w"))
