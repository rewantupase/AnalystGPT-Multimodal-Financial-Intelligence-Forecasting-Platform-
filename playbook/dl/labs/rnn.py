"""An LSTM cell by hand, and how far back plain RNNs, LSTMs and attention can remember."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from plot import *
torch.set_num_threads(2)
# region lstm
def lstm_step(x, h, c, W, b):
    """One time step. h is the output, c is the long-term notebook."""
    f, i, o, new = (torch.cat([x, h], -1) @ W + b).chunk(4, -1)
    c = f.sigmoid() * c + i.sigmoid() * new.tanh()      # forget some, write some
    h = o.sigmoid() * c.tanh()                          # show some
    return h, c
# endregion
class M(nn.Module):
    def __init__(s, kind, d=48):
        super().__init__(); s.e = nn.Embedding(10, d); s.k = kind; s.o = nn.Linear(d, 8)
        if kind == "attention": s.q = nn.Linear(d, d); s.p = nn.Embedding(200, d); s.v = nn.Linear(d, d); s.kk = nn.Linear(d, d)
        else: s.r = (nn.RNN if kind == "RNN" else nn.LSTM)(d, d, batch_first=True)
    def forward(s, x):
        e = s.e(x)
        if s.k != "attention": return s.o(s.r(e)[0][:, -1])
        h = e + s.p(torch.arange(x.shape[1])); return s.o(F.scaled_dot_product_attention(s.q(h[:, -1:]), s.kk(h), s.v(h))[:, 0])
if __name__ == "__main__":
    torch.manual_seed(0); ref = nn.LSTMCell(5, 7); x, h, c = torch.randn(3, 5), torch.randn(3, 7), torch.randn(3, 7)
    i = torch.cat([ref.weight_ih, ref.weight_hh], 1).chunk(4); bb = (ref.bias_ih + ref.bias_hh).chunk(4); W = torch.cat([i[1], i[0], i[3], i[2]]).T; b = torch.cat([bb[1], bb[0], bb[3], bb[2]]); assert torch.allclose(lstm_step(x, h, c, W, b)[0], ref(x, (h, c))[0], atol=1e-6)
    gaps = [5, 10, 20, 40, 80, 150]; R = {}
    for k in ("RNN", "LSTM", "attention"):
        R[k] = []
        for g in gaps:
            a = []
            for sd in range(2):
                torch.manual_seed(sd); m = M(k); o = torch.optim.Adam(m.parameters(), 3e-3)
                def batch(n): x = torch.full((n, g + 2), 8); x[:, 1:-1] = torch.randint(0, 8, (n, g)); y = torch.randint(0, 8, (n,)); x[:, 0] = y; x[:, -1] = 9; return x, y
                for s in range(500): x, y = batch(64); l = F.cross_entropy(m(x), y); o.zero_grad(); l.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1); o.step()
                with torch.no_grad(): x, y = batch(1000); a.append(float((m(x).argmax(1) == y).float().mean()))
            R[k].append(float(np.mean(a)))
    fig, ax = plt.subplots()
    for (k, v), c in zip(R.items(), (O, A, B)): ax.plot(range(6), [100 * q for q in v], color=c, marker="o", label=k)
    ax.axhline(12.5, color=MUTE, ls="--", lw=1.2); ax.text(0, 15, "guessing", fontsize=10); ax.set_xticks(range(6), gaps); ax.set(xlabel="Steps to remember across", ylabel="Accuracy (%)", ylim=(0, 105)); ax.legend(frameon=False, loc="upper right", bbox_to_anchor=(1, .9)); save(fig, "memory"); record("rnn", gaps=gaps, acc=R)
