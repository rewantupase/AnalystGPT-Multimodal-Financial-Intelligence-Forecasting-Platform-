"""A VAE, a GAN and a flow-matching model on the same digits and garments."""
import numpy as np, sys, torch, torch.nn as nn, torch.nn.functional as F, matplotlib.image as mi
from data import mnist
from unet import UNet
from plot import *
torch.set_num_threads(2)
mlp = lambda *d, last=None: nn.Sequential(*[m for i in range(len(d) - 1) for m in ((nn.Linear(d[i], d[i+1]), nn.SiLU()) if i < len(d) - 2 else (nn.Linear(d[i], d[i+1]),))], *( [last] if last else []))
# region vae
class VAE(nn.Module):
    def __init__(self, z=16):
        super().__init__()
        self.enc, self.dec = mlp(784, 400, 200, 2 * z), mlp(z, 200, 400, 784)

    def loss(self, x):                                     # x: pixels in [0, 1]
        mean, logvar = self.enc(x).chunk(2, -1)
        z = mean + torch.randn_like(mean) * (logvar / 2).exp()         # the reparameterisation trick
        rebuild = F.binary_cross_entropy_with_logits(self.dec(z), x, reduction="none").sum(1)
        kl = -0.5 * (1 + logvar - mean**2 - logvar.exp()).sum(1)       # stay close to a standard normal
        return (rebuild + kl).mean(), rebuild.mean(), kl.mean()
# endregion
# region gan
def gan_step(G, D, opt_g, opt_d, real):
    fake = G(torch.randn(len(real), 32))
    # 1. The detective: real should score high, fake low
    loss_d = F.softplus(-D(real)).mean() + F.softplus(D(fake.detach())).mean()
    opt_d.zero_grad(); loss_d.backward(); opt_d.step()
    # 2. The forger: make the detective say "real"
    loss_g = F.softplus(-D(fake)).mean()
    opt_g.zero_grad(); loss_g.backward(); opt_g.step()
    return loss_d.item(), loss_g.item()
# endregion
# region flow
def flow_loss(net, x1):
    """Draw a straight line from noise to data, and learn to point along it."""
    x0 = torch.randn_like(x1); t = torch.rand(len(x1), 1)
    xt = (1 - t) * x0 + t * x1
    return F.mse_loss(net(xt, t), x1 - x0)

@torch.no_grad()
def flow_sample(net, n, steps=50):
    x = torch.randn(n, 784)
    for i in range(steps):
        t = torch.full((n, 1), i / steps)
        x = x + net(x, t) / steps                          # walk along the arrows
    return x
# endregion
if __name__ == "__main__":
    w = sys.argv[1]; torch.manual_seed(0); a, l, b, m = mnist(); X = torch.tensor(a).float().view(-1, 784) / 255; grid = lambda x: np.vstack([np.hstack([np.pad(1 - i.reshape(28, 28), 1, constant_values=1) for i in r]) for r in np.clip(x.numpy(), 0, 1).reshape(-1, 12, 784)]); pic = lambda n, g: mi.imsave(OUT / n, np.repeat(np.repeat(g, 3, 0), 3, 1), cmap="gray", vmin=0, vmax=1, pil_kwargs={"quality": 78}); B_ = lambda n=128: X[torch.randint(0, 60000, (n,))]
    def judge(x):                                          # independent classifier: confidence and variety
        torch.manual_seed(9); c = mlp(784, 200, 10); o = torch.optim.Adam(c.parameters(), 1e-3); y = torch.tensor(l).long()
        for i in range(1500): k = torch.randint(0, 60000, (128,)); q = F.cross_entropy(c(X[k]), y[k]); o.zero_grad(); q.backward(); o.step()
        with torch.no_grad(): p = c(x.clamp(0, 1)).softmax(1); return dict(confident=float((p.max(1)[0] > .9).float().mean()), share=(torch.bincount(p.argmax(1), minlength=10) / len(x)).tolist())
    if w == "vae":
        v = VAE(); o = torch.optim.Adam(v.parameters(), 1e-3)
        for i in range(6000): q, r, k = v.loss(B_()); o.zero_grad(); q.backward(); o.step()
        with torch.no_grad():
            s = v.dec(torch.randn(1000, 16)).sigmoid(); z = v.enc(X[[1, 3]]).chunk(2, -1)[0]; T = torch.linspace(0, 1, 12)[:, None]; pic("vae.jpg", np.vstack([grid(s[:24]), np.ones((8, 360)), grid(v.dec(z[0] * (1 - T) + z[1] * T).sigmoid())]))
        record("vae", real=judge(torch.tensor(b).float().view(-1, 784)[:5000] / 255)["confident"], rebuild=r.item(), kl=k.item(), **judge(s))
    if w == "gan":
        G, D = mlp(32, 256, 512, 784, last=nn.Tanh()), nn.Sequential(nn.Linear(784, 512), nn.LeakyReLU(.2), nn.Dropout(.3), nn.Linear(512, 256), nn.LeakyReLU(.2), nn.Dropout(.3), nn.Linear(256, 1)); g, d = [torch.optim.Adam(n.parameters(), 2e-4, betas=(.5, .999)) for n in (G, D)]; L = []
        for i in range(8000): L.append(gan_step(G, D, g, d, B_() * 2 - 1))
        with torch.no_grad(): s = G(torch.randn(1000, 32)) / 2 + .5
        pic("gan.jpg", grid(s[:24])); c = np.convolve; L = np.array(L); fig, ax = plt.subplots(); [ax.plot(c(L[:, j], np.ones(100) / 100, "valid"), color=q) for j, q in ((0, O), (1, B))]; ax.text(4200, 2.35, "forger"); ax.text(4200, .42, "detective"); ax.set(xlabel="Step", ylabel="Loss"); save(fig, "ganloss"); record("gan", **judge(s))
    if w == "flow":
        torch.set_num_threads(4); N = UNet(); o = torch.optim.AdamW(N.parameters(), 1e-3); n = 4000; sc = torch.optim.lr_scheduler.OneCycleLR(o, 3e-3, n); E = {k: p.clone() for k, p in N.state_dict().items()}
        for i in range(n):
            q = flow_loss(N, B_(128) * 2 - 1); o.zero_grad(); q.backward(); o.step(); sc.step()
            if i > 1000: [E[k].lerp_(p, .002) for k, p in N.state_dict().items()]
            else: E = {k: p.clone() for k, p in N.state_dict().items()}
        N.load_state_dict(E); s = flow_sample(N, 1000) / 2 + .5; pic("flow.jpg", grid(s[:24])); r = {}
        for st in (1, 2, 5, 20, 50): torch.manual_seed(1); r[st] = judge(flow_sample(N, 1000, st) / 2 + .5)["confident"]
        record("flow", steps=r, **judge(s))
