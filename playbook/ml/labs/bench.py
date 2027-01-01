"""One table, many models: what wins on three real tabular problems, and how fast?"""
import time, numpy as np, pandas as pd, lightgbm as lgb, warnings
from sklearn.compose import make_column_transformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split, KFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler, QuantileTransformer
from sklearn.calibration import calibration_curve
from sklearn.naive_bayes import GaussianNB
from sklearn.datasets import load_breast_cancer
from data import adult, housing
from plot import *
warnings.filterwarnings("ignore")
if __name__ == "__main__":
    X, y = adult(); X = pd.get_dummies(X.drop(columns="education"), dtype=float); H, h = housing(); bc = load_breast_cancer(return_X_y=True); sets = {"Census income": (X.values, y.values), "Expensive homes": (H, (h > np.median(h)).astype(int)), "Breast cancer": bc}; R, T = {}, {}
    ms = lambda: {"Logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)), "kNN": make_pipeline(StandardScaler(), KNeighborsClassifier(25, n_jobs=3)), "Random forest": RandomForestClassifier(300, min_samples_leaf=2, n_jobs=3, random_state=0), "LightGBM": lgb.LGBMClassifier(n_estimators=300, learning_rate=.05, verbose=-1, n_jobs=3), "Neural net": make_pipeline(QuantileTransformer(output_distribution="normal", n_quantiles=200), MLPClassifier((128, 64), early_stopping=len(X) > 1000, random_state=0, max_iter=60))}
    for d, (A_, b) in sets.items():
        sc = {k: [] for k in ms()}; tm = dict.fromkeys(sc, 0)
        for tr, te in KFold(3, shuffle=True, random_state=0).split(A_):
            for n, m in ms().items(): t = time.time(); m.fit(A_[tr], b[tr]); tm[n] += time.time() - t; sc[n].append(roc_auc_score(b[te], m.predict_proba(A_[te])[:, 1]))
        R[d] = {k: float(np.mean(v)) for k, v in sc.items()}; T[d] = {k: round(v / 3, 2) for k, v in tm.items()}
    # calibration
    a, c, ya, yc = train_test_split(X.values, y.values, random_state=0, test_size=.3); fig, ax = plt.subplots(figsize=(5.2, 4.4)); ax.plot([0, 1], [0, 1], color=MUTE, ls="--", lw=1.2); cal = {}
    for n, m, col in (("LightGBM", lgb.LGBMClassifier(n_estimators=200, learning_rate=.05, verbose=-1), B), ("Naive Bayes", GaussianNB(), O)):
        p = m.fit(a, ya).predict_proba(c)[:, 1]; f, q = calibration_curve(yc, p, n_bins=10); ax.plot(q, f, color=col, marker="o"); ax.annotate(n, (q[6], f[6]), xytext=(8, -16), textcoords="offset points"); cal[n] = float(np.mean((p - yc) ** 2))
    ax.text(.3, .36, "perfect", rotation=40, ha="right", fontsize=10); ax.set(xlabel="Model said", ylabel="Really happened", xlim=(0, 1), ylim=(0, 1)); save(fig, "calib")
    # region winner
    # 100 "models" that are all coin flips. Pick the best on validation, then test it.
    rng = np.random.default_rng(0)
    valid, test = rng.integers(0, 2, 200), rng.integers(0, 2, 200)
    guesses_v, guesses_t = rng.integers(0, 2, (100, 200)), rng.integers(0, 2, (100, 200))
    score = (guesses_v == valid).mean(1)
    winner = score.argmax()
    on_validation, on_test = score[winner], (guesses_t[winner] == test).mean()
    # endregion
    # region psi
    def psi(expected, actual, bins=10):
        """Population stability index: how far has a feature moved since training?"""
        edges = np.quantile(expected, np.linspace(0, 1, bins + 1)[1:-1])
        share = lambda x: np.bincount(np.searchsorted(edges, x), minlength=bins) / len(x) + 1e-6
        e, a = share(expected), share(actual)
        return ((a - e) * np.log(a / e)).sum()
    # endregion
    z = rng.normal(size=20000); record("bench", auc=R, seconds=T, brier=cal, winner=[float(on_validation), float(on_test)], psi=dict(same=float(psi(z, rng.normal(size=5000))), small=float(psi(z, rng.normal(.25, 1, 5000))), big=float(psi(z, rng.normal(.8, 1, 5000)))))
