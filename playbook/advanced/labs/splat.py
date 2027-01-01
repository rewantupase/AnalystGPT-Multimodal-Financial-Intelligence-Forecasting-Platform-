"""Paint a photo with a few thousand soft blobs, learned by gradient descent."""
import numpy as np, torch, matplotlib.image as mi
from sklearn.datasets import load_sample_image
from plot import *
torch.manual_seed(0); torch.set_num_threads(3)
# region splat
def render(pos, size, angle, colour, H, W, reach=3.0, cell=9):
    """Each blob is a stretched, turned bell curve. Every pixel is a weighted mix of nearby blobs."""
    r = torch.arange(-cell, cell + 1)
    dy, dx = torch.meshgrid(r, r, indexing="ij"); d = torch.stack([dx, dy], -1).view(1, -1, 2)
    centre = pos.detach().round(); pixel = (centre[:, None] + d)                   # a small patch per blob
    off = pixel - pos[:, None]
    c, s = angle.cos()[:, None], angle.sin()[:, None]
    u = (off[..., 0] * c + off[..., 1] * s) / size[:, :1]; v = (off[..., 1] * c - off[..., 0] * s) / size[:, 1:]
    w = torch.exp(-.5 * (u**2 + v**2))
    inside = (pixel[..., 0] >= 0) & (pixel[..., 0] < W) & (pixel[..., 1] >= 0) & (pixel[..., 1] < H)
    i = (pixel[..., 1] * W + pixel[..., 0]).long()[inside]; w = w[inside]
    col = colour[:, None].expand(-1, d.shape[1], -1)[inside]
    num = torch.zeros(H * W, 3).index_add(0, i, w[:, None] * col); den = torch.full((H * W,), 1e-3).index_add(0, i, w)
    return (num / den[:, None]).view(H, W, 3)
# endregion
if __name__ == "__main__":
    im = torch.tensor(load_sample_image("flower.jpg")[30:410:2, 120:620:2].copy()).float() / 255; H, W, _ = im.shape; out, R = [im], {}
    for n in (300, 2500):
        pos = torch.rand(n, 2) * torch.tensor([W - 1., H - 1.]); k = pos.round().long(); s0 = np.sqrt(H * W / n) * .6; P = [pos.requires_grad_(), torch.full((n, 2), float(np.log(s0))).requires_grad_(), torch.zeros(n).requires_grad_(), im[k[:, 1], k[:, 0]].clone().requires_grad_()]; o = torch.optim.Adam([dict(params=[p], lr=l) for p, l in zip(P, (.25, .03, .05, .01))]); cell = int(min(3 * s0 + 2, 16)); N = 160 if n > 1000 else 250
        for i in range(N):
            x = render(P[0], P[1].exp().clamp(.4, cell / 2), P[2], P[3], H, W, cell=cell); l = ((x - im) ** 2).mean(); o.zero_grad(); l.backward(); o.step()
        out.append(x.detach().clamp(0, 1)); R[n] = float(-10 * np.log10(l.item()))
    g = np.hstack([np.pad(a.numpy(), ((0, 0), (0, 6), (0, 0)), constant_values=1) for a in out])[:, :-6]; mi.imsave(OUT / "splat.jpg", np.repeat(np.repeat(g, 2, 0), 2, 1).clip(0, 1), pil_kwargs={"quality": 80}); record("splat", psnr=R, pixels=H * W, numbers={n: n * 8 for n in R})
