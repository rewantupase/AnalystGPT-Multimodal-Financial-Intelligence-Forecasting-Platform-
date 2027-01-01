"""Error against data and model size: straight lines on log paper, measured."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from data import mnist
from plot import *
torch.set_num_threads(1)
# region fit
def power_law(x, y):
    """y = a * x^(-b) is a straight line once you take logs of both sides."""
    slope, intercept = np.polyfit(np.log(x), np.log(y), 1)
    return np.exp(intercept), -slope
# endregion
if __name__ == "__main__":
    X, y, T, t = [torch.tensor(a) for a in mnist()]; X, T = X.float().view(-1, 784) / 255, T.float().view(-1, 784) / 255; y, t = y.long(), t.long()
    def run(n, w, s, steps=900):
        torch.manual_seed(s); m = nn.Sequential(nn.Linear(784, w), nn.ReLU(), nn.Linear(w, 10)); o = torch.optim.AdamW(m.parameters(), 2e-3, weight_decay=.05); k0 = torch.randperm(60000)[:n]; best = 9
        for i in range(steps):
            k = k0[torch.randint(0, n, (128,))]; l = F.cross_entropy(m(X[k]), y[k]); o.zero_grad(); l.backward(); o.step()
            if i % 50 == 49:
                with torch.no_grad(): best = min(best, float(F.cross_entropy(m(T), t)))
        return best
    ns = [300, 1000, 3000, 10000, 30000, 60000]; E = [np.mean([run(n, 256, s, 900 if n < 20000 else 2500) for s in range(2)]) for n in ns]; a, b = power_law(ns, E); ws = [2, 4, 8, 16, 32, 64]; W = [np.mean([run(60000, w, s, 1800) for s in range(2)]) for w in ws]
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.5)); ax[0].plot(ns, E, "o", color=B, ms=8); ax[0].plot(ns, a * np.array(ns) ** -b, color=MUTE, ls="--", lw=1.4); ax[0].set(xscale="log", yscale="log", xlabel="Training images", ylabel="Loss on unseen digits"); ax[1].plot(ws, W, "o-", color=O, ms=8); ax[1].set(xscale="log", yscale="log", xlabel="Hidden units"); ax[1].set_xticks(ws, ws)
    for q in ax: q.set_yticks([.1, .2, .5, 1], ["0.1", "0.2", "0.5", "1"]); q.minorticks_off()
    save(fig, "scaling"); record("scaling", data=dict(zip(map(str, ns), map(float, E))), b=float(b), a=float(a), width=dict(zip(map(str, ws), map(float, W))))
