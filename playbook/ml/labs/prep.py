"""Data preparation choices, measured on census income."""
import numpy as np, pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler, TargetEncoder
from sklearn.tree import DecisionTreeClassifier
from data import adult, housing
from plot import *
if __name__ == "__main__":
    X, y = adult(); Xa, Xb, ya, yb = train_test_split(X, y, stratify=y, random_state=0, test_size=.25)
    # region pipe
    numbers = ["age", "education_num", "gain", "loss", "hours"]
    words = ["workclass", "marital", "occupation", "relationship", "race", "sex", "country"]

    prepare = make_column_transformer(
        (make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler()), numbers),
        (make_pipeline(SimpleImputer(strategy="constant", fill_value="missing"),
                       OneHotEncoder(handle_unknown="ignore", min_frequency=20)), words))

    model = make_pipeline(prepare, LogisticRegression(max_iter=2000)).fit(Xa, ya)
    auc = roc_auc_score(yb, model.predict_proba(Xb)[:, 1])
    # endregion
    N, M = Xa[numbers], Xb[numbers]; i = np.random.default_rng(0).choice(len(N), 8000, False); r = {}
    for n, m in (("kNN", KNeighborsClassifier(25)), ("Logistic", LogisticRegression(max_iter=5000)), ("Tree", DecisionTreeClassifier(max_depth=7, random_state=0))):
        r[n] = [roc_auc_score(yb, make_pipeline(*st, m).fit(N.iloc[i], ya.iloc[i]).predict_proba(M)[:, 1]) for st in ([], [StandardScaler()])]
    H, h = housing(); h = h > np.median(h); q = np.random.default_rng(1).permutation(len(H)); u, w = q[:8000], q[8000:]
    r = {"kNN, census": r["kNN"], "kNN, homes": [roc_auc_score(h[w], make_pipeline(*st, KNeighborsClassifier(25)).fit(H[u], h[u]).predict_proba(H[w])[:, 1]) for st in ([], [StandardScaler()])], "Logistic": r["Logistic"], "Tree": r["Tree"]}
    fig, ax = plt.subplots()
    for k, (c, l) in enumerate(((O, "raw"), (B, "scaled"))):
        v = [100 * a[k] for a in r.values()]; ax.bar(np.arange(4) + (k - .5) * .36, v, .33, color=c, label=l)
        for x, q in enumerate(v): ax.text(x + (k - .5) * .36, q + .6, f"{q:.1f}", ha="center", fontsize=10)
    ax.set_xticks(range(4), r); ax.set(ylabel="ROC AUC (× 100)", ylim=(50, 104)); ax.grid(axis="x", visible=False); ax.legend(frameon=False, ncol=2, loc="upper right"); save(fig, "scaling")
    # region target
    # A random ID with ~4 rows per value. It carries NO information about income.
    rng = np.random.default_rng(0)
    junk = pd.Series(rng.integers(0, len(Xa) // 4, len(Xa)), index=Xa.index)
    naive = ya.groupby(junk).transform("mean")                       # each row sees its own label
    naive_auc = roc_auc_score(ya, naive)
    safe = TargetEncoder(cv=5).fit_transform(junk.to_frame(), ya)[:, 0]   # out-of-fold
    safe_auc = roc_auc_score(ya, safe)
    # endregion
    record("prep", auc=auc, scaling=r, naive=naive_auc, safe=safe_auc, missing=X.isna().mean().round(4)[lambda s: s > 0].to_dict(), cols=int(model[0].transform(Xb[:1]).shape[1]), rate=float(y.mean()))
