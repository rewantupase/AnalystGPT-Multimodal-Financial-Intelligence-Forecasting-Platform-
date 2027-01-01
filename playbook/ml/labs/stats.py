"""Averages, intervals and the peeking trap, by simulation."""
import numpy as np
from plot import *
rng = np.random.default_rng(0)
if __name__ == "__main__":
    fig, ax = plt.subplots(1, 3, figsize=(8, 3), sharey=True)
    for a, n in zip(ax, (1, 5, 50)):
        m = rng.exponential(1, (40000, n)).mean(1); a.hist(m, 60, range=(0, 3.5), density=True, color=B); a.set_title(f"average of {n}" if n > 1 else "single values", fontsize=12); a.set_yticks([]); a.grid(False)
    save(fig, "clt")
    # region peek
    def ab_test(n=5000, looks=1, effect=0.0):
        """Two groups with a 10% base rate. Stop the first time p < 0.05."""
        a, b = rng.random(n) < .10, rng.random(n) < .10 + effect
        for k in np.linspace(n / looks, n, looks).astype(int):
            pa, pb = a[:k].mean(), b[:k].mean(); p = (pa + pb) / 2
            se = np.sqrt(2 * p * (1 - p) / k)
            if se and abs(pa - pb) / se > 1.96: return True     # "significant!"
        return False

    false_alarms = {k: np.mean([ab_test(looks=k) for _ in range(4000)]) for k in (1, 2, 5, 10, 20)}
    # endregion
    fig, ax = plt.subplots(); v = [100 * x for x in false_alarms.values()]; ax.bar([str(k) for k in false_alarms], v, color=[B] + [O] * 4, width=.6); ax.grid(axis="x", visible=False)
    for i, x in enumerate(v): ax.text(i, x + .5, f"{x:.0f}%", ha="center")
    ax.axhline(5, color=MUTE, ls="--", lw=1.2); ax.set(xlabel="Times you checked the result", ylabel="False wins when nothing changed (%)"); save(fig, "peek")
    power = {e: float(np.mean([ab_test(effect=e) for _ in range(2000)])) for e in (.005, .01, .02)}
    n = lambda p, d: round(16 * p * (1 - p) / d**2); record("stats", false={str(k): float(x) for k, x in false_alarms.items()}, power=power, need={"10->11": n(.105, .01), "10->12": n(.11, .02)})
