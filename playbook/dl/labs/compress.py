"""Distil, prune and quantise the same classifier, and measure what each costs."""
import copy, io, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from data import fashion
from plot import *
torch.set_num_threads(2)
# region distil
def distil_loss(student, teacher, y, T=4.0, mix=0.9):
    """Learn from the teacher's doubts as well as from the right answer."""
    soft = F.kl_div(F.log_softmax(student / T, 1), F.softmax(teacher / T, 1), reduction="batchmean") * T * T
    return mix * soft + (1 - mix) * F.cross_entropy(student, y)
# endregion
# region quant
def quantise(w, bits=8):
    """One scale per row. Store small whole numbers; multiply back when needed."""
    top = 2 ** (bits - 1) - 1
    scale = w.abs().amax(1, keepdim=True) / top
    return (w / scale).round().clamp(-top, top) * scale
# endregion
if __name__ == "__main__":
    X, y, T, t = [torch.tensor(a.copy()) for a in fashion()]; X, T = (X.float().view(-1, 784) / 255 - .286) / .353, (T.float().view(-1, 784) / 255 - .286) / .353; y, t = y.long(), t.long(); acc = lambda m: float((m(T).argmax(1) == t).float().mean())
    net = lambda w: nn.Sequential(nn.Linear(784, w), nn.ReLU(), nn.Linear(w, w), nn.ReLU(), nn.Linear(w, 10)); N = 5000
    def fit(m, loss, steps, n=60000, lr=1e-3, mask=None, aug=0):
        o = torch.optim.AdamW(m.parameters(), lr, weight_decay=.01); s = torch.optim.lr_scheduler.OneCycleLR(o, lr * 2, steps)
        for i in range(steps):
            k = torch.randint(0, n, (128,)); l = loss(m, X[k], y[k]); o.zero_grad(); l.backward(); o.step(); s.step()
            if mask: 
                with torch.no_grad(): [p.mul_(q) for p, q in mask]
        return m
    ce = lambda m, x, y: F.cross_entropy(m(x), y); torch.manual_seed(0); big = fit(net(512), ce, 4000); big.eval(); R = dict(teacher=acc(big)); st = lambda m, x, y: distil_loss(m(x), big(x).detach(), y)
    for n, f in (("small alone", ce), ("small distilled", st)): R[n] = np.mean([(torch.manual_seed(s), acc(fit(net(24), f, 2500, N)))[1] for s in range(3)]).item()
    P = {}
    for z in (0, .5, .8, .9, .95, .98, .99):
        m = copy.deepcopy(big); W = [q.weight for q in m if isinstance(q, nn.Linear)][:2]; ms = [(w, (w.abs() > torch.quantile(w.detach().abs().flatten(), z) if z < .999 else w).float()) for w in W]
        with torch.no_grad(): [w.mul_(k) for w, k in ms]
        a = acc(m); P[z] = [a, acc(fit(m, ce, 500, lr=5e-4, mask=ms)) if z >= .8 else a]
    fig, ax = plt.subplots(); ks = list(P); 
    for j, c, n in ((1, B, "pruned, then retrained"), (0, O, "pruned only")): ax.plot(range(len(ks)), [100 * P[k][j] for k in ks], color=c, marker="o", label=n)
    ax.set_xticks(range(len(ks)), [f"{100*k:.0f}%" for k in ks]); ax.set(xlabel="Weights removed", ylabel="Accuracy (%)", ylim=(0, 100)); ax.legend(frameon=False, loc="lower left"); save(fig, "prune"); Q = {}
    for b in (8, 6, 4, 3, 2):
        m = copy.deepcopy(big)
        with torch.no_grad(): [q.weight.copy_(quantise(q.weight, b)) for q in m if isinstance(q, nn.Linear)]
        Q[b] = acc(m)
    record("compress", **R, prune={str(k): v for k, v in P.items()}, quant=Q, params={w: sum(p.numel() for p in net(w).parameters()) for w in (512, 24)})
