"""Statistics for deciding whether version B is really better than version A."""
import numpy as np
from plot import *
rng = np.random.default_rng(7)
# region boot
def paired_bootstrap(a, b, n=10_000):
    """a, b: scores of two systems on the SAME questions. Returns gain and 95% interval."""
    d = np.asarray(b, float) - np.asarray(a, float)
    means = rng.choice(d, (n, len(d))).mean(1)
    return d.mean(), *np.percentile(means, [2.5, 97.5])

def cohen_kappa(x, y):
    """Agreement between two graders, minus the agreement luck would give."""
    x, y = np.asarray(x), np.asarray(y)
    seen = (x == y).mean()
    luck = sum((x == c).mean() * (y == c).mean() for c in np.union1d(x, y))
    return (seen - luck) / (1 - luck)
# endregion
if __name__ == "__main__":
    ns = np.array([25, 50, 100, 200, 400, 800, 1600]); h = 196 * np.sqrt(.8 * .2 / ns)
    fig, ax = plt.subplots(); ax.fill_between(ns, 80 - h, 80 + h, color=B, alpha=.22, lw=0); ax.plot(ns, 0 * ns + 80, color=B)
    for i in (1, 3, 5): ax.annotate(f"±{h[i]:.1f}", (ns[i], 80 + h[i]), xytext=(0, 6), textcoords="offset points", ha="center")
    ax.set(xscale="log", xlabel="Questions in the eval set", ylabel="Measured accuracy, 95% range (%)", ylim=(60, 100)); ax.set_xticks(ns, ns); ax.minorticks_off(); save(fig, "evalsize")
    base = rng.random(200) < .8; new = base.copy(); fix = rng.choice(np.where(~base)[0], 14, False); new[fix] = True; brk = rng.choice(np.where(base)[0], 4, False); new[brk] = False
    # judge that always says "good" on data that is 90% good
    human = np.array([1] * 90 + [0] * 10); lazy = np.ones(100, int); real = human.copy(); real[[0, 1, 2, 90, 91]] ^= 1
    record("evals", a=float(base.mean()), b=float(new.mean()), boot=[float(v) for v in paired_bootstrap(base, new)], lazy=[float((lazy == human).mean()), float(cohen_kappa(lazy, human))], real=[float((real == human).mean()), float(cohen_kappa(real, human))], half=dict(zip(ns.tolist(), h.round(1).tolist())))
