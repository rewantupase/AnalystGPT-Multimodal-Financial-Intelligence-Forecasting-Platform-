"""Honest doubt: conformal prediction, ensembles on strange inputs, and a Gaussian process."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from data import fashion, mnist
from plot import *
torch.set_num_threads(2); rng = np.random.default_rng(0)
# region conformal
def conformal_sets(cal_probs, cal_labels, test_probs, miss=0.1):
    """Turn any classifier into one that returns a set holding the truth 90% of the time."""
    n = len(cal_labels)
    surprise = 1 - cal_probs[np.arange(n), cal_labels]              # how unlikely was the truth?
    limit = np.quantile(surprise, np.ceil((n + 1) * (1 - miss)) / n, method="higher")
    return 1 - test_probs <= limit                                  # include every plausible class
# endregion
# region gp
def gaussian_process(x, y, q, width=0.8, noise=0.05):
    """Similar inputs have similar outputs. Returns a guess and how unsure it is."""
    k = lambda a, b: np.exp(-(a[:, None] - b[None]) ** 2 / (2 * width**2))
    L = np.linalg.cholesky(k(x, x) + noise**2 * np.eye(len(x)))
    w = np.linalg.solve(L, k(x, q))
    return w.T @ np.linalg.solve(L, y), np.sqrt(np.maximum(1 - (w**2).sum(0), 0))
# endregion
if __name__ == "__main__":
    X, y, T, t = [torch.tensor(a.copy()) for a in fashion()]; f = lambda a: (a.float().view(-1, 784) / 255 - .286) / .353; X, T = f(X), f(T); y, t = y.long(), t.numpy(); O_ = f(torch.tensor(mnist()[2])); P, Q = [], []
    for s in range(5):
        torch.manual_seed(s); m = nn.Sequential(nn.Linear(784, 128), nn.ReLU(), nn.Linear(128, 64), nn.ReLU(), nn.Linear(64, 10)); o = torch.optim.Adam(m.parameters(), 1e-3)
        for i in range(1800): k = torch.randint(0, 60000, (128,)); l = F.cross_entropy(m(X[k]), y[k]); o.zero_grad(); l.backward(); o.step()
        with torch.no_grad(): P.append(m(T).softmax(1).numpy()); Q.append(m(O_).softmax(1).numpy())
    C = conformal_sets(P[0][:2000], t[:2000], P[0][2000:]); tt = t[2000:]; n = C.sum(1); cov = float(C[np.arange(len(tt)), tt].mean()); ent = lambda p: -(p * np.log(p + 1e-9)).sum(-1); from sklearn.metrics import roc_auc_score as au; ood = lambda a, b: float(au(np.r_[np.zeros(len(a)), np.ones(len(b))], np.r_[a, b])); E, F_ = np.mean(P, 0), np.mean(Q, 0); shirt = tt == 6
    R = dict(coverage=cov, size=float(n.mean()), one=float((n == 1).mean()), shirt_cov=float(C[shirt, 6].mean()), bag_cov=float(C[tt == 8, 8].mean()), digit_conf=float((Q[0].max(1) > .9).mean()), digit_conf_ens=float((F_.max(1) > .9).mean()), ood_single=ood(ent(P[0]), ent(Q[0])), ood_ens=ood(ent(E), ent(F_)), acc=float((P[0].argmax(1) == t).mean()), acc_ens=float((E.argmax(1) == t).mean()))
    x = np.array([-4, -3.2, -2.5, -1.2, -.6, 2.6, 3.2]); q = np.linspace(-5.5, 5.5, 300); mu, sd = gaussian_process(x, np.sin(x), q); fig, ax = plt.subplots(); ax.fill_between(q, mu - 2 * sd, mu + 2 * sd, color=B, alpha=.2, lw=0); ax.plot(q, mu, color=B); ax.plot(x, np.sin(x), "o", color=O, ms=9); ax.text(1, -1.95, "no data here,\nso it says so", ha="center", fontsize=10); ax.set(xlabel="Input", ylabel="Output", ylim=(-2.6, 2.6)); save(fig, "gp"); record("uncertain", **R)
