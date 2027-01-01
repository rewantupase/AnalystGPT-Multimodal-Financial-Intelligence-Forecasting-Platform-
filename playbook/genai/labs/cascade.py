"""Send easy questions to a cheap model. When does it pay, and when does a cache lie?"""
import numpy as np
from plot import *
rng = np.random.default_rng(0)
# region cascade
def cascade(p_small, confidence, p_big, threshold, cost_small=1, cost_big=15):
    """Ask the small model first. Hand over to the big one when confidence is below the threshold."""
    up = confidence < threshold
    accuracy = np.where(up, p_big, p_small).mean()
    return accuracy, cost_small + up.mean() * cost_big
# endregion
if __name__ == "__main__":
    n = 50000; easy = rng.beta(1.6, .9, n); small = np.clip(.25 + .75 * easy, 0, 1); big = np.clip(.72 + .28 * easy, 0, 1); fig, ax = plt.subplots(); R = {}
    for nme, c, col in (("knows when it is unsure", np.clip(small + rng.normal(0, .08, n), 0, 1), B), ("poor sense of confidence", np.clip(.9 * rng.random(n) + .1 * small, 0, 1), O)):
        q = np.array([cascade(small, c, big, np.quantile(c, f)) for f in np.linspace(0, 1, 21)]); ax.plot(q[:, 1], 100 * q[:, 0], color=col, label=nme); R[nme] = [[float(x) for x in cascade(small, c, big, np.quantile(c, f))] for f in (.3, .5)]
    ax.plot(15, 100 * big.mean(), "o", color=MUTE, ms=8); ax.annotate("big model only", (15, 100 * big.mean()), xytext=(0, -42), textcoords="offset points", ha="center", arrowprops=dict(arrowstyle="-", color=MUTE)); ax.set(xlabel="Average cost per question (small model = 1)", ylabel="Right answers (%)"); ax.legend(frameon=False, loc="lower right"); save(fig, "cascade"); record("cascade", small=float(small.mean()), big=float(big.mean()), R=R)
