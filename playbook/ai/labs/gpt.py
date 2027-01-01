"""A complete GPT: RoPE, causal multi-head attention, KV cache, trained on Shakespeare, then quantised."""
import math, sys, time, torch, torch.nn as nn, torch.nn.functional as F
from plot import *
torch.manual_seed(0); torch.set_num_threads(4)
# region attention
def rope(x, pos):
    """Rotate each pair of channels by an angle proportional to position."""
    half = x.size(-1) // 2
    freq = 10_000 ** (-torch.arange(half) / half)
    ang = pos[:, None] * freq                          # (time, half)
    a, b = x[..., :half], x[..., half:]
    return torch.cat([a * ang.cos() - b * ang.sin(), a * ang.sin() + b * ang.cos()], -1)

class Attention(nn.Module):
    def __init__(self, d, heads):
        super().__init__()
        self.h = heads
        self.qkv, self.out = nn.Linear(d, 3 * d, bias=False), nn.Linear(d, d, bias=False)

    def forward(self, x, cache=None):
        B, T, D = x.shape
        q, k, v = (t.view(B, T, self.h, -1).transpose(1, 2) for t in self.qkv(x).chunk(3, -1))
        past = cache[0].size(2) if cache else 0
        pos = torch.arange(past, past + T)
        q, k = rope(q, pos), rope(k, pos)
        if cache:                                      # reuse keys/values of old tokens
            k, v = torch.cat([cache[0], k], 2), torch.cat([cache[1], v], 2)
        score = q @ k.transpose(-2, -1) / math.sqrt(q.size(-1))
        future = torch.ones(T, past + T, dtype=torch.bool).triu(past + 1)
        self.w = score.masked_fill(future, -math.inf).softmax(-1)   # who looks at whom
        return self.out((self.w @ v).transpose(1, 2).reshape(B, T, D)), (k, v)
# endregion
# region block
class Block(nn.Module):
    def __init__(self, d, heads):
        super().__init__()
        self.n1, self.n2, self.att = nn.LayerNorm(d), nn.LayerNorm(d), Attention(d, heads)
        self.mlp = nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(), nn.Linear(4 * d, d))

    def forward(self, x, cache=None):
        a, cache = self.att(self.n1(x), cache)
        x = x + a                                      # tokens talk to each other
        return x + self.mlp(self.n2(x)), cache         # each token thinks alone

class GPT(nn.Module):
    def __init__(self, vocab, d=128, heads=4, layers=4):
        super().__init__()
        self.emb, self.norm = nn.Embedding(vocab, d), nn.LayerNorm(d)
        self.blocks = nn.ModuleList(Block(d, heads) for _ in range(layers))
        self.head = nn.Linear(d, vocab, bias=False)

    def forward(self, ids, caches=None):
        x, new = self.emb(ids), []
        for i, b in enumerate(self.blocks):
            x, c = b(x, caches[i] if caches else None); new.append(c)
        return self.head(self.norm(x)), new
# endregion
# region generate
@torch.no_grad()
def generate(m, ids, n, temperature=0.8, use_cache=True):
    caches, inp = None, ids
    for _ in range(n):
        logits, caches = m(inp, caches if use_cache else None)
        p = (logits[:, -1] / temperature).softmax(-1)
        nxt = torch.multinomial(p, 1)
        ids = torch.cat([ids, nxt], 1)
        inp = nxt if use_cache else ids                # cached: feed ONE new token
    return ids
