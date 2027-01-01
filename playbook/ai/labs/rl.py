"""Q-learning on a small grid, plus a two-joint robot arm."""
import numpy as np
from plot import *
# region q
WALLS, GOAL, PIT = {(1, 1), (2, 1), (3, 3), (1, 3)}, (4, 4), (2, 3)
MOVES = [(-1, 0), (0, 1), (1, 0), (0, -1)]              # up, right, down, left

def step(s, a):
    n = (s[0] + MOVES[a][0], s[1] + MOVES[a][1])
    if n in WALLS or not (0 <= n[0] < 5 and 0 <= n[1] < 5): n = s
    if n == GOAL: return n, 10.0, True
    if n == PIT:  return n, -10.0, True
    return n, -0.1, False                               # small cost: hurry up

def train(episodes=600, lr=0.2, gamma=0.95, eps=0.15, seed=0):
    rng, Q, returns = np.random.default_rng(seed), np.zeros((5, 5, 4)), []
    for _ in range(episodes):
        s, total, done = (0, 0), 0.0, False
        for _ in range(100):
            a = rng.integers(4) if rng.random() < eps else int(Q[s].argmax())
            n, r, done = step(s, a)
            target = r + (0 if done else gamma * Q[n].max())
            Q[s][a] += lr * (target - Q[s][a])          # nudge guess toward target
            s, total = n, total + r
            if done: break
        returns.append(total)
    return Q, returns
# endregion
# region arm
def forward_kin(t1, t2, l1=1.0, l2=0.8):
    """Joint angles -> where is the hand?"""
    return (l1 * np.cos(t1) + l2 * np.cos(t1 + t2), l1 * np.sin(t1) + l2 * np.sin(t1 + t2))

def inverse_kin(x, y, l1=1.0, l2=0.8):
    """Where I want the hand -> joint angles (law of cosines, elbow-down)."""
    c = (x * x + y * y - l1 * l1 - l2 * l2) / (2 * l1 * l2)
    if abs(c) > 1: raise ValueError("out of reach")
    t2 = np.arccos(c)
    return np.arctan2(y, x) - np.arctan2(l2 * np.sin(t2), l1 + l2 * np.cos(t2)), t2
# endregion
if __name__ == "__main__":
    runs = np.array([train(seed=i)[1] for i in range(30)]); Q, _ = train(3000)
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.7), width_ratios=[1.25, 1]); m = runs.mean(0); k = np.convolve(m, np.ones(15) / 15, "valid")
    ax[0].plot(k, color=B); ax[0].set(xlabel="Episode", ylabel="Average reward per episode"); a = ax[1]
    V = Q.max(2); a.grid(False); a.set(xlim=(-.5, 4.5), ylim=(4.5, -.5), xticks=[], yticks=[], aspect="equal")
    for i in range(5):
        for j in range(5):
            p = (i, j); c, t = (MUTE, "") if p in WALLS else (A, "goal") if p == GOAL else (O, "pit") if p == PIT else (B, "↑→↓←"[Q[p].argmax()])
            al = 1 if p in WALLS | {GOAL, PIT} else .08 + .5 * max(0, V[p]) / 10
            a.add_patch(plt.Rectangle((j - .48, i - .48), .96, .96, color=c, alpha=al, lw=0)); a.text(j, i, t, ha="center", va="center", fontsize=17 if len(t) == 1 else 11)
    a.set_title("Learned policy (start: top left)", fontsize=12); save(fig, "qlearn")
    ang = inverse_kin(1.1, .9); assert np.allclose(forward_kin(*ang), (1.1, .9)); record("rl", early=float(m[:20].mean()), late=float(m[-50:].mean()), angles=[float(np.degrees(x)) for x in ang])
