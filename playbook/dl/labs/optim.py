"""Optimisers written by hand, a learning-rate sweep, and schedules, on Fashion-MNIST."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from data import fashion
from plot import *
torch.set_num_threads(1)
# region adam
class AdamW:
    def __init__(self, params, lr=1e-3, b1=0.9, b2=0.999, eps=1e-8, decay=0.01):
        self.p = list(params); self.h = lr, b1, b2, eps, decay; self.t = 0
        self.m = [torch.zeros_like(p) for p in self.p]     # running average of the slope
        self.v = [torch.zeros_like(p) for p in self.p]     # running average of slope squared

    @torch.no_grad()
    def step(self):
        lr, b1, b2, eps, decay = self.h; self.t += 1
        for p, m, v in zip(self.p, self.m, self.v):
            p *= 1 - lr * decay                            # decay the weight directly
            m.mul_(b1).add_(p.grad, alpha=1 - b1)
            v.mul_(b2).addcmul_(p.grad, p.grad, value=1 - b2)
            mh, vh = m / (1 - b1**self.t), v / (1 - b2**self.t)   # fix the cold start
            p -= lr * mh / (vh.sqrt() + eps)
            p.grad = None
# endregion
if __name__ == "__main__":
    X, y, T, t = [torch.tensor(a.copy()) for a in fashion()]; X, T = (X.float().view(-1, 784) / 255 - .286) / .353, (T.float().view(-1, 784) / 255 - .286) / .353; y, t = y.long(), t.long()
    mk = lambda: (torch.manual_seed(0), nn.Sequential(nn.Linear(784, 128), nn.ReLU(), nn.Linear(128, 64), nn.ReLU(), nn.Linear(64, 10)))[1]
    a, b = mk(), mk(); oa, ob = AdamW(a.parameters()), torch.optim.AdamW(b.parameters(), 1e-3, weight_decay=.01)
    for i in range(20): F.cross_entropy(a(X[:64]), y[:64]).backward(); oa.step(); ob.zero_grad(); F.cross_entropy(b(X[:64]), y[:64]).backward(); ob.step()
    assert all(torch.allclose(p, q, atol=1e-5) for p, q in zip(a.parameters(), b.parameters()))
    def run(opt, steps=700, sched=None):
        m = mk(); o = opt(m.parameters()); s = sched(o) if sched else None; L = []
        for i in range(steps): k = torch.randint(0, 60000, (128,)); l = F.cross_entropy(m(X[k]), y[k]); o.zero_grad(); l.backward(); o.step(); L.append(l.item()); s and s.step()
        with torch.no_grad(): return float(F.cross_entropy(m(X[:10000]), y[:10000])), float((m(T).argmax(1) == t).float().mean()), L
    lrs = [1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1.]; S = {n: [min(run(lambda p, r=r: f(p, r))[0], 3) for r in lrs] for n, f in (("SGD", torch.optim.SGD), ("SGD + momentum", lambda p, r: torch.optim.SGD(p, r, momentum=.9)), ("Adam", torch.optim.Adam))}
    S = {k: [3 if v != v else v for v in r] for k, r in S.items()}
    fig, ax = plt.subplots()
    for (n, v), c in zip(S.items(), (A, O, B)): ax.plot(lrs, v, color=c, marker="o", label=n)
    ax.set(xscale="log", xlabel="Learning rate", ylabel="Loss after 700 steps", ylim=(0, 3.1)); ax.legend(frameon=False, loc="upper center", ncol=3, fontsize=10, bbox_to_anchor=(.5, 1.14)); save(fig, "lrsweep")
    C = torch.optim.lr_scheduler; n = 2500; sc = {}
    for k, f in (("constant 0.003", None), ("warm-up + cosine", lambda o: C.LambdaLR(o, lambda i: min(1, i / 100) * .5 * (1 + np.cos(np.pi * i / n))))): r = run(lambda p: torch.optim.Adam(p, 3e-3), n, f); sc[k] = r[:2]
    record("optim", sweep=S, sched=sc)
