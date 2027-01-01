"""A two-layer neural network with hand-written backprop, in NumPy."""
import numpy as np
from sklearn.datasets import make_moons
from plot import *
# region net
def forward(p, X):
    z1 = X @ p["W1"] + p["b1"]              # (n, hidden)
    h  = np.maximum(0, z1)                  # ReLU
    logit = h @ p["W2"] + p["b2"]           # (n, 1)
    return z1, h, 1 / (1 + np.exp(-logit))  # sigmoid -> probability

def loss_and_grads(p, X, y):
    n = len(X)
    z1, h, prob = forward(p, X)
    loss = -np.mean(y * np.log(prob + 1e-12) + (1 - y) * np.log(1 - prob + 1e-12))
    d_logit = (prob - y) / n                # the famous one: prediction minus truth
    d_h = d_logit @ p["W2"].T               # send blame back through W2
    d_z1 = d_h * (z1 > 0)                   # ReLU passes blame only where it was on
    return loss, {"W2": h.T @ d_logit, "b2": d_logit.sum(0),
                  "W1": X.T @ d_z1,    "b1": d_z1.sum(0)}
# endregion
def main():
    rng = np.random.default_rng(0)
    X, y = make_moons(400, noise=.22, random_state=0); y = y[:, None]
    p = {"W1": rng.normal(0, 1, (2, 32)), "b1": np.zeros(32), "W2": rng.normal(0, .2, (32, 1)), "b2": np.zeros(1)}
    # region check
    # Gradient check: nudge one weight, measure the loss change, compare with backprop.
    _, g = loss_and_grads(p, X, y)
    eps, w = 1e-5, p["W1"]
    w[0, 3] += eps;     up   = loss_and_grads(p, X, y)[0]
    w[0, 3] -= 2 * eps; down = loss_and_grads(p, X, y)[0]
    w[0, 3] += eps
    numeric = (up - down) / (2 * eps)
    assert abs(numeric - g["W1"][0, 3]) < 1e-6
    # endregion
    snaps, hist = {}, []
    for step in range(3001):
        l, g = loss_and_grads(p, X, y); hist.append(l)
        if step in (0, 100, 3000): snaps[step] = {k: v.copy() for k, v in p.items()}
        for k in p: p[k] = p[k] - 0.5 * g[k]
    xx, yy = np.meshgrid(np.linspace(-1.8, 2.8, 120), np.linspace(-1.4, 1.9, 90)); G = np.c_[xx.ravel(), yy.ravel()]
    fig, ax = plt.subplots(1, 3, figsize=(8, 3))
    from matplotlib.colors import LinearSegmentedColormap as L
    cm = L.from_list("d", [B, "#c8c8c8", O])
    for a, (s, q) in zip(ax, snaps.items()):
        a.imshow(forward(q, G)[2].reshape(xx.shape), origin="lower", extent=(-1.8, 2.8, -1.4, 1.9), cmap=cm, alpha=.45, vmin=0, vmax=1, aspect="auto")
        m = y[:, 0] == 0
        a.scatter(*X[m].T, s=7, color=B); a.scatter(*X[~m].T, s=7, color=O, marker="^"); a.grid(False); a.set_xticks([]); a.set_yticks([])
        a.set_title(f"Step {s:,}: loss {hist[s]:.2f}", fontsize=12)
    save(fig, "moons")
    acc = ((forward(p, X)[2] > .5) == y).mean()
    record("backprop", first=hist[0], last=hist[-1], acc=float(acc), numeric=float(numeric))
    # learning rates on an ill-conditioned bowl
    fig, ax = plt.subplots()
    for lr, c, t in ((.01, A, "too small (0.01)"), (.15, B, "right (0.15)"), (.202, O, "too big (0.202)")):
        w = np.array([1., 1.]); L_ = []
        for _ in range(40): L_.append(.5 * (w[0]**2 * 10 + w[1]**2)); w = w - lr * np.array([10 * w[0], w[1]])
        ax.plot(L_, color=c); ax.annotate(t, (39, L_[-1]), xytext=(5, 0), textcoords="offset points", va="center")
    ax.set(yscale="log", xlabel="Step", ylabel="Loss (log scale)", xlim=(0, 53)); save(fig, "lr")
if __name__ == "__main__": main()
