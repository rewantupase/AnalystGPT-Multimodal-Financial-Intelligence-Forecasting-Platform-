"""The arithmetic of agents: compounding, checking, repeated trials, and voting with shared mistakes."""
import numpy as np
from plot import *
rng = np.random.default_rng(0)
# region odds
def finish_rate(step_ok, steps, catch=0.0, tries=3, runs=40_000):
    """A task needs every step right. A checker notices a bad step with probability `catch`,
    and the step is then tried again, up to `tries` times in total."""
    alive = np.ones(runs, bool)
    for _ in range(steps):
        done = np.zeros(runs, bool); good = np.zeros(runs, bool)
        for _ in range(tries):
            ok = rng.random(runs) < step_ok
            accept = ~done & (ok | (rng.random(runs) >= catch))     # good work, or a miss by the checker
            good |= accept & ok; done |= accept
        alive &= good
    return alive.mean()
# endregion
# region vote
def vote(p, n, shared=0.0, runs=100_000):
    """n models vote. With probability `shared`, they all copy one common answer."""
    own = rng.random((runs, n)) < p
    common = rng.random((runs, 1)) < p
    votes = np.where(rng.random((runs, 1)) < shared, common, own)
    return (votes.sum(1) > n / 2).mean()
# endregion
if __name__ == "__main__":
    st = [1, 5, 10, 20, 30, 50]; fig, ax = plt.subplots(); R = {}
    for p, c in ((.99, B), (.95, O), (.90, A)): v = [100 * p**s for s in range(1, 51)]; ax.plot(range(1, 51), v, color=c); ax.text(51, v[-1] + {.99: 0, .95: 5, .90: 3}[p], f"{100*p:.0f}% per step", va="center"); R[str(p)] = {s: p**s for s in st}
    ax.set(xlabel="Steps in the task", ylabel="Tasks finished correctly (%)", xlim=(0, 68), ylim=(0, 102)); save(fig, "compound"); assert abs(finish_rate(.95, 10) - .95**10) < .01
    C = {c: float(finish_rate(.95, 20, c)) for c in (0, .5, .8, .95)}; ks = range(1, 11); fig, ax = plt.subplots(); a = [100 * (1 - .25**k) for k in ks]; b = [100 * .75**k for k in ks]; ax.plot(ks, a, color=B, marker="o"); ax.plot(ks, b, color=O, marker="o"); ax.text(10, a[-1] - 8, "at least one try works", ha="right"); ax.text(10, b[-1] + 7, "every try works", ha="right"); ax.set(xlabel="Number of tries, k", ylabel="Chance (%)", ylim=(0, 105), xticks=ks); save(fig, "passk")
    ns = [1, 3, 5, 9, 15]; V = {s: [float(vote(.7, n, s)) for n in ns] for s in (0, .5, .9)}; fig, ax = plt.subplots()
    for (s, v), c, l in zip(V.items(), (B, A, O), ("independent mistakes", "half shared", "90% shared")): ax.plot(ns, [100 * q for q in v], color=c, marker="o"); ax.text(15, 100 * v[-1] + 1.2, l, ha="right")
    ax.set(xlabel="Models voting", ylabel="Majority is right (%)", ylim=(65, 100), xticks=ns); save(fig, "voting"); record("odds", compound=R, check=C, vote=V)
