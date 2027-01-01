"""A graph network where the text is useless alone, and message passing that goes too far."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from plot import *
# region gcn
def normalise(A):
    """Add self-links, then balance by how many neighbours each node has."""
    A = A + torch.eye(len(A)); d = A.sum(1) ** -0.5
    return d[:, None] * A * d

class GCN(nn.Module):
    def __init__(self, *sizes):
        super().__init__(); self.layers = nn.ModuleList(nn.Linear(a, b) for a, b in zip(sizes, sizes[1:]))
    def forward(self, x, A):
        for i, layer in enumerate(self.layers):
            x = A @ layer(x)                          # mix with the neighbours
            if i < len(self.layers) - 1: x = F.relu(x)
        return x
# endregion
if __name__ == "__main__":
    n, k = 1200, 4; R, S = {}, {}
    def data(s): g = torch.Generator().manual_seed(s); y = torch.randint(0, k, (n,), generator=g); P = torch.where(y[:, None] == y, .014, .002); A = (torch.rand(n, n, generator=g) < P).float().triu(1); A = A + A.T; x = F.one_hot(y, k).float() * .7 + torch.randn(n, k, generator=g); return y, A, torch.cat([x, torch.randn(n, 12, generator=g)], 1)
    def fit(y, A, x, L, seed):
        torch.manual_seed(seed); m = GCN(16, *[32] * (L - 1), k); o = torch.optim.Adam(m.parameters(), .01, weight_decay=5e-4); tr = torch.arange(n) < 80
        for i in range(250): l = F.cross_entropy(m(x, A)[tr], y[tr]); o.zero_grad(); l.backward(); o.step()
        return float((m(x, A).argmax(1) == y)[~tr].float().mean())
    for s in range(3):
        y, A, x = data(s); Ah = normalise(A); R.setdefault("Features only", []).append(fit(y, torch.eye(n), x, 2, s)); [S.setdefault(L, []).append(fit(y, Ah, x, L, s)) for L in (1, 2, 3, 4, 8, 16)]
    S = {a: float(np.mean(b)) for a, b in S.items()}; fo = float(np.mean(R["Features only"])); fig, ax = plt.subplots(); ax.plot(range(6), [100 * v for v in S.values()], color=B, marker="o"); ax.axhline(100 * fo, color=O, lw=1.6); ax.text(.1, 100 * fo + 2, "no graph, features only"); ax.axhline(25, color=MUTE, ls="--", lw=1.2); ax.text(0, 27, "guessing", fontsize=10); ax.set_xticks(range(6), list(S)); ax.set(xlabel="Graph layers", ylabel="Accuracy (%)", ylim=(0, 100)); save(fig, "gnn"); record("graph", layers=S, features=fo)
