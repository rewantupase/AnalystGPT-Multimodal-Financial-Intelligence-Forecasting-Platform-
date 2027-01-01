"""Training on phones that disagree, and training with a privacy guarantee."""
import numpy as np, torch
from data import mnist
from plot import *
torch.manual_seed(0); torch.set_num_threads(2)
# region fed
def federated_average(weights, sizes):
    """Data stays on the phones. Only weights travel, and bigger datasets count for more."""
    total = sum(sizes)
    return sum(w * (n / total) for w, n in zip(weights, sizes))
# endregion
# region dp
def private_gradient(per_person, clip, noise):
    """Limit what any one person can contribute, then hide it in noise."""
    size = per_person.flatten(1).norm(dim=1)
    scale = (clip / (size + 1e-9)).clamp(max=1)
    total = (per_person * scale[:, None, None]).sum(0)
    return (total + noise * clip * torch.randn_like(total)) / len(per_person)

def epsilon(noise, steps, delta=1e-5):
    """Privacy loss for full-batch steps (Renyi accounting). Smaller is more private."""
    return min(steps * a / (2 * noise**2) + np.log(1 / delta) / (a - 1) for a in np.arange(1.01, 500, .05))
# endregion
if __name__ == "__main__":
    X, y, T, t = [torch.tensor(a) for a in mnist()]; X, T = X.float().view(-1, 784) / 255, T.float().view(-1, 784) / 255; y, t = y.long(), t.long(); X, T = [torch.cat([a, torch.ones(len(a), 1)], 1) for a in (X, T)]; Y = torch.eye(10)[y]; acc = lambda W: float(((T @ W).argmax(1) == t).float().mean()); step = lambda W, a, b: a.T @ ((a @ W).softmax(1) - b) / len(a)
    def fed(split, local, rounds=30):
        W = torch.zeros(785, 10); H = []
        for r in range(rounds):
            ws = []
            for c in split:
                w = W.clone()
                for _ in range(local): k = c[torch.randint(0, len(c), (64,))]; w -= .5 * step(w, X[k], Y[k])
                ws.append(w)
            W = federated_average(ws, [len(c) for c in split]); H.append(acc(W))
        return H
    k = torch.randperm(60000)[:20000]; iid = list(k.chunk(10)); o = k[y[k].argsort()]; non = list(o.chunk(10)); R = {"mixed": fed(iid, 40), "one": fed(non, 40), "one, 5 local steps": fed(non, 5)}; fig, ax = plt.subplots()
    for (n, v), c in zip((("everyone has every digit", R["mixed"]), ("each phone has one digit", R["one"])), (B, O)): ax.plot(range(1, 31), [100 * q for q in v], color=c, label=n)
    ax.set(xlabel="Rounds", ylabel="Accuracy (%)", ylim=(0, 100)); ax.legend(frameon=False, loc="lower right"); save(fig, "fed"); D = {}; n = 20000; a, b = X[k], Y[k]; norm = a.norm(dim=1)
    for s in (0, 20, 50, 120, 400):                        # per-example gradient of softmax regression is an outer product
        W = torch.zeros(785, 10); G = 60; C = 1.
        for i in range(G): e = (a @ W).softmax(1) - b; sc = (C / (norm * e.norm(dim=1) + 1e-9)).clamp(max=1); W -= 8. * ((a * sc[:, None]).T @ e + s * C * torch.randn(785, 10)) / n
        D[str(s)] = [float(epsilon(s, G)) if s else None, acc(W)]
    q = torch.randn(6, 785, 10); assert torch.allclose(private_gradient(q, 1e9, 0), q.mean(0), atol=1e-5); assert private_gradient(q, 1., 0).norm() <= 1.0001; record("privacy", fed={n: [v[0], v[4], v[-1]] for n, v in R.items()}, dp=D)
