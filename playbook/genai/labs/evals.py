"""How many test cases do you need? And is your judge any good?"""
import numpy as np
from plot import *
rng = np.random.default_rng(0)
# region ci
def wilson(passed, n, z=1.96):
    """An honest range for a pass rate, even with few cases or a perfect score."""
    p = passed / n; d = 1 + z*z/n
    mid, half = (p + z*z/(2*n)) / d, z * np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return mid - half, mid + half

def paired_test(old, new, flips=5000):
    """Same tasks for both versions. Could the gap be luck? Randomly swap the pairs and see."""
    d = np.asarray(new, float) - np.asarray(old, float)
    signs = rng.choice([-1, 1], (flips, len(d)))
    return d.mean(), (np.abs((signs * d).mean(1)) >= abs(d.mean()) - 1e-12).mean()

def kappa(a, b):
    """Agreement beyond what two people would reach by guessing."""
    a, b = np.asarray(a), np.asarray(b); seen = (a == b).mean()
    luck = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return (seen - luck) / (1 - luck)
# endregion
if __name__ == "__main__":
    lo, hi = wilson(20, 20); assert .83 < lo < .85 and abs(hi - 1) < 1e-9; ns = [20, 50, 100, 200, 500, 1000]; w = [[100 * x for x in wilson(.8 * n, n)] for n in ns]; fig, ax = plt.subplots()
    for i, (a, b) in enumerate(w): ax.plot([i, i], [a, b], color=B, lw=6, solid_capstyle="round"); ax.text(i + .14, b, f"±{(b-a)/2:.0f}" if b - a > 2 else "", fontsize=10)
    ax.axhline(80, color=MUTE, ls="--", lw=1.2); ax.set_xticks(range(6), ns); ax.set(xlabel="Test cases", ylabel="Possible true pass rate (%)", ylim=(50, 100)); save(fig, "evalci")
    def detect(n, paired, runs=300):
        h = 0
        for _ in range(runs):
            diff = rng.beta(2, .5, n); old = rng.random(n) < np.clip(diff - .03, 0, 1); new = rng.random(n) < np.clip(diff + .05, 0, 1)
            hard = rng.random(n); o, w_ = hard < .74, (hard < .82) ^ (rng.random(n) < .04)
            if paired: h += paired_test(o, w_, 800)[1] < .05
            else: sh = rng.random(n); o2 = sh < .74; p = (o2.mean() + w_.mean()) / 2; h += abs(w_.mean() - o2.mean()) > 1.96 * np.sqrt(2 * p * (1 - p) / n)
        return h / runs
    D = {n: [detect(n, True), detect(n, False)] for n in (50, 100, 200, 400)}; good = rng.random(4000) < .9; lazy = np.ones(4000, bool); dec = np.where(rng.random(4000) < .9, good, ~good); record("evals", perfect20=[lo, hi], wilson=dict(zip(map(str, ns), w)), detect=D, judge=dict(lazy=[float((lazy == good).mean()), float(kappa(lazy, good))], decent=[float((dec == good).mean()), float(kappa(dec, good))]))
