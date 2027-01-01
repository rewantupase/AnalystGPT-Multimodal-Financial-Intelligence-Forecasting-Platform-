"""k-means from scratch, where it fails, and two maps of handwritten digits."""
import numpy as np
from sklearn.cluster import DBSCAN, KMeans
from sklearn.datasets import load_digits, make_blobs, make_moons
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.metrics import silhouette_score
from data import mnist
from plot import *
# region kmeans
def kmeans(X, k, steps=100, seed=0):
    rng = np.random.default_rng(seed)
    C = [X[rng.integers(len(X))]]                          # k-means++: spread the starts out
    for _ in range(k - 1):
        d = np.min([((X - c) ** 2).sum(1) for c in C], 0)
        C.append(X[rng.choice(len(X), p=d / d.sum())])
    C = np.array(C)
    for _ in range(steps):
        label = ((X[:, None] - C) ** 2).sum(2).argmin(1)   # 1. join the nearest centre
        new = np.array([X[label == j].mean(0) if (label == j).any() else C[j] for j in range(k)])
        if np.allclose(new, C): break
        C = new                                            # 2. move centres to the mean
    return label, C
# endregion
if __name__ == "__main__":
    X, _ = make_blobs(600, centers=4, cluster_std=1.0, random_state=3); inert = lambda l, C: ((X - C[l]) ** 2).sum(); a = min(inert(*kmeans(X, 4, seed=s)) for s in range(5)); b = KMeans(4, n_init=10, random_state=0).fit(X).inertia_; assert abs(a - b) / b < .01
    sil = {k: float(silhouette_score(X, KMeans(k, n_init=10, random_state=0).fit_predict(X))) for k in range(2, 9)}
    M, _ = make_moons(500, noise=.06, random_state=0); fig, ax = plt.subplots(1, 2, figsize=(7.4, 3.2))
    for q, l, t in ((ax[0], KMeans(2, n_init=10, random_state=0).fit_predict(M), "k-means cuts straight through"), (ax[1], DBSCAN(eps=.2).fit_predict(M), "DBSCAN follows the density")): q.scatter(*M[l == 0].T, s=8, color=B); q.scatter(*M[l == 1].T, s=8, color=O, marker="^"); q.set(xticks=[], yticks=[]); q.grid(False); q.set_title(t, fontsize=12)
    save(fig, "dbscan"); D = load_digits(); P = PCA().fit(D.data); ev = P.explained_variance_ratio_.cumsum(); Z = [P.transform(D.data)[:, :2], TSNE(random_state=0).fit_transform(D.data)]
    fig, ax = plt.subplots(1, 2, figsize=(8, 4)); keep = (0, 1, 4, 7); pal = [B, O, A, "#9a62d8"]
    for q, z, t in zip(ax, Z, ("PCA: a straight projection", "t-SNE: keeps neighbours together")):
        o = ~np.isin(D.target, keep); q.scatter(*z[o].T, s=2, color=MUTE, alpha=.35)
        for d, c in zip(keep, pal): m = D.target == d; q.scatter(*z[m].T, s=3, color=c); q.text(*np.median(z[m], 0), str(d), fontsize=17, fontweight="bold", ha="center", va="center")
        q.set(xticks=[], yticks=[]); q.grid(False); q.set_title(t, fontsize=12)
    save(fig, "digits2d"); x = mnist()[0][:20000].reshape(-1, 784) / 255.; pc = PCA(300, random_state=0).fit(x); im = x[[1, 2, 3, 4, 5]]; rows = [im]
    for n in (100, 30, 5): c = pc.transform(im).copy(); c[:, n:] = 0; rows.append(np.clip(pc.inverse_transform(c), 0, 1))
    import matplotlib.image as mi; g = np.vstack([np.hstack([np.pad(1 - i.reshape(28, 28), 2, constant_values=1) for i in r]) for r in rows]); mi.imsave(OUT / "pcadigits.jpg", np.repeat(np.repeat(g, 4, 0), 4, 1), cmap="gray", vmin=0, vmax=1, pil_kwargs={"quality": 82})
    record("cluster", silhouette=sil, pca={str(k): float(ev[k - 1]) for k in (2, 10, 20, 30)}, mnist={str(k): float(pc.explained_variance_ratio_[:k].sum()) for k in (5, 30, 100)})
