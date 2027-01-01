"""1,000 images only: what actually stops overfitting? Plus double descent in a linear-in-features model."""
import sys, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from data import fashion
from plot import *
torch.set_num_threads(2)
# region dropout
def dropout(x, p, training):
    if not training: return x
    keep = (torch.rand_like(x) > p).float()
    return x * keep / (1 - p)            # scale up now, so testing needs no change
# endregion
# region aug
def augment(x):
    """Random shift of up to 2 pixels and a random mirror, for a batch of 28x28 images."""
    n = len(x); flip = torch.rand(n) < .5
    x = torch.where(flip[:, None, None, None], x.flip(3), x)
    dx, dy = torch.randint(-2, 3, (2, n))
    r = torch.arange(28)
    rows, cols = (r + dy[:, None]).clamp(0, 27), (r + dx[:, None]).clamp(0, 27)
    return x[torch.arange(n)[:, None, None], 0, rows[:, :, None], cols[:, None, :]][:, None]
# endregion
if __name__ == "__main__":
    X, y, T, t = [torch.tensor(a.copy()) for a in fashion()]; X, T = (X.float()[:, None] / 255 - .286) / .353, (T.float()[:, None] / 255 - .286) / .353; y, t = y.long(), t.long(); N = 1000
    class D(nn.Module):
        def __init__(s, p): super().__init__(); s.p = p
        def forward(s, x): return dropout(x, s.p, s.training)
    net = lambda p: nn.Sequential(nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2), nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2), nn.Flatten(), D(p), nn.Linear(32 * 49, 128), nn.ReLU(), D(p), nn.Linear(128, 10)); R = {}
    def run(p=0, wd=0, aug=False, smooth=0, mix=False, n=N, steps=700, seed=0):
        torch.manual_seed(seed); m = net(p); o = torch.optim.AdamW(m.parameters(), 1e-3, weight_decay=wd); s = torch.optim.lr_scheduler.OneCycleLR(o, 2e-3, steps)
        for i in range(steps):
            k = torch.randint(0, n, (96,)); x, q = X[k], F.one_hot(y[k], 10).float(); x = augment(x) if aug else x
            if mix: a = torch.distributions.Beta(.2, .2).sample(); j = torch.randperm(96); x, q = a * x + (1 - a) * x[j], a * q + (1 - a) * q[j]
            l = F.cross_entropy(m(x), q, label_smoothing=smooth); o.zero_grad(); l.backward(); o.step(); s.step()
        m.eval()
        with torch.no_grad(): return [float((m(X[:n]).argmax(1) == y[:n]).float().mean()), float((m(T).argmax(1) == t).float().mean())]
    for n, k in {} .items() if sys.argv[1] != 'reg' else {"Nothing": {}, "Weight decay": dict(wd=.1), "Dropout": dict(p=.4), "Label smoothing": dict(smooth=.1), "Mixup": dict(mix=True), "Augmentation": dict(aug=True), "All of them": dict(wd=.1, p=.3, smooth=.1, mix=True, aug=True), "4× more data": dict(n=4000)}.items(): q = [run(**k, seed=s) for s in range(3)]; R[n] = np.mean(q, 0).tolist() + [float(np.ptp([a[1] for a in q]))]
    if R: fig, ax = plt.subplots(figsize=(6.6, 3.9)); nm = list(R)[::-1]; v = [100 * R[q][1] for q in nm]; ax.barh(nm, v, color=[O if q.startswith("4") else B for q in nm], height=.66); ax.set(xlim=(70, 90), xlabel="Accuracy on unseen images (%), axis starts at 70"); ax.grid(axis="y", visible=False); [ax.text(a + .2, i, f"{a:.1f}", va="center") for i, a in enumerate(v)]; save(fig, "regular"); record("regular", res=R)
    sys.argv[1] == 'reg' and sys.exit()
    # double descent: random ReLU features + least squares
    rng = np.random.default_rng(0); x = X[:400].view(400, -1).numpy(); z = T[:2000].view(2000, -1).numpy(); lab = np.eye(10)[y[:400]]; lab[:80] = np.eye(10)[rng.integers(0, 10, 80)]; ws = [20, 50, 100, 200, 300, 360, 400, 440, 500, 700, 1200, 2500, 6000]; E = []
    for w in ws:
        e = []
        for s in range(4): W = np.random.default_rng(s).normal(size=(784, w)) / 28; f = lambda a: np.maximum(a @ W, 0); c = np.linalg.pinv(f(x), rcond=1e-10) @ lab; e.append(((f(z) @ c).argmax(1) != t[:2000].numpy()).mean())
        E.append(100 * float(np.mean(e)))
    fig, ax = plt.subplots(); ax.plot(ws, E, color=B, marker="o", ms=5); ax.axvline(400, color=MUTE, ls="--", lw=1.2); ax.text(360, max(E) - 6, "as many features\nas examples", fontsize=10, ha="right"); ax.set(xscale="log", xlabel="Number of random features", ylabel="Error on unseen images (%)"); ax.set_xticks([20, 100, 400, 1200, 6000], ["20", "100", "400", "1,200", "6,000"]); ax.minorticks_off(); save(fig, "double"); record("double", dd=dict(zip(map(str, ws), E)))