# endregion
def main(path, steps=900):
    text = open(path).read(); chars = sorted(set(text)); st = {c: i for i, c in enumerate(chars)}
    enc = lambda s: torch.tensor([[st[c] for c in s]]); dec = lambda t: "".join(chars[i] for i in t)
    data = enc(text)[0]; n = int(.9 * len(data)); tr, va = data[:n], data[n:]
    m = GPT(len(chars)); opt = torch.optim.AdamW(m.parameters(), 2e-3, weight_decay=.05)
    def batch(d, bs=32, T=96):
        i = torch.randint(len(d) - T - 1, (bs,)); return torch.stack([d[j:j+T] for j in i]), torch.stack([d[j+1:j+T+1] for j in i])
    vb = [batch(va) for _ in range(12)]
    @torch.no_grad()
    def val(m): return sum(F.cross_entropy(m(x)[0].flatten(0, 1), y.flatten()).item() for x, y in vb) / len(vb)
    hist, samples = [], {}; t0 = time.time()
    for s in range(steps + 1):
        if s % 50 == 0: hist.append((s, val(m)))
        if s in (0, 100, steps):
            torch.manual_seed(4); samples[s] = dec(generate(m, enc("ROMEO:"), 110)[0].tolist())
        for g in opt.param_groups: g["lr"] = 2e-3 * min(1, (s + 1) / 50) * (.5 * (1 + math.cos(math.pi * s / steps)) * .95 + .05)
        # region step
        x, y = batch(tr)                               # y is x shifted left by one
        loss = F.cross_entropy(m(x)[0].flatten(0, 1), y.flatten())
        opt.zero_grad(); loss.backward()
        nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        opt.step()
        # endregion
    train_s = time.time() - t0
    fig, ax = plt.subplots(); X, Y = zip(*hist); ax.plot(X, Y, color=B); ax.axhline(math.log(len(chars)), color=MUTE, ls="--", lw=1.2)
    ax.text(steps, math.log(len(chars)) - .06, f"pure guessing: ln({len(chars)}) = {math.log(len(chars)):.2f}", ha="right", va="top")
    ax.annotate(f"{Y[-1]:.2f}", (X[-1], Y[-1]), xytext=(0, 10), textcoords="offset points", ha="right"); ax.set(xlabel="Training step", ylabel="Validation loss (nats per character)", ylim=(1, 4.6)); save(fig, "gpt_loss")
    # cache must not change the answer
    p = enc(text[:64]); full = m(p)[0]; _, c = m(p[:, :40]); part = m(p[:, 40:], c)[0]
    assert torch.allclose(full[:, 40:], part, atol=1e-4)
    times = {}
    for L in (50, 100, 200, 400):
        for uc in (True, False):
            t = time.time(); generate(m, enc("ROMEO:"), L, use_cache=uc); times[(L, uc)] = time.time() - t
    fig, ax = plt.subplots(); Ls = (50, 100, 200, 400)
    for uc, c, l in ((False, O, "no cache"), (True, B, "KV cache")):
        v = [times[(L, uc)] for L in Ls]; ax.plot(Ls, v, color=c, marker="o"); ax.annotate(f"{l}: {v[-1]:.1f} s", (400, v[-1]), xytext=(-8, 8), textcoords="offset points", ha="right")
    ax.set(xlabel="Tokens generated", ylabel="Seconds (4 CPU threads)"); save(fig, "kvcache")
    s = "First Citizen:"; m(enc(s)); W = m.blocks[1].att.w[0]
    fig, ax = plt.subplots(1, 2, figsize=(7.4, 3.9))
    for a, h in zip(ax, (0, 1)):
        a.imshow(W[h].detach(), cmap=matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#257de008", B]), vmin=0, vmax=.6); a.grid(False)
        a.set_xticks(range(len(s)), [("␣" if c == " " else c) for c in s], fontsize=10); a.set_yticks(range(len(s)), [("␣" if c == " " else c) for c in s], fontsize=10)
        a.set_title(f"Head {h + 1}", fontsize=12); a.set_xlabel("looks at"); 
    ax[0].set_ylabel("token being processed"); save(fig, "attnmap")
    # region quant
    def fake_quant(w, bits):
        """Round each row to 2^bits levels, the way int8/int4 weights are stored."""
        top = 2 ** (bits - 1) - 1
        scale = w.abs().amax(1, keepdim=True) / top    # one scale per output channel
        return (w / scale).round().clamp(-top, top) * scale
    # endregion
    keep = {k: v.clone() for k, v in m.state_dict().items()}; q = {"32": val(m)}
    for b in (8, 6, 5, 4, 3, 2):
        m.load_state_dict({k: fake_quant(v, b) if v.dim() == 2 and "emb" not in k else v for k, v in keep.items()}); q[str(b)] = val(m)
    m.load_state_dict(keep)
    fig, ax = plt.subplots(); ax.bar(list(q), q.values(), color=[B if v < q["32"] + .05 else O for v in q.values()], width=.62); ax.grid(axis="x", visible=False)
    for i, v in enumerate(q.values()): ax.text(i, v + .05, f"{v:.2f}", ha="center")
    ax.set(xlabel="Bits per weight", ylabel="Validation loss (lower is better)"); save(fig, "quant")
    record("gpt", params=sum(p.numel() for p in m.parameters()), train_seconds=train_s, hist=hist, samples=samples, kv={f"{k[0]}-{'cache' if k[1] else 'none'}": v for k, v in times.items()}, quant=q)
if __name__ == "__main__": main(sys.argv[1])
