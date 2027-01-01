"""Sampling, speculative decoding, batching and queueing, measured on simulators."""
import numpy as np
from plot import *
rng = np.random.default_rng(0)
# region sample
def sample(logits, temperature=1.0, top_k=0, top_p=1.0, rng=rng):
    if temperature == 0: return int(np.argmax(logits))       # greedy
    z = np.asarray(logits, float) / temperature
    p = np.exp(z - z.max()); p /= p.sum()
    order = np.argsort(-p)                                   # most likely first
    keep = np.cumsum(p[order]) - p[order] < top_p            # smallest set reaching top_p
    if top_k: keep[top_k:] = False
    mask = np.zeros_like(p); mask[order[keep]] = 1
    p = p * mask / (p * mask).sum()
    return int(rng.choice(len(p), p=p))
# endregion
# region spec
def speculative_token(big, small):
    """One token. `small` proposes, `big` accepts or corrects. Output ~ big, exactly."""
    t = rng.choice(len(small), p=small)
    if rng.random() < min(1, big[t] / small[t]): return t, True
    fix = np.maximum(big - small, 0)
    return rng.choice(len(big), p=fix / fix.sum()), False
# endregion
def batching(n=400, slots=16):
    L = np.clip(rng.lognormal(4.6, .9, n), 8, 1500).astype(int); static = sum(L[i:i + slots].max() for i in range(0, n, slots))
    free = np.zeros(slots)
    for l in L: i = free.argmin(); free[i] += l
    return L, static, free.max()
if __name__ == "__main__":
    big, small = np.array([.5, .3, .15, .05]), np.array([.35, .4, .1, .15]); r = [speculative_token(big, small) for _ in range(200_000)]
    freq = np.bincount([a for a, _ in r]) / len(r); assert np.abs(freq - big).max() < .006
    assert sample([1, 5, 2], 0) == 1 and {sample([1, 5, 2], 1, top_k=1) for _ in range(50)} == {1}
    L, s, c = batching(); util = lambda t: L.sum() / (t * 16)
    fig, ax = plt.subplots(figsize=(7, 3.6)); free = np.zeros(6); show = L[:24]
    ax.remove(); axs = fig.subplots(1, 2, sharex=True, sharey=True); t0 = 0; cols = [B, O, A]
    for b in range(0, 24, 6):
        for k, l in enumerate(show[b:b + 6]): axs[0].barh(k, l, left=t0, color=cols[b // 6 % 3], height=.72)
        t0 += show[b:b + 6].max(); axs[0].axvline(t0, color=MUTE, lw=1)
    for j, l in enumerate(show): k = free.argmin(); axs[1].barh(k, l - 6, left=free[k], color=cols[j % 3], height=.72); free[k] += l
    axs[0].set_title("Static: everyone waits for the slowest", fontsize=11); axs[1].set_title("Continuous: refill a slot at once", fontsize=11); axs[0].set_ylabel("GPU batch slot"); axs[0].set_yticks([])
    for a in axs: a.set_xlabel("Decode step"); a.grid(False)
    save(fig, "batching")
    # M/M/1 queue: response time is exponential with rate (1 - utilisation)
    us = np.array([.1, .3, .5, .6, .7, .8, .85, .9, .95]); med, p99 = np.log(2) / (1 - us), np.log(100) / (1 - us)
    fig, ax = plt.subplots(); ax.plot(us * 100, p99, color=O, marker="o"); ax.plot(us * 100, med, color=B, marker="o"); ax.text(84, p99[-3] + 8, "slowest 1% (p99)", ha="right"); ax.annotate("typical (p50)", (50, med[2]), xytext=(0, -4), textcoords="offset points", ha="center", va="top")
    ax.set(xlabel="Server utilisation (%)", ylabel="Response time (× service time)", ylim=(-9, 97)); save(fig, "queue")
    record("serving", accept=float(np.mean([b for _, b in r])), freq=freq.tolist(), static_util=util(s), cont_util=util(c), speedup=s / c, p99=dict(zip(us.tolist(), np.round(p99, 1).tolist())), p50=dict(zip(us.tolist(), np.round(med, 1).tolist())))
