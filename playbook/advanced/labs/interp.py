"""Superposition: five ideas in two neurons. Then a sparse autoencoder pulls hidden ideas back apart."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from plot import *
torch.set_num_threads(2)
# region toy
def squeeze(sparsity, features=5, hidden=2, steps=4000):
    """Rebuild x from ReLU(WᵀWx + b), where W has far fewer rows than there are features."""
    W = nn.Parameter(torch.randn(hidden, features) * .3); b = nn.Parameter(torch.zeros(features))
    importance = 0.9 ** torch.arange(features)
    opt = torch.optim.Adam([W, b], 5e-3)
    for _ in range(steps):
        x = torch.rand(1024, features) * (torch.rand(1024, features) > sparsity)
        loss = (importance * (x - F.relu(x @ W.T @ W + b)) ** 2).mean()
        opt.zero_grad(); loss.backward(); opt.step()
    return W.detach()
# endregion
# region sae
class SparseAutoencoder(nn.Module):
    """Many possible ideas, few active at once. Keep only the k strongest."""
    def __init__(self, width, ideas, k):
        super().__init__(); self.k = k
        self.enc, self.dec = nn.Linear(width, ideas), nn.Linear(ideas, width, bias=False)
        self.dec.weight.data = F.normalize(self.dec.weight.data, dim=0); self.enc.weight.data = self.dec.weight.data.T.clone()

    def forward(self, h):
        a = F.relu(self.enc(h)); top = a.topk(self.k, -1)
        code = torch.zeros_like(a).scatter_(-1, top.indices, top.values)
        return self.dec(code), code
# endregion
if __name__ == "__main__":
    torch.manual_seed(1); fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.6)); kept = {}
    for q, s, t in ((ax[0], 0., "Ideas always present"), (ax[1], .95, "Each present 5% of the time")):
        W = squeeze(s).numpy(); kept[str(s)] = int((np.linalg.norm(W, axis=0) > .5).sum()); q.set(xlim=(-1.5, 1.5), ylim=(-1.5, 1.5), xticks=[], yticks=[], aspect="equal"); q.grid(False); q.set_title(t, fontsize=12)
        for i in range(5): q.annotate("", W[:, i], (0, 0), arrowprops=dict(arrowstyle="-|>", color=B if np.linalg.norm(W[:, i]) > .5 else MUTE, lw=2.4))
    save(fig, "superposition"); torch.manual_seed(0); D = F.normalize(torch.randn(128, 32), dim=1); data = lambda n: ((torch.rand(n, 128) < .025).float() * (.5 + torch.rand(n, 128))) @ D; m = SparseAutoencoder(32, 192, 4); o = torch.optim.Adam(m.parameters(), 2e-3); N = 9000; used = torch.zeros(192)
    for i in range(N):
        h = data(1024); r, c = m(h); l = ((r - h) ** 2).mean(); o.zero_grad(); l.backward(); o.step(); used = .99 * used + (c > 0).float().sum(0); o.param_groups[0]["lr"] = 2e-3 * min(1, 2 * (1 - i / N))
        with torch.no_grad():
            m.dec.weight.data = F.normalize(m.dec.weight.data, dim=0)
            if i % 300 == 299 and i < N * .7: dead = used < 1; e = (h - r); k = e.norm(dim=1).topk(int(dead.sum()))[1] if dead.any() else None; 
            if i % 300 == 299 and i < N * .7 and dead.any(): v = F.normalize(e[k], dim=1); m.dec.weight.data[:, dead] = v.T; m.enc.weight.data[dead] = v * .8; m.enc.bias.data[dead] = 0
    sim = (F.normalize(m.dec.weight.data, dim=0).T @ D.T).max(0)[0]; rnd = (F.normalize(torch.randn(192, 32), dim=1) @ D.T).max(0)[0]; h = data(8192); record("interp", kept=kept, found=float((sim > .9).float().mean()), median=float(sim.median()), rnd=float(rnd.median()), rndfound=float((rnd > .9).float().mean()), explained=float(1 - ((m(h)[0] - h) ** 2).sum() / ((h - h.mean(0)) ** 2).sum()))
