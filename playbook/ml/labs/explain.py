"""Exact Shapley values, permutation importance, and a confounded treatment."""
import itertools, math, numpy as np, lightgbm as lgb
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from data import housing
from plot import *
# region shapley
def shapley(predict, x, background):
    """Average each feature's effect over every possible order of arrival. Exact, so slow."""
    n = len(x); idx = range(n); cache = {}
    def value(S):                                   # known features fixed, others averaged
        if S not in cache:
            Z = background.copy(); Z[:, list(S)] = x[list(S)]; cache[S] = predict(Z).mean()
        return cache[S]
    phi = np.zeros(n)
    for j in idx:
        rest = [i for i in idx if i != j]
        for size in range(n):
            w = math.factorial(size) * math.factorial(n - size - 1) / math.factorial(n)
            for S in itertools.combinations(rest, size):
                phi[j] += w * (value(tuple(sorted(S + (j,)))) - value(S))
    return phi, value(())
# endregion
if __name__ == "__main__":
    names = ["longitude", "latitude", "home age", "rooms", "bedrooms", "population", "households", "income"]; X, y = housing(); Xa, Xb, ya, yb = train_test_split(X, y, random_state=0, test_size=.25); m = lgb.LGBMRegressor(n_estimators=300, verbose=-1, n_jobs=3).fit(Xa, ya); rng = np.random.default_rng(0)
    i = int(np.argmin(np.abs(m.predict(Xb) - 3.6))); phi, base = shapley(m.predict, Xb[i], Xa[rng.choice(len(Xa), 150, False)]); pr = float(m.predict(Xb[i:i+1])[0]); assert abs(base + phi.sum() - pr) < 1e-6
    o = np.argsort(np.abs(phi)); fig, ax = plt.subplots(); ax.barh([names[k] for k in o], phi[o] * 100, color=[B if v > 0 else O for v in phi[o]], height=.66); ax.axvline(0, color=MUTE, lw=1); ax.grid(axis="y", visible=False); mx = np.abs(phi).max() * 100
    for a, k in enumerate(o): ax.text(phi[k] * 100 + (1.5 if phi[k] > 0 else -1.5), a, f"{phi[k]*100:+.0f}", va="center", ha="left" if phi[k] > 0 else "right")
    ax.set(xlabel="Effect on predicted price ($1,000s)", xlim=(min(phi) * 100 - 22, mx + 22)); save(fig, "shapley")
    pi = permutation_importance(m, Xb, yb, n_repeats=5, random_state=0).importances_mean; Xt = np.c_[Xa, Xa[:, 7] + rng.normal(0, .05, len(Xa))]; Xu = np.c_[Xb, Xb[:, 7] + rng.normal(0, .05, len(Xb))]; m2 = lgb.LGBMRegressor(n_estimators=300, verbose=-1, n_jobs=3).fit(Xt, ya); p2 = permutation_importance(m2, Xu, yb, n_repeats=5, random_state=0).importances_mean
    # region confound
    # Sicker patients are more likely to be given the drug. The drug truly adds +10 points.
    n = 50_000
    sick = rng.random(n)
    drug = rng.random(n) < 0.1 + 0.8 * sick
    recovery = 80 - 50 * sick + 10 * drug + rng.normal(0, 5, n)

    naive = recovery[drug].mean() - recovery[~drug].mean()          # looks harmful

    p = LogisticRegression().fit(sick[:, None], drug).predict_proba(sick[:, None])[:, 1]
    weighted = (np.average(recovery[drug], weights=1 / p[drug])     # undo who got picked
                - np.average(recovery[~drug], weights=1 / (1 - p[~drug])))
    # endregion
    record("explain", base=float(base), pred=pr, phi=dict(zip(names, phi.round(3).tolist())), perm=dict(zip(names, pi.round(3).tolist())), income_alone=float(pi[7]), income_twin=[float(p2[7]), float(p2[8])], naive=float(naive), weighted=float(weighted), ate_r2=m.score(Xb, yb))
