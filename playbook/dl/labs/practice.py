"""The classic PyTorch coding question, gradient accumulation, and five silent bugs with their symptoms."""
import math, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from data import fashion
from plot import *
torch.set_num_threads(2)
# region mha
class MultiHeadAttention(nn.Module):
    def __init__(self, dim, heads):
        super().__init__(); assert dim % heads == 0
        self.h, self.qkv, self.out = heads, nn.Linear(dim, 3 * dim), nn.Linear(dim, dim)

    def forward(self, x, mask=None):                       # mask: True where looking is allowed
        B, T, D = x.shape
        q, k, v = self.qkv(x).view(B, T, 3, self.h, D // self.h).permute(2, 0, 3, 1, 4)
        score = q @ k.transpose(-2, -1) / math.sqrt(D // self.h)          # (B, heads, T, T)
        if mask is not None: score = score.masked_fill(~mask, float("-inf"))
        y = score.softmax(-1) @ v                                         # (B, heads, T, D/heads)
        return self.out(y.transpose(1, 2).reshape(B, T, D))
# endregion
# region vit
class TinyViT(nn.Module):
    """Cut a 28x28 picture into 16 patches and treat them as 16 words."""
    def __init__(self, dim=64, heads=4, layers=3, patch=7):
        super().__init__()
        self.patch = nn.Conv2d(1, dim, patch, stride=patch)               # one vector per patch
        self.pos = nn.Parameter(torch.randn(1, (28 // patch) ** 2, dim) * .02)
        block = lambda: nn.TransformerEncoderLayer(dim, heads, 4 * dim, 0.0, "gelu", batch_first=True, norm_first=True)
        self.blocks = nn.Sequential(*[block() for _ in range(layers)])
        self.head = nn.Sequential(nn.LayerNorm(dim), nn.Linear(dim, 10))

    def forward(self, x):
        x = self.patch(x).flatten(2).transpose(1, 2) + self.pos           # (B, 16, dim)
        return self.head(self.blocks(x).mean(1))
# endregion
if __name__ == "__main__":
    torch.manual_seed(0); m = MultiHeadAttention(32, 4); r = nn.MultiheadAttention(32, 4, batch_first=True); r.load_state_dict({"in_proj_weight": m.qkv.weight, "in_proj_bias": m.qkv.bias, "out_proj.weight": m.out.weight, "out_proj.bias": m.out.bias}); x = torch.randn(2, 7, 32); c = torch.ones(7, 7, dtype=torch.bool).tril(); assert torch.allclose(m(x, c), r(x, x, x, attn_mask=~c)[0], atol=1e-5)
    X, y, T, t = [torch.tensor(a.copy()) for a in fashion()]; X, T = (X.float()[:, None] / 255 - .286) / .353, (T.float()[:, None] / 255 - .286) / .353; y, t = y.long(), t.long()
    # region accum
    net = nn.Linear(784, 10); x, labels = X[:64].flatten(1), y[:64]
    F.cross_entropy(net(x), labels).backward(); full = net.weight.grad.clone(); net.zero_grad()
    for part, lab in zip(x.chunk(4), labels.chunk(4)):
        (F.cross_entropy(net(part), lab) / 4).backward()                  # divide, or the step is 4x too big
    assert torch.allclose(net.weight.grad, full, atol=1e-6)               # same gradient, quarter of the memory
    # endregion
    def run(bug, steps=500):
        torch.manual_seed(0); m = nn.Sequential(nn.Flatten(), nn.Linear(784, 128), nn.BatchNorm1d(128), nn.ReLU(), nn.Dropout(.5), nn.Linear(128, 10)); o = torch.optim.Adam(m.parameters(), 1e-3)
        for i in range(steps):
            k = torch.randint(0, 60000, (128,)); z = m(X[k]); q = y[k]
            if bug == "shuffled labels": q = q[torch.randperm(128)]
            l = F.cross_entropy(z.softmax(1) if bug == "softmax twice" else z, q)
            if bug != "no zero_grad": o.zero_grad()
            l.backward(); o.step()
        m.eval() if bug != "no eval()" else m.train()
        with torch.no_grad(): z = T * .353 + .286 if bug == "test not normalised" else T; a = (m(z).argmax(1) == t).float().mean().item() if bug != "no eval()" else np.mean([(m(q).argmax(1) == w).float().mean().item() for q, w in zip(z.split(8), t.split(8))])
        return [l.item(), float(a)]
    R = {b: run(b) for b in ("none", "softmax twice", "no zero_grad", "no eval()", "test not normalised", "shuffled labels")}
    v = TinyViT(); o = torch.optim.AdamW(v.parameters(), 1e-3, weight_decay=.05); n = 2340; s = torch.optim.lr_scheduler.OneCycleLR(o, 2e-3, n)
    for i in range(n): k = torch.randint(0, 60000, (128,)); l = F.cross_entropy(v(X[k]), y[k]); o.zero_grad(); l.backward(); o.step(); s.step()
    v.eval()
    with torch.no_grad(): a = float((v(T).argmax(1) == t).float().mean())
    record("practice", bugs=R, vit=a, vit_params=sum(p.numel() for p in v.parameters()))
