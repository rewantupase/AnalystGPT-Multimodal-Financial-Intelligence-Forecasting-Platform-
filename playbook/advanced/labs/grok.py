"""Grokking: memorise first, understand much later. Modular addition."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from plot import *
torch.manual_seed(0); torch.set_num_threads(2)
if __name__ == "__main__":
    p = 59; g = torch.cartesian_prod(torch.arange(p), torch.arange(p)); y = (g.sum(1)) % p; k = torch.randperm(p * p); n = int(.45 * p * p); tr, te = k[:n], k[n:]
    class N(nn.Module):
        def __init__(s, d=128): super().__init__(); s.e = nn.Embedding(p, d); s.f = nn.Linear(2 * d, 256); s.o = nn.Linear(256, p)
        def forward(s, x): return s.o(F.relu(s.f(s.e(x).flatten(1))))
    R = {}
    for wd in (1., 0.):
        torch.manual_seed(1); m = N(); o = torch.optim.AdamW(m.parameters(), 1e-3, weight_decay=wd, betas=(.9, .98)); H = []
        for i in range(6001):
            l = F.cross_entropy(m(g[tr]), y[tr]); o.zero_grad(); l.backward(); o.step()
            if i % 50 == 0:
                with torch.no_grad(): H.append([i + 1] + [float((m(g[q]).argmax(1) == y[q]).float().mean()) for q in (tr, te)])
        R[str(wd)] = H
    H = np.array(R["1.0"]); Z = np.array(R["0.0"]); fig, ax = plt.subplots(); ax.plot(H[:, 0], 100 * H[:, 1], color=O, label="training sums"); ax.plot(H[:, 0], 100 * H[:, 2], color=B, label="unseen sums"); ax.plot(Z[:, 0], 100 * Z[:, 2], color=A, label="unseen, no weight decay"); ax.set(xscale="log", xlabel="Training step", ylabel="Accuracy (%)", ylim=(0, 104), xlim=(40, 7000)); ax.legend(frameon=False, loc="center left", fontsize=10); save(fig, "grok"); f = lambda H, j, a: next((int(r[0]) for r in H if r[j] > a), None); record("grok", mem=f(H, 1, .99), gen=f(H, 2, .95), final=H[-1].tolist(), nowd=Z[-1].tolist())
