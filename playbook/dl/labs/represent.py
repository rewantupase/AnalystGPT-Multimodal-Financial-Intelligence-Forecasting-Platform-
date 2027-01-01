"""Learning without labels (SimCLR style) and transfer learning, measured with few labels."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from sklearn.linear_model import LogisticRegression
from data import fashion, mnist
from plot import *
torch.set_num_threads(4)
# region nce
def contrastive_loss(a, b, temperature=0.2):
    """a[i] and b[i] are two views of picture i. Everyone else in the batch is a stranger."""
    z = F.normalize(torch.cat([a, b]), dim=1); n = len(a)
    sim = z @ z.T / temperature
    sim.fill_diagonal_(-1e9)                            # you cannot be your own partner
    partner = torch.cat([torch.arange(n) + n, torch.arange(n)])
    return F.cross_entropy(sim, partner)
# endregion
def views(x):
    n = len(x); s = .55 + .45 * torch.rand(n); s = torch.where(torch.rand(n) < .5, -1., 1.) * s, s; t = torch.zeros(n, 2, 3); t[:, 0, 0] = s[0]; t[:, 1, 1] = s[1]; t[:, :, 2] = (torch.rand(n, 2) - .5) * .5; v = F.grid_sample(x, F.affine_grid(t, x.shape, align_corners=False), align_corners=False)
    return v * (.6 + .8 * torch.rand(n, 1, 1, 1)) + torch.randn_like(v) * .05
body = lambda: nn.Sequential(nn.Conv2d(1, 32, 3, 2, 1), nn.BatchNorm2d(32), nn.ReLU(), nn.Conv2d(32, 64, 3, 2, 1), nn.BatchNorm2d(64), nn.ReLU(), nn.Conv2d(64, 128, 3, 2, 1), nn.BatchNorm2d(128), nn.ReLU(), nn.AdaptiveAvgPool2d(2), nn.Flatten())
if __name__ == "__main__":
    X, y, T, t = [torch.tensor(a.copy()) for a in fashion()]; X, T = X.float()[:, None] / 255, T.float()[:, None] / 255; y, t = y.long(), t.long(); feat = lambda m, x: (m.eval(), torch.cat([m(q).detach() for q in x.split(2000)]))[1].numpy()
    torch.manual_seed(0); b = body(); h = nn.Sequential(nn.Linear(512, 128), nn.ReLU(), nn.Linear(128, 64)); o = torch.optim.Adam([*b.parameters(), *h.parameters()], 1e-3)
    for i in range(900): x = X[torch.randint(0, 60000, (256,))]; l = contrastive_loss(h(b(views(x))), h(b(views(x)))); o.zero_grad(); l.backward(); o.step()
    torch.manual_seed(0); rnd = body(); rnd(X[:2000]); M, my, *_ = mnist(); M = torch.tensor(M).float()[:, None] / 255; my = torch.tensor(my).long(); torch.manual_seed(0); tr = body(); hd = nn.Linear(512, 10); o = torch.optim.Adam([*tr.parameters(), *hd.parameters()], 1e-3)
    for i in range(900): k = torch.randint(0, 60000, (256,)); l = F.cross_entropy(hd(tr(M[k])), my[k]); o.zero_grad(); l.backward(); o.step()
    Ft = {"Raw pixels": (X[:6000].flatten(1).numpy(), T.flatten(1).numpy()), "Untrained network": (feat(rnd, X[:6000]), feat(rnd, T)), "Trained on digits": (feat(tr, X[:6000]), feat(tr, T)), "Contrastive, no labels": (feat(b, X[:6000]), feat(b, T))}; ns = (50, 200, 1000, 5000); R = {}
    for n, (f, g) in Ft.items(): s = f.std(0) + 1e-3; R[n] = {k: float(np.mean([LogisticRegression(C=.01 if k < 1000 else .03, max_iter=400).fit(f[i] / s, y[i]).score(g / s, t) for i in [np.random.default_rng(q).choice(6000, k, False) for q in range(3 if k < 5000 else 1)]])) for k in ns}
    def sup(n):
        torch.manual_seed(0); m = nn.Sequential(body(), nn.Linear(512, 10)); o = torch.optim.Adam(m.parameters(), 1e-3)
        for i in range(400): k = torch.randint(0, n, (min(n, 128),)); l = F.cross_entropy(m(X[k]), y[k]); o.zero_grad(); l.backward(); o.step()
        m.eval(); return float((m(T).argmax(1) == t).float().mean())
    R["Trained from scratch"] = {n: sup(n) for n in ns}
    fig, ax = plt.subplots(figsize=(6.6, 4.4))
    for (n, v), c in zip([(k, R[k]) for k in ("Contrastive, no labels", "Trained from scratch", "Raw pixels")], (B, O, A)): ax.plot(range(4), [100 * q for q in v.values()], color=c, marker="o", label=n)
    ax.set_xticks(range(4), ["50", "200", "1,000", "5,000"]); ax.set(xlabel="Labelled images", ylabel="Accuracy (%)"); ax.legend(frameon=False, loc="lower right"); save(fig, "fewlabels"); record("represent", **R)
