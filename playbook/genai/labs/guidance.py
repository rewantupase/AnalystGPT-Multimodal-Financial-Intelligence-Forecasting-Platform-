"""Classifier-free guidance: trade variety for obedience, on digits, with a model trained here."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F, matplotlib.image as mi
from data import mnist
from unet import UNet
from plot import *
torch.set_num_threads(4); torch.manual_seed(0)
# region cfg
NOTHING = 10                                       # a special "no instruction" label

def train_step(net, x1, label):
    drop = torch.rand(len(x1)) < 0.15              # sometimes hide the instruction
    label = torch.where(drop, NOTHING, label)
    x0, t = torch.randn_like(x1), torch.rand(len(x1), 1)
    return F.mse_loss(net((1 - t) * x0 + t * x1, t, label), x1 - x0)

@torch.no_grad()
def sample(net, label, guidance, steps=40):
    x = torch.randn(len(label), 784); none = torch.full_like(label, NOTHING)
    for i in range(steps):
        t = torch.full((len(x), 1), i / steps)
        free, told = net(x, t, none), net(x, t, label)
        x = x + (free + guidance * (told - free)) / steps      # exaggerate what the instruction changed
    return x
# endregion
if __name__ == "__main__":
    a, l, *_ = mnist(); X = torch.tensor(a).float().view(-1, 784) / 127.5 - 1; y = torch.tensor(l).long(); m = UNet(); n = 4000; o = torch.optim.AdamW(m.parameters(), 1e-3); s = torch.optim.lr_scheduler.OneCycleLR(o, 3e-3, n)
    for i in range(n): k = torch.randint(0, 60000, (128,)); q = train_step(m, X[k], y[k]); o.zero_grad(); q.backward(); o.step(); s.step()
    c = nn.Sequential(nn.Linear(784, 200), nn.ReLU(), nn.Linear(200, 10)); o = torch.optim.Adam(c.parameters(), 1e-3)
    for i in range(1500): k = torch.randint(0, 60000, (128,)); q = F.cross_entropy(c(X[k]), y[k]); o.zero_grad(); q.backward(); o.step()
    R, rows = {}, []; L = torch.arange(1000) % 10
    for g in (0., 1., 3., 8.): torch.manual_seed(1); z = sample(m, L, g); R[g] = [float((c(z).argmax(1) == L).float().mean()), float(torch.stack([z[L == d].clamp(-1, 1).std(0).mean() for d in range(10)]).mean())]; rows.append(z[[0, 10, 20, 1, 11, 21, 4, 14, 24, 7, 17, 27]].clamp(-1, 1))
    R["real"] = [1., float(torch.stack([X[y == d].std(0).mean() for d in range(10)]).mean())]; pad = lambda i: np.pad((1 - i.view(28, 28).numpy()) / 2, 1, constant_values=1); g = np.vstack([np.hstack([pad(i) for i in r]) for r in rows]); mi.imsave(OUT / "guidance.jpg", np.repeat(np.repeat(g, 3, 0), 3, 1), cmap="gray", vmin=0, vmax=1, pil_kwargs={"quality": 80}); record("guidance", R={str(k): v for k, v in R.items()})
