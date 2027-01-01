"""Matrix factorisation and ranking metrics on simulated tastes."""
import numpy as np
from plot import *
rng = np.random.default_rng(0)
# region mf
def factorise(u, i, r, n_users, n_items, k=8, lr=0.02, reg=0.05, epochs=30):
    """rating ≈ average + user bias + item bias + taste · flavour"""
    P, Q = rng.normal(0, .1, (n_users, k)), rng.normal(0, .1, (n_items, k))
    bu, bi, mu = np.zeros(n_users), np.zeros(n_items), r.mean()
    for _ in range(epochs):
        for t in rng.permutation(len(r)):
            a, b = u[t], i[t]
            e = r[t] - (mu + bu[a] + bi[b] + P[a] @ Q[b])
            bu[a] += lr * (e - reg * bu[a]); bi[b] += lr * (e - reg * bi[b])
            P[a], Q[b] = P[a] + lr * (e * Q[b] - reg * P[a]), Q[b] + lr * (e * P[a] - reg * Q[b])
    return lambda a, b: mu + bu[a] + bi[b] + (P[a] * Q[b]).sum(-1)
# endregion
# region ndcg
def ndcg(relevance_in_shown_order, k=10):
    """1.0 means the best possible order. Mistakes near the top cost most."""
    r = np.asarray(relevance_in_shown_order, float); w = 1 / np.log2(np.arange(2, k + 2))
    dcg  = lambda x: ((2 ** x[:k] - 1) * w[:len(x[:k])]).sum()
    best = dcg(np.sort(r)[::-1])
    return dcg(r) / best if best else 0.0
# endregion
if __name__ == "__main__":
    U, I = 400, 250; A_, B_ = rng.normal(0, 1, (U, 3)), rng.normal(0, 1, (I, 3)); full = np.clip(3.3 + rng.normal(0, .35, (U, 1)) + rng.normal(0, .45, (1, I)) + .55 * A_ @ B_.T + rng.normal(0, .35, (U, I)), 1, 5); m = rng.random((U, I)); tr, te = m < .2, m > .7
    u, i = np.where(tr); f = factorise(u, i, full[tr], U, I); uu, ii = np.where(te); rm = lambda p: float(np.sqrt(np.mean((p - full[te]) ** 2))); mu = full[tr].mean(); it = np.array([full[tr[:, j], j].mean() if tr[:, j].any() else mu for j in range(I)])
    nd = lambda score: float(np.mean([ndcg(np.round(full[a, np.where(te[a])[0]])[np.argsort(-score(a, np.where(te[a])[0]))] - 1) for a in range(U)]))
    assert ndcg([3, 2, 1]) == 1 and ndcg([1, 2, 3]) < 1; record("recsys", rmse=dict(average=rm(mu), item=rm(it[ii]), mf=rm(f(uu, ii))), ndcg=dict(random=nd(lambda a, j: rng.random(len(j))), popular=nd(lambda a, j: it[j]), mf=nd(lambda a, j: f(np.full(len(j), a), j))), ex=[float(ndcg([3, 2, 0, 1])), float(ndcg([0, 1, 2, 3]))])
