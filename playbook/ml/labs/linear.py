"""Linear and logistic regression from scratch; ridge and lasso paths on California housing."""
import numpy as np
from sklearn.linear_model import Ridge, Lasso, LinearRegression, LogisticRegression
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from data import housing
from plot import *
# region normal
def fit_exact(X, y, l2=0.0):
    """Solve (XᵀX + λI) w = Xᵀy. Use solve, never an explicit inverse."""
    X = np.c_[np.ones(len(X)), X]
    penalty = l2 * np.eye(X.shape[1]); penalty[0, 0] = 0       # do not shrink the intercept
    return np.linalg.solve(X.T @ X + penalty, X.T @ y)
# endregion
# region logit
def fit_logistic(X, y, lr=0.5, steps=2000, l2=1e-3):
    w, b = np.zeros(X.shape[1]), 0.0
    for _ in range(steps):
        p = 1 / (1 + np.exp(-(X @ w + b)))
        err = p - y                                            # prediction minus truth, again
        w -= lr * (X.T @ err / len(y) + l2 * w)
        b -= lr * err.mean()
    return w, b
# endregion
if __name__ == "__main__":
    X, y = housing(); names = ["longitude", "latitude", "age", "rooms", "bedrooms", "population", "households", "income"]
    Xa, Xb, ya, yb = train_test_split(X, y, random_state=0, test_size=.25); s = StandardScaler().fit(Xa); Xa, Xb = s.transform(Xa), s.transform(Xb)
    w = fit_exact(Xa, ya); m = LinearRegression().fit(Xa, ya); assert np.allclose(w[1:], m.coef_)
    rm = lambda p: float(np.sqrt(np.mean((p - yb) ** 2)))
    al = np.logspace(-4, 0, 40); C = np.array([Lasso(a, max_iter=20000).fit(Xa, ya).coef_ for a in al])
    fig, ax = plt.subplots(); ends = []
    for j, nme in enumerate(names):
        hot = nme in ("income", "latitude", "longitude"); ax.plot(al, C[:, j], color={"income": B, "latitude": O, "longitude": A}.get(nme, MUTE), lw=2.2 if hot else 1.2, alpha=1 if hot else .7)
        if hot: ax.annotate(nme, (al[3], C[3, j]), xytext=(0, -15 if nme == "latitude" else 7), textcoords="offset points")
    ax.set(xscale="log", xlabel="Lasso penalty (stronger to the right)", ylabel="Weight (standardised)"); ax.text(al[14], -.28, "other five features", fontsize=10); save(fig, "lasso")
    D = load_breast_cancer(); Xc = StandardScaler().fit_transform(D.data); w2, b2 = fit_logistic(Xc, D.target); acc = float((((Xc @ w2 + b2) > 0) == D.target).mean())
    rng = np.random.default_rng(0); z = rng.normal(size=200); tw = np.c_[z, z + rng.normal(0, .01, 200)]; t = z + rng.normal(0, .3, 200)
    col = [[float(v) for v in LinearRegression().fit(tw[i], t[i]).coef_] for i in (slice(0, 100), slice(100, 200))]; rc = [[float(v) for v in Ridge(1.).fit(tw[i], t[i]).coef_] for i in (slice(0, 100), slice(100, 200))]
    record("linear", rmse_mean=rm(ya.mean()), rmse=rm(m.predict(Xb)), r2=m.score(Xb, yb), coef=dict(zip(names, m.coef_.round(3).tolist())), nonzero={f"{a:.4f}": int((c != 0).sum()) for a, c in list(zip(al, C))[::10]}, logistic_acc=acc, twins_ols=col, twins_ridge=rc)
