"""A physics-informed network solves the heat equation without being shown the answer."""
import numpy as np, torch, torch.nn as nn
from plot import *
torch.manual_seed(0); torch.set_num_threads(2)
if __name__ == "__main__":
    net = nn.Sequential(nn.Linear(2, 48), nn.Tanh(), nn.Linear(48, 48), nn.Tanh(), nn.Linear(48, 48), nn.Tanh(), nn.Linear(48, 1)); opt = torch.optim.Adam(net.parameters(), 3e-3); steps = 3500; sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    # region pinn
    def slope(y, x): return torch.autograd.grad(y.sum(), x, create_graph=True)[0]

    for _ in range(steps):
        xt = torch.rand(1000, 2, requires_grad=True)                 # random places and times
        u = net(xt); d = slope(u, xt)
        bends = slope(d[:, 0], xt)[:, 0]
        physics = ((d[:, 1] - 0.1 * bends) ** 2).mean()              # heat equation: u_t = 0.1 u_xx
        x = torch.rand(200, 1)
        start = ((net(torch.cat([x, 0 * x], 1)) - torch.sin(torch.pi * x)) ** 2).mean()
        ends = (net(torch.cat([(x > .5).float(), torch.rand(200, 1)], 1)) ** 2).mean()
        loss = physics + 10 * start + 10 * ends
        opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    # endregion
    x = torch.linspace(0, 1, 101); fig, ax = plt.subplots(); E = {}
    for t, c in ((0., O), (.5, A), (1., B)):
        u = net(torch.stack([x, torch.full_like(x, t)], 1)).detach()[:, 0]; true = np.exp(-.1 * np.pi**2 * t) * np.sin(np.pi * x.numpy()); ax.plot(x, u, color=c); ax.plot(x[::10], true[::10], "o", color=c, ms=6); ax.text(.5, true.max() + .03, f"time {t:g}", ha="center"); E[str(t)] = float(np.abs(u.numpy() - true).max())
    ax.set(xlabel="Position along the rod", ylabel="Temperature", ylim=(0, 1.15)); save(fig, "heat"); record("science", err=E)
