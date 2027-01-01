"""A decision tree and gradient boosting from scratch, then the real thing."""
import numpy as np, lightgbm as lgb
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeRegressor
from data import housing
from plot import *
# region tree
def best_split(X, y, min_leaf=20):
    """Try every feature and every cut. Keep the one that lowers squared error most."""
    best = (0.0, None, None); n, total = len(y), y.sum()
    for j in range(X.shape[1]):
        order = np.argsort(X[:, j]); x, t = X[order, j], y[order]
        left = np.cumsum(t)[:-1]; k = np.arange(1, n)
        gain = left**2 / k + (total - left)**2 / (n - k) - total**2 / n
        gain[(k < min_leaf) | (n - k < min_leaf) | (x[1:] == x[:-1])] = 0
        i = gain.argmax()
        if gain[i] > best[0]: best = (gain[i], j, (x[i] + x[i + 1]) / 2)
    return best

def grow(X, y, depth):
    gain, j, cut = best_split(X, y) if depth and len(y) >= 40 else (0, None, None)
    if j is None: return y.mean()                       # leaf: just the average
    go = X[:, j] <= cut
    return (j, cut, grow(X[go], y[go], depth - 1), grow(X[~go], y[~go], depth - 1))

def predict(node, X):
    if not isinstance(node, tuple): return np.full(len(X), node)
    j, cut, left, right = node; go = X[:, j] <= cut; out = np.empty(len(X))
    out[go], out[~go] = predict(left, X[go]), predict(right, X[~go])
    return out
# endregion
# region boost
def boost(X, y, rounds=100, lr=0.1, depth=4):
    base, trees = y.mean(), []; pred = np.full(len(y), base)
    for _ in range(rounds):
        tree = grow(X, y - pred, depth)                 # fit what is still wrong
        pred += lr * predict(tree, X)                   # take a small step toward it
        trees.append(tree)
    return lambda Z: base + lr * sum(predict(t, Z) for t in trees)
# endregion
if __name__ == "__main__":
    X, y = housing(); Xa, Xb, ya, yb = train_test_split(X, y, random_state=0, test_size=.25); rm = lambda p, t=yb: float(np.sqrt(np.mean((p - t) ** 2)))
    sk = DecisionTreeRegressor(max_depth=5, min_samples_leaf=20, min_samples_split=40).fit(Xa, ya); mine = grow(Xa, ya, 5); assert abs(rm(predict(mine, Xb)) - rm(sk.predict(Xb))) < .003
    ds = range(1, 21); tr, te = zip(*[(rm(m.predict(Xa), ya), rm(m.predict(Xb))) for m in (DecisionTreeRegressor(max_depth=d, random_state=0).fit(Xa, ya) for d in ds)])
    fig, ax = plt.subplots(); ax.plot(ds, tr, color=B); ax.plot(ds, te, color=O); ax.text(19.8, tr[-1] + .05, "training", ha="right"); ax.text(19.8, te[-1] - .08, "unseen", ha="right"); k = int(np.argmin(te)); ax.plot(ds[k], te[k], "o", ms=9, color=O); ax.annotate(f"best depth {ds[k]}", (ds[k], te[k]), xytext=(0, 14), textcoords="offset points", ha="center"); ax.set(xlabel="Tree depth", ylabel="RMSE ($100,000s)", xticks=range(2, 21, 3)); save(fig, "depth")
    rf = {n: rm(RandomForestRegressor(n, max_features=.4, n_jobs=3, random_state=0).fit(Xa, ya).predict(Xb)) for n in (1, 3, 10, 30, 100, 300)}
    fig, ax = plt.subplots(); ax.plot(list(rf), list(rf.values()), color=B, marker="o"); ax.set(xscale="log", xlabel="Trees in the forest", ylabel="RMSE on unseen homes ($100,000s)"); ax.set_xticks(list(rf), list(rf)); ax.minorticks_off()
    for n in (1, 300): ax.annotate(f"{rf[n]:.2f}", (n, rf[n]), xytext=(0, 9), textcoords="offset points", ha="center")
    save(fig, "forest"); my = rm(boost(Xa[:6000], ya[:6000])(Xb))
    fig, ax = plt.subplots(); res = {}
    for lr, c in ((.5, O), (.1, B), (.02, A)):
        h = {}; lgb.LGBMRegressor(n_estimators=1500, learning_rate=lr, num_leaves=63, verbose=-1, n_jobs=3, random_state=0).fit(Xa, ya, eval_X=Xb, eval_y=yb, callbacks=[lgb.record_evaluation(h)]); v = np.sqrt(h["valid_0"]["l2"]); ax.plot(v, color=c); res[str(lr)] = [float(v.min()), int(v.argmin()) + 1, float(v[-1])]; ax.annotate(f"learning rate {lr}", (1500, v[-1]), xytext=(-2, 7 if lr != .02 else -15), textcoords="offset points", ha="right")
    ax.set(xlabel="Boosting rounds", ylabel="RMSE on unseen homes", ylim=(.42, .72)); save(fig, "boostlr")
    record("trees", tree=rm(sk.predict(Xb)), best_depth=ds[k], best_tree=te[k], deep_train=tr[-1], forest=rf, my_boost=my, lgb=res)
