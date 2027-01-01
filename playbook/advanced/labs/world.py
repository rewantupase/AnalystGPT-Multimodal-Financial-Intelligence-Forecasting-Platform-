"""Learn how a pendulum moves, then plan inside that learned world. Errors pile up with distance."""
import numpy as np, torch, torch.nn as nn
from plot import *
torch.manual_seed(0); torch.set_num_threads(2); rng = np.random.default_rng(0)
def real(s, u): th, w = s[..., 0], s[..., 1]; w = np.clip(w + (15 * np.sin(th) + 3 * np.clip(u, -2, 2)) * .05, -8, 8); return np.stack([th + w * .05, w], -1)
enc = lambda s, u: torch.stack([torch.sin(s[..., 0]), torch.cos(s[..., 0]), s[..., 1] / 8, u / 2], -1)
# region plan
def plan(model, state, horizon=25, samples=300, rounds=4):
    """Imagine many futures, keep the best tenth, imagine again near them."""
    mean, std = torch.zeros(horizon), torch.full((horizon,), 1.5)
    for _ in range(rounds):
        actions = (mean + std * torch.randn(samples, horizon)).clamp(-2, 2)
        s, cost = state.expand(samples, 2), 0
        for t in range(horizon):
            s = model(s, actions[:, t])                                   # dream one step
            angle = torch.atan2(torch.sin(s[:, 0]), torch.cos(s[:, 0]))   # 0 is upright
            cost = cost + angle**2 + .1 * s[:, 1]**2
        best = actions[cost.topk(samples // 10, largest=False).indices]
        mean, std = best.mean(0), best.std(0) + .05
    return mean[0]                                                        # act once, then plan again
# endregion
if __name__ == "__main__":
    n = 20000; S = np.stack([rng.uniform(-np.pi, np.pi, n), rng.uniform(-8, 8, n)], 1); U = rng.uniform(-2, 2, n); D = real(S, U) - S + rng.normal(0, 1, (n, 2)) * [.02, .2];           # sensors are noisy
    S_, U_, D_ = [torch.tensor(a, dtype=torch.float32) for a in (S, U, D)]; sc = D_.std(0)
    def fit(k, steps=3000):
        net = nn.Sequential(nn.Linear(4, 128), nn.SiLU(), nn.Linear(128, 128), nn.SiLU(), nn.Linear(128, 2)); o = torch.optim.Adam(net.parameters(), 2e-3); s = torch.optim.lr_scheduler.CosineAnnealingLR(o, steps)
        for i in range(steps): j = torch.randint(0, k, (min(k, 1024),)); l = ((net(enc(S_[j], U_[j])) - D_[j] / sc) ** 2).mean(); o.zero_grad(); l.backward(); o.step(); s.step()
        return lambda s, u: s + net(enc(s, u)) * sc
    M = {200: fit(200), 20000: fit(20000)}; fig, ax = plt.subplots(); R = {}
    for (k, m), c in zip(M.items(), (O, B)):
        a = np.stack([rng.uniform(-np.pi, np.pi, 300), rng.uniform(-3, 3, 300)], 1); b = torch.tensor(a, dtype=torch.float32); e = []
        with torch.no_grad():
            for t in range(50): u = rng.uniform(-2, 2, 300); a = real(a, u); b = m(b, torch.tensor(u, dtype=torch.float32)); d = b[:, 0].numpy() - a[:, 0]; e.append(float(np.median(np.abs(d))) * 180 / np.pi)
        ax.plot(range(1, 51), e, color=c); ax.text(50, e[-1] * (1.15 if k < 1000 else .5), f"{k:,} examples", ha="right"); R[k] = [e[0], e[9], e[-1]]
    ax.set(xlabel="Steps imagined ahead", ylabel="Typical angle error (degrees)", yscale="log"); save(fig, "world"); C = {}
    for k, m in M.items():
        ok = 0
        for q in range(6):
            s = np.array([np.pi + rng.normal(0, .2), 0.]); up = 0
            for t in range(160):
                with torch.no_grad(): u = float(plan(m, torch.tensor(s, dtype=torch.float32)))
                s = real(s, u); up += t >= 120 and np.cos(s[0]) > .95
            ok += up >= 36
        C[k] = int(ok)
    record("world", err=R, success=C, of=6)
