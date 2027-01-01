"""GRPO teaches a small transformer to add, from right-or-wrong rewards alone. Then: what reward hacking looks like."""
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from plot import *
torch.manual_seed(0); torch.set_num_threads(2)
# Tokens 0-9 digits, 10 '+', 11 '='. Question "ab+cd=", answer: three digits, lowest first.
class LM(nn.Module):
    def __init__(s, d=96): super().__init__(); s.e = nn.Embedding(12, d); s.p = nn.Parameter(torch.randn(9, d) * .02); s.b = nn.TransformerEncoder(nn.TransformerEncoderLayer(d, 4, 4 * d, 0., "gelu", batch_first=True, norm_first=True), 2, enable_nested_tensor=False); s.o = nn.Linear(d, 12)
    def forward(s, x): n = x.shape[1]; return s.o(s.b(s.e(x) + s.p[:n], mask=torch.full((n, n), -1e9).triu(1)))
def ask(n): a, b = torch.randint(0, 100, (2, n)); z = a + b; f = torch.full((n,), 10); return torch.stack([a // 10, a % 10, f, b // 10, b % 10, f + 1], 1), torch.stack([z % 10, z // 10 % 10, z // 100], 1)
@torch.no_grad()
def sample(m, x, greedy=False):
    for _ in range(3): l = m(x)[:, -1]; x = torch.cat([x, l.argmax(-1, keepdim=True) if greedy else torch.multinomial(l.softmax(-1), 1)], 1)
    return x[:, 6:]
logp = lambda m, x, y: m(torch.cat([x, y], 1)[:, :-1])[:, 5:].log_softmax(-1).gather(2, y[..., None])[..., 0]
# region grpo
def grpo_loss(new_logp, old_logp, reward, group=8, clip=0.2):
    """Several answers to each question. Better than your siblings: do more of that."""
    r = reward.view(-1, group)
    advantage = ((r - r.mean(1, keepdim=True)) / (r.std(1, keepdim=True) + 1e-4)).view(-1, 1)
    ratio = (new_logp - old_logp).exp()                       # how much has the policy moved?
    safe = ratio.clamp(1 - clip, 1 + clip)                    # never profit from moving too far
    return -torch.min(ratio * advantage, safe * advantage).mean()
# endregion
if __name__ == "__main__":
    m = LM(); o = torch.optim.AdamW(m.parameters(), 1e-3); test = ask(2000); acc = lambda: float((sample(m, test[0], True) == test[1]).all(1).float().mean())
    i = 0
    while i < 3000:                                           # short supervised start, stopped early on purpose
        x, y = ask(256); l = -logp(m, x, y).mean(); o.zero_grad(); l.backward(); o.step(); i += 1
        if i % 50 == 0 and acc() > .3: break
    sft = acc(); H = [[0, sft]]; o = torch.optim.AdamW(m.parameters(), 3e-4); k8 = float(torch.stack([(sample(m, test[0]) == test[1]).all(1) for _ in range(16)]).any(0).float().mean())
    for s in range(1, 401):
        x, y = ask(64); x, y = x.repeat_interleave(8, 0), y.repeat_interleave(8, 0); z = sample(m, x); r = (z == y).all(1).float(); old = logp(m, x, z).detach()
        for _ in range(3): l = grpo_loss(logp(m, x, z), old, r); o.zero_grad(); l.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1); o.step()
        if s % 20 == 0: H.append([s, acc()])
    H = np.array(H); fig, ax = plt.subplots(); ax.plot(H[:, 0], 100 * H[:, 1], color=B); ax.set(xlabel="Updates", ylabel="Sums fully right (%)", ylim=(0, 102)); save(fig, "grpo")
    # region goodhart
    rng = np.random.default_rng(0)
    def best_of(n, weight=1.0, runs=4000):
        """Pick the answer a flawed judge likes most, out of n. The judge overrates flattery."""
        quality = rng.normal(size=(runs, n))
        flattery = rng.standard_t(3, size=(runs, n))                      # occasionally extreme
        judge = quality + weight * flattery
        pick = judge.argmax(1); r = np.arange(runs)
        real = quality[r, pick] - 0.15 * np.maximum(flattery[r, pick] - 2, 0)**1.5   # too much is harmful
        return judge[r, pick].mean(), real.mean()
    # endregion
    ns = [1, 2, 4, 8, 16, 32, 64, 128, 256, 512]; G = np.array([best_of(n) for n in ns]); fig, ax = plt.subplots(1, 2, figsize=(8, 3.3))
    for q, j, t, c in ((ax[0], 0, "What the judge reports", O), (ax[1], 1, "Real quality", B)): q.plot(ns, G[:, j], color=c, marker="o"); q.set(xscale="log", xlabel="Answers to choose from"); q.set_xticks([1, 8, 64, 512], [1, 8, 64, 512]); q.minorticks_off(); q.set_title(t, fontsize=12)
    save(fig, "goodhart"); record("grpo", sft_steps=i, start=sft, any16=k8, end=H[-1, 1], curve=H.tolist(), goodhart=dict(zip(map(str, ns), G.tolist())))
