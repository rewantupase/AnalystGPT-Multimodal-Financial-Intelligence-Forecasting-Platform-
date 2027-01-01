"""Changes you cannot see that fool a network, and training against them. Plus a text watermark."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F, matplotlib.image as mi
from data import mnist
from plot import *
torch.set_num_threads(3)
# region fgsm
def attack(model, x, y, size, steps=8):
    """Climb the loss by changing the picture, never by more than `size` per pixel."""
    start = x; x = x + torch.empty_like(x).uniform_(-size, size)
    for _ in range(steps):
        x = x.detach().requires_grad_()
        g, = torch.autograd.grad(F.cross_entropy(model(x), y), x)
        x = start + (x + size / 3 * g.sign() - start).clamp(-size, size)
        x = x.clamp(0, 1)
    return x.detach()
# endregion
# region mark
def watermark_score(tokens, vocab, share=0.5, key=7):
    """A secret rule marks half of all words 'green', based on the word before. Count the greens."""
    green = lambda before, w: np.random.default_rng((key, before, w)).random() < share
    hits = sum(green(a, b) for a, b in zip(tokens, tokens[1:])); n = len(tokens) - 1
    return (hits - share * n) / np.sqrt(n * share * (1 - share))          # above 4 is hard to explain by luck
# endregion
if __name__ == "__main__":
    X, y, T, t = [torch.tensor(a) for a in mnist()]; X, T = X.float().view(-1, 784) / 255, T.float().view(-1, 784) / 255; y, t = y.long(), t.long(); R, M = {}, {}
    for n in ("ordinary", "trained on attacks"):
        torch.manual_seed(0); m = nn.Sequential(nn.Linear(784, 256), nn.ReLU(), nn.Linear(256, 256), nn.ReLU(), nn.Linear(256, 10)); o = torch.optim.Adam(m.parameters(), 1e-3)
        for i in range(2500): k = torch.randint(0, 60000, (128,)); x = X[k]; x = attack(m, x, y[k], .1, 4) if n != "ordinary" else x; l = F.cross_entropy(m(x), y[k]); o.zero_grad(); l.backward(); o.step()
        M[n] = m; R[n] = {e: float((m(attack(m, T[:3000], t[:3000], e) if e else T[:3000]).argmax(1) == t[:3000]).float().mean()) for e in (0, .02, .05, .1, .15)}
    fig, ax = plt.subplots()
    for (n, r), c in zip(R.items(), (O, B)): ax.plot(list(r), [100 * v for v in r.values()], color=c, marker="o", label=n)
    ax.set(xlabel="Largest change to any pixel (0 to 1)", ylabel="Accuracy (%)", ylim=(0, 102)); ax.legend(frameon=False, loc="lower left"); save(fig, "attack"); m = M["ordinary"]; x = T[:12]; z = attack(m, x, t[:12], .1); p = m(z).argmax(1).tolist(); g = lambda q: np.hstack([np.pad(1 - a.reshape(28, 28), 2, constant_values=1) for a in q.numpy()]); mi.imsave(OUT / "attack.jpg", np.repeat(np.repeat(np.vstack([g(x), g(z)]), 3, 0), 3, 1), cmap="gray", vmin=0, vmax=1, pil_kwargs={"quality": 82})
    rng = np.random.default_rng(0); V = 2000; gr = lambda a, b: np.random.default_rng((7, a, b)).random() < .5
    def write(n, mark):
        s = [1]
        for _ in range(n): c = rng.integers(0, V, 2); s.append(int(next((q for q in c if gr(s[-1], int(q))), c[0]) if mark else c[0]))
        return s
    W = {n: [float(np.mean([watermark_score(write(n, k), V) for _ in range(20)])) for k in (False, True)] for n in (25, 100, 400)}; w = write(400, True); e = [int(rng.integers(0, V)) if rng.random() < .4 else q for q in w]; record("attack", acc=R, truth=t[:12].tolist(), said=p, mark=W, edited=float(watermark_score(e, V)))
