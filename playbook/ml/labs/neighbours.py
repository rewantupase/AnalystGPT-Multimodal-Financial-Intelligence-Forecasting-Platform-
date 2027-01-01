"""Decision boundaries of six classifiers, and the curse of dimensionality."""
import numpy as np
from sklearn.datasets import make_moons
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from plot import *
if __name__ == "__main__":
    X, y = make_moons(260, noise=.27, random_state=1); T, t = make_moons(5000, noise=.27, random_state=2); xx, yy = np.meshgrid(np.linspace(-1.8, 2.8, 110), np.linspace(-1.4, 1.9, 80)); G = np.c_[xx.ravel(), yy.ravel()]
    cm = matplotlib.colors.LinearSegmentedColormap.from_list("d", [B, "#c8c8c8", O]); fig, ax = plt.subplots(2, 3, figsize=(8, 5)); r = {}
    for a, (n, m) in zip(ax.ravel(), {"Logistic regression": LogisticRegression(), "Naive Bayes": GaussianNB(), "Decision tree": DecisionTreeClassifier(random_state=0), "Random forest": RandomForestClassifier(300, min_samples_leaf=3, random_state=0), "kNN, k = 15": KNeighborsClassifier(15), "SVM, RBF kernel": SVC(probability=True, C=1, random_state=0)}.items()):
        m.fit(X, y); r[n] = float(m.score(T, t)); a.imshow(m.predict_proba(G)[:, 1].reshape(xx.shape), origin="lower", extent=(-1.8, 2.8, -1.4, 1.9), cmap=cm, alpha=.5, vmin=0, vmax=1, aspect="auto"); a.scatter(*X[y == 0].T, s=5, color=B); a.scatter(*X[y == 1].T, s=5, color=O, marker="^"); a.set(xticks=[], yticks=[]); a.grid(False); a.set_title(f"{n}: {100*r[n]:.0f}%", fontsize=12)
    save(fig, "boundaries"); rng = np.random.default_rng(0); ds = [1, 2, 5, 10, 20, 50, 100, 500]; q = []
    for d in ds: P = rng.random((1000, d)); D = np.linalg.norm(P - rng.random(d), axis=1); q.append(float(D.min() / D.mean()))
    fig, ax = plt.subplots(); ax.plot(ds, q, color=B, marker="o"); ax.set(xscale="log", xlabel="Number of features", ylabel="Nearest ÷ average distance", ylim=(0, 1)); ax.set_xticks(ds, ds); ax.minorticks_off(); save(fig, "curse"); record("neighbours", acc=r, ratio=dict(zip(map(str, ds), q)))
