"""Learning by copying: why averages crash, and why small errors snowball."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from plot import *
torch.manual_seed(0); torch.set_num_threads(2); rng = np.random.default_rng(0)
net = lambda i, o: nn.Sequential(nn.Linear(i, 128), nn.SiLU(), nn.Linear(128, 128), nn.SiLU(), nn.Linear(128, o))
def demo(n): side = np.where(rng.random(n) < .5, 1, -1)[:, None]; t = np.linspace(0, 1, 16)[None]; y = side * (.8 + rng.normal(0, .07, (n, 1))) * np.sin(np.pi * t) ** 1.3; return torch.tensor(y, dtype=torch.float32)
if __name__ == "__main__":
    D = demo(3000); mean = D.mean(0); f = net(17, 16); o = torch.optim.Adam(f.parameters(), 2e-3)
    # region policy
    for _ in range(4000):                                     # flow policy: learn a direction for noise -> whole path
        path = D[torch.randint(0, len(D), (256,))]
        noise, t = torch.randn_like(path), torch.rand(256, 1)
        guess = f(torch.cat([(1 - t) * noise + t * path, t], 1))
        loss = F.mse_loss(guess, path - noise); o.zero_grad(); loss.backward(); o.step()
    # endregion
    with torch.no_grad():
        x = torch.randn(400, 16)
        for i in range(30): x = x + f(torch.cat([x, torch.full((400, 1), i / 30)], 1)) / 30
    hit = lambda p: float((p[:, 7:9].abs().min(1)[0] < .35).float().mean()); X = np.linspace(0, 10, 16); fig, ax = plt.subplots(1, 2, figsize=(8, 3.1), sharey=True)
    for q, P, t, c in ((ax[0], mean[None], "Average of the demonstrations", O), (ax[1], x[:25], "Sampled from a flow policy", B)):
        q.add_patch(plt.Circle((5, 0), 1, color=MUTE, alpha=.6, transform=matplotlib.transforms.Affine2D().scale(1, .35) + q.transData)); [q.plot(X, a, color=c, lw=1.4 if len(P) > 1 else 3, alpha=.7 if len(P) > 1 else 1) for a in P.numpy()]; q.set(xlim=(0, 10), ylim=(-1.2, 1.2), xticks=[], yticks=[]); q.grid(False); q.set_title(t, fontsize=12)
    save(fig, "policy"); # lane keeping: clone an expert, drift, DAgger
    def expert(s): far = np.abs(s[:, 0] + s[:, 1]) > .2; return np.where(far, np.clip(-2 * s[:, 0] - 2.5 * s[:, 1], -1, 1), 0)   # relaxed near the middle, firm outside
    road = lambda s, a, n: np.stack([s[:, 0] + .1 * s[:, 1], .97 * s[:, 1] + .1 * a + n], 1)
    def roll(pi, n, T, noise=.05):
        s = rng.normal(0, .02, (n, 2)); H = []
        for _ in range(T): H.append(s); s = road(s, pi(s), rng.normal(0, noise, n))
        return np.stack(H)
    def clone(S, A_):
        torch.manual_seed(0); m = net(2, 1); o = torch.optim.Adam(m.parameters(), 2e-3); S, A_ = [torch.tensor(q, dtype=torch.float32) for q in (S, A_)]
        for _ in range(1200): k = torch.randint(0, len(S), (128,)); l = F.mse_loss(m(S[k])[:, 0], A_[k]); o.zero_grad(); l.backward(); o.step()
        return lambda s: m(torch.tensor(s, dtype=torch.float32)).detach().numpy()[:, 0]
    S = roll(expert, 6, 50, .004).reshape(-1, 2); A1 = expert(S); off = lambda pi: float((np.abs(roll(pi, 400, 300)[:, :, 0]).max(0) > 1).mean()); R = {"expert": off(expert), "clone": off(clone(S, A1))}; pi = clone(S, A1)
    for r in range(3): N_ = roll(pi, 6, 50).reshape(-1, 2); S = np.r_[S, N_]; A1 = np.r_[A1, expert(N_)]; pi = clone(S, A1); R[f"dagger{r+1}"] = off(pi)
    more = roll(expert, 24, 50, .004).reshape(-1, 2); R["clone4x"] = off(clone(more, expert(more))); record("robot", hit=dict(mean=hit(mean[None]), flow=hit(x)), left=float((x[:, 8] > 0).float().mean()), off=R)
