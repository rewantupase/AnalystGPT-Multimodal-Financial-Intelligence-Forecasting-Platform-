"""What happens to signals in a 30-layer network: initialisation, activations, depth, normalisation."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from data import fashion
from plot import *
torch.manual_seed(0); torch.set_num_threads(2)
# region signal
def signal(activation, gain, depth=30, width=256):
    """Push random data through a deep network. Return the spread at each layer."""
    x, spread = torch.randn(512, width), []
    for _ in range(depth):
        W = torch.randn(width, width) * gain / width**0.5
        x = activation(x @ W); spread.append(x.std().item())
    return spread
# endregion
class Net(nn.Module):
    def __init__(s, depth, norm, skip, w=96):
        super().__init__(); s.i = nn.Linear(784, w); s.l = nn.ModuleList(nn.Linear(w, w) for _ in range(depth)); s.n = nn.ModuleList(nn.LayerNorm(w) if norm else nn.Identity() for _ in range(depth)); s.o = nn.Linear(w, 10); s.skip = skip
    def forward(s, x):
        x = s.i(x)
        for l, n in zip(s.l, s.n): h = F.relu(l(n(x))); x = x + h if s.skip else h
        return s.o(x)
if __name__ == "__main__":
    fig, ax = plt.subplots(); sg = {}
    for n, f, g, c in (("ReLU, weights too big", F.relu, 1.8, O), ("ReLU, He init", F.relu, 2**.5, B), ("ReLU, weights too small", F.relu, 1., A)): s = signal(f, g); sg[n] = [s[0], s[-1]]; ax.plot(range(1, 31), s, color=c); ax.text(*{1.8: (4, 300), 2**.5: (11, 1.7), 1.: (2, 1e-3)}[g], n)
    ax.set(yscale="log", xlabel="Layer", ylabel="Spread of the values"); save(fig, "signal")
    X, y, T, t = [torch.tensor(a.copy()) for a in fashion()]; X, T = (X.float().view(-1, 784) / 255 - .286) / .353, (T.float().view(-1, 784) / 255 - .286) / .353; y, t = y.long(), t.long(); R = {}
    for nme, nm, sk in (("plain", 0, 0), ("norm", 1, 0), ("skip + norm", 1, 1)):
        R[nme] = {}
        for d in (2, 8, 20, 40):
            torch.manual_seed(1); m = Net(d, nm, sk); o = torch.optim.Adam(m.parameters(), 1e-3)
            for i in range(600): k = torch.randint(0, 60000, (128,)); l = F.cross_entropy(m(X[k]), y[k]); o.zero_grad(); l.backward(); o.step()
            with torch.no_grad(): R[nme][d] = float((m(T).argmax(1) == t).float().mean())
    fig, ax = plt.subplots()
    for (n, r), c in zip(R.items(), (O, A, B)): ax.plot(range(4), [100 * v for v in r.values()], color=c, marker="o", label=n)
    ax.set_xticks(range(4), [2, 8, 20, 40]); ax.set(xlabel="Hidden layers", ylabel="Accuracy after 600 steps (%)", ylim=(0, 95)); ax.legend(frameon=False, loc="lower left"); save(fig, "depthnet"); record("init", signal=sg, depth=R)
