"""Short answers to the classic "implement it in NumPy" questions, checked against scikit-learn."""
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.metrics import roc_auc_score, confusion_matrix
from sklearn.neighbors import KNeighborsClassifier
from sklearn.decomposition import PCA
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import average_precision_score
from plot import record
# region all
def knn_predict(X, y, Q, k=5):
    d = (Q**2).sum(1)[:, None] + (X**2).sum(1) - 2 * Q @ X.T       # no loops: expand (a-b)²
    near = np.argpartition(d, k, axis=1)[:, :k]                    # O(n), not a full sort
    return (y[near].mean(1) > 0.5).astype(int)

def auc(y, s):
    """Chance that a random positive outranks a random negative."""
    _, inv, count = np.unique(s, return_inverse=True, return_counts=True)
    rank = (np.cumsum(count) - (count - 1) / 2)[inv]               # ties share a rank
    pos = y == 1; n1, n0 = pos.sum(), (~pos).sum()
    return (rank[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)

def pca(X, k):
    X = X - X.mean(0)
    U, S, Vt = np.linalg.svd(X, full_matrices=False)               # steadier than eig(XᵀX)
    return X @ Vt[:k].T, S[:k]**2 / (S**2).sum()

def gaussian_nb(X, y, Q):
    score = []
    for c in (0, 1):
        A = X[y == c]; mu, var = A.mean(0), A.var(0) + 1e-9 * X.var(0).max()
        score.append(np.log(len(A) / len(X)) - .5 * (np.log(2*np.pi*var) + (Q - mu)**2 / var).sum(1))
    return np.argmax(score, 0)                                     # add logs, never multiply

def k_folds(n, k, seed=0):
    parts = np.array_split(np.random.default_rng(seed).permutation(n), k)
    for i in range(k): yield np.concatenate(parts[:i] + parts[i+1:]), parts[i]
# endregion
if __name__ == "__main__":
    X, y = load_breast_cancer(return_X_y=True); X = (X - X.mean(0)) / X.std(0); tr, te = next(k_folds(len(X), 5)); assert not set(tr) & set(te) and len(tr) + len(te) == len(X)
    a = (knn_predict(X[tr], y[tr], X[te]) == KNeighborsClassifier(5).fit(X[tr], y[tr]).predict(X[te])).all(); s = np.round(X[:, 0], 1); b = abs(auc(y, s) - roc_auc_score(y, s)) < 1e-12; Z, r = pca(X, 3); c = np.allclose(r, PCA(3).fit(X).explained_variance_ratio_); d = (gaussian_nb(X[tr], y[tr], X[te]) == GaussianNB().fit(X[tr], y[tr]).predict(X[te])).all()
    assert a and b and c and d; record("scratch", ok=True)
