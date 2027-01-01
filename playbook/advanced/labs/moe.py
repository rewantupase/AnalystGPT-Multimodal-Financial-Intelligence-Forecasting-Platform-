"""A mixture of experts: routing, collapse, and the fix."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from plot import *
torch.set_num_threads(1)
# region moe
class MoE(nn.Module):
    """Many small networks. A router picks the best k for each token, so most sit idle."""
    def __init__(self, dim, hidden, experts=8, k=2):
        super().__init__(); self.k = k; self.router = nn.Linear(dim, experts, bias=False)
        self.experts = nn.ModuleList(nn.Sequential(nn.Linear(dim, hidden), nn.ReLU(), nn.Linear(hidden, dim)) for _ in range(experts))

    def forward(self, x):
        p = self.router(x).softmax(-1)                        # (tokens, experts)
        weight, chosen = p.topk(self.k); weight = weight / weight.sum(-1, keepdim=True)
        out = torch.zeros_like(x)
        for e, net in enumerate(self.experts):
            token, slot = (chosen == e).nonzero(as_tuple=True)
            if len(token): out[token] += weight[token, slot, None] * net(x[token])
        load = F.one_hot(chosen, p.shape[-1]).float().mean((0, 1))
        balance = p.shape[-1] * (p.mean(0) * load).sum()      # 1 when the work is spread evenly
        return out, balance, load
# endregion
if __name__ == "__main__":
    torch.manual_seed(0); C = torch.randn(16, 16) * 2; A_ = torch.randn(16, 16, 16) * .6
    def data(n): c = torch.randint(0, 16, (n,)); x = C[c] + torch.randn(n, 16) * .5; return x, torch.tanh(torch.einsum("ni,nij->nj", x - C[c], A_[c]) + A_[c, 0])
    def run(aux, seed, skew=3.):
        torch.manual_seed(seed); m = MoE(16, 24); m.router.weight.data[0] += skew * C.mean(0) / C.mean(0).norm(); o = torch.optim.Adam(m.parameters(), 2e-3)
        for i in range(2500): x, y = data(256); z, b, _ = m(x); l = F.mse_loss(z, y) + aux * b; o.zero_grad(); l.backward(); o.step()
        with torch.no_grad(): x, y = data(20000); z, _, l = m(x); return float(F.mse_loss(z, y)), l.numpy()
    R = {a: [run(a, s) for s in range(3)] for a in (0, .05)}; fig, ax = plt.subplots(1, 2, figsize=(8, 3.2), sharey=True)
    for q, (a, r), n, c in zip(ax, R.items(), ("No balance term", "With balance term"), (O, B)): q.bar(range(1, 9), 100 * np.sort(r[0][1])[::-1], color=c, width=.7); q.axhline(12.5, color=MUTE, ls="--", lw=1.2); q.set_title(n, fontsize=12); q.set(xlabel="Expert, busiest first"); q.grid(axis="x", visible=False)
    ax[0].set_ylabel("Share of the work (%)"); save(fig, "moe"); torch.manual_seed(0); d = nn.Sequential(nn.Linear(16, 48), nn.ReLU(), nn.Linear(48, 16)); o = torch.optim.Adam(d.parameters(), 2e-3)
    for i in range(2500): x, y = data(256); l = F.mse_loss(d(x), y); o.zero_grad(); l.backward(); o.step()
    with torch.no_grad(): x, y = data(20000); dl = float(F.mse_loss(d(x), y))
    record("moe", err={str(a): float(np.mean([q[0] for q in r])) for a, r in R.items()}, idle={str(a): [int((q[1] < .02).sum()) for q in r] for a, r in R.items()}, top={str(a): float(np.mean([q[1].max() for q in r])) for a, r in R.items()}, dense=dl)
