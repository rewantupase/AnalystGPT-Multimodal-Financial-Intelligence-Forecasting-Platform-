"""DDPM on a 2-D shape, and the same noising process on a photograph."""
import numpy as np, torch, torch.nn as nn, matplotlib.image as mi
from sklearn.datasets import make_moons, load_sample_image
from plot import *
torch.manual_seed(0); torch.set_num_threads(2)
# region ddpm
T = 200
beta = torch.linspace(1e-4, 0.05, T)                 # how much noise each step adds
alpha_bar = torch.cumprod(1 - beta, 0)               # how much signal is left by step t

def add_noise(x0, t, eps):                           # jump straight to step t
    a = alpha_bar[t][:, None]
    return a.sqrt() * x0 + (1 - a).sqrt() * eps

def train_step(model, opt, x0):
    t, eps = torch.randint(T, (len(x0),)), torch.randn_like(x0)
    loss = ((model(add_noise(x0, t, eps), t) - eps) ** 2).mean()   # guess the noise
    opt.zero_grad(); loss.backward(); opt.step()
    return loss.item()

@torch.no_grad()
def sample(model, n):
    x = torch.randn(n, 2)                            # start from pure static
    for t in reversed(range(T)):
        eps = model(x, torch.full((n,), t))
        x = (x - beta[t] / (1 - alpha_bar[t]).sqrt() * eps) / (1 - beta[t]).sqrt()
        if t: x += beta[t].sqrt() * torch.randn_like(x)
        if t in SNAP: SNAP[t] = x.clone()
    return x
# endregion
SNAP = {150: None, 60: None, 20: None, 0: None}
class Net(nn.Module):
    def __init__(s):
        super().__init__(); s.f = nn.Sequential(nn.Linear(2 + 32, 160), nn.SiLU(), nn.Linear(160, 160), nn.SiLU(), nn.Linear(160, 160), nn.SiLU(), nn.Linear(160, 2))
    def forward(s, x, t):
        w = t[:, None] / T * 10 * 2 ** torch.linspace(-2, 4, 16); return s.f(torch.cat([x, w.sin(), w.cos()], 1))
if __name__ == "__main__":
    X = torch.tensor(make_moons(6000, noise=.05, random_state=0)[0], dtype=torch.float32); X = (X - X.mean(0)) / X.std(0)
    m = Net(); o = torch.optim.Adam(m.parameters(), 2e-3); sch = torch.optim.lr_scheduler.CosineAnnealingLR(o, 5000)
    for i in range(5000): l = train_step(m, o, X[torch.randint(len(X), (256,))]); sch.step()
    x = sample(m, 900); fig, ax = plt.subplots(1, 4, figsize=(8, 2.4))
    for a, (t, p) in zip(ax, SNAP.items()): a.scatter(*p.T, s=2.5, color=B); a.set(xlim=(-3, 3), ylim=(-3, 3), xticks=[], yticks=[], title=f"{T - t} of {T} steps done" if t else "finished"); a.title.set_fontsize(11); a.grid(False)
    save(fig, "ddpm"); d = torch.cdist(x, X).min(1).values.median().item()
    img = load_sample_image("flower.jpg")[20:404, 100:612] / 255.; z = np.random.default_rng(0).normal(size=img.shape); strips = []
    for ab in (1, .7, .25, .02): strips.append(np.clip((np.sqrt(ab) * (img * 2 - 1) + np.sqrt(1 - ab) * z + 1) / 2, 0, 1)[::2, ::2])
    gap = np.ones((192, 6, 3)); mi.imsave(OUT / "noise.jpg", np.hstack([strips[0], gap, strips[1], gap, strips[2], gap, strips[3]]), pil_kwargs={"quality": 78})
    # ViT patches and a convolution on a photo
    im = load_sample_image("china.jpg")[0:400, 100:500] / 255.; n = 8; s = 50; g = 8; can = np.ones((n * s + (n - 1) * g,) * 2 + (3,))
    for i in range(n):
        for j in range(n): can[i * (s + g):i * (s + g) + s, j * (s + g):j * (s + g) + s] = im[i * s:(i + 1) * s, j * s:(j + 1) * s]
    gr = im.mean(2); Kx = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]]); from numpy.lib.stride_tricks import sliding_window_view as sw
    e = np.hypot((sw(gr, (3, 3)) * Kx).sum((2, 3)), (sw(gr, (3, 3)) * Kx.T).sum((2, 3))); e = np.clip(e / 1.6, 0, 1); e = np.pad(e, 1)
    mi.imsave(OUT / "patches.jpg", can, pil_kwargs={"quality": 80}); mi.imsave(OUT / "conv.jpg", np.hstack([im, np.ones((400, 10, 3)), np.repeat(1 - e[..., None], 3, 2)]), pil_kwargs={"quality": 80})
    record("diffusion", loss=l, median_dist=d)
