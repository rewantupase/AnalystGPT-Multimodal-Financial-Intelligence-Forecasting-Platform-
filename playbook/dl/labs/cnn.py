"""Convolution by hand; MLP versus CNN; what filters do; shifting the picture."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from sklearn.datasets import load_sample_image
from data import fashion
from plot import *
torch.manual_seed(0); torch.set_num_threads(4)
# region conv
def conv2d(image, kernel):
    """Slide a small window over the image. Multiply, add, move on."""
    H, W = image.shape; k = len(kernel)
    out = np.zeros((H - k + 1, W - k + 1))
    for i in range(out.shape[0]):
        for j in range(out.shape[1]):
            out[i, j] = (image[i:i+k, j:j+k] * kernel).sum()
    return out
# endregion
# region net
cnn = lambda: nn.Sequential(
    nn.Conv2d(1, 16, 3, padding=1), nn.BatchNorm2d(16), nn.ReLU(), nn.MaxPool2d(2),    # 28 -> 14
    nn.Conv2d(16, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2),   # 14 -> 7
    nn.Conv2d(32, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(),
    nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(64, 10))                          # 7x7 -> 1
# endregion
if __name__ == "__main__":
    import matplotlib.image as mi
    r = np.random.default_rng(0); a, k = r.normal(size=(9, 9)), r.normal(size=(3, 3)); assert np.allclose(conv2d(a, k), F.conv2d(torch.tensor(a)[None, None], torch.tensor(k)[None, None])[0, 0].numpy())
    im = load_sample_image("china.jpg")[60:340:2, 120:400:2].mean(2) / 255; ks = [np.ones((5, 5)) / 25, np.array([[1, 0, -1], [2, 0, -2], [1, 0, -1]]), np.array([[1, 2, 1], [0, 0, 0], [-1, -2, -1]])]
    o = [im[2:-2, 2:-2], conv2d(im, ks[0])] + [np.clip(np.abs(conv2d(im, q)) * .6, 0, 1)[1:-1, 1:-1] for q in ks[1:]]; mi.imsave(OUT / "filters.jpg", np.repeat(np.repeat(np.hstack([np.pad(q, 2, constant_values=1) for q in o]), 3, 0), 3, 1), cmap="gray", vmin=0, vmax=1, pil_kwargs={"quality": 80})
    X, y, T, t = [torch.tensor(q.copy()) for q in fashion()]; X, T = (X.float()[:, None] / 255 - .286) / .353, (T.float()[:, None] / 255 - .286) / .353; y, t = y.long(), t.long()
    mlp = lambda: nn.Sequential(nn.Flatten(), nn.Linear(784, 128), nn.ReLU(), nn.Linear(128, 10)); R = {}
    for n, f in (("Dense", mlp), ("CNN", cnn)):
        m = f(); ep = 5; s = ep * 468; op = torch.optim.AdamW(m.parameters(), 3e-3, weight_decay=.01); sc = torch.optim.lr_scheduler.OneCycleLR(op, 3e-3, s)
        for i in range(s): k = torch.randint(0, 60000, (128,)); l = F.cross_entropy(m(X[k]), y[k]); op.zero_grad(); l.backward(); op.step(); sc.step()
        m.eval()
        with torch.no_grad(): p = m(T).argmax(1); R[n] = dict(params=sum(q.numel() for q in m.parameters()), acc=float((p == t).float().mean()), shift={d: float((m(torch.roll(T, (d, d), (2, 3))).argmax(1) == t).float().mean()) for d in (0, 1, 2, 3, 4)})
    names = "T-shirt Trouser Pullover Dress Coat Sandal Shirt Sneaker Bag Boot".split(); C = torch.zeros(10, 10).index_put_((t, p), torch.ones(len(t)), accumulate=True).numpy() / 10
    fig, ax = plt.subplots(figsize=(6.2, 5.4)); ax.imshow(C, cmap=matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#ffffff00", B]), vmin=0, vmax=100); ax.grid(False); ax.set_xticks(range(10), names, rotation=45, ha="right", fontsize=10); ax.set_yticks(range(10), names, fontsize=10); ax.set(xlabel="Model said", ylabel="Truth"); [ax.text(j, i, f"{C[i,j]:.0f}", ha="center", va="center", fontsize=9) for i in range(10) for j in range(10) if C[i, j] >= 1]; save(fig, "confusion")
    fig, ax = plt.subplots()
    for (n, v), c in zip(R.items(), (O, B)): z = [100 * q for q in v["shift"].values()]; ax.plot(range(5), z, color=c, marker="o"); ax.text(4, z[-1] + 3, n, ha="right")
    ax.set(xlabel="Pixels the picture is moved", ylabel="Accuracy (%)", ylim=(0, 100), xticks=range(5)); save(fig, "shift"); g = T[:40, 0].numpy().reshape(4, 10, 28, 28); mi.imsave(OUT / "fashion.jpg", np.repeat(np.repeat(np.vstack([np.hstack(q) for q in g]), 4, 0), 4, 1), cmap="gray_r", pil_kwargs={"quality": 78}); record("cnn", **R)
