"""What a long agent run costs, and what caching and clearing old tool output save."""
from plot import *
# region cost
READ, WRITE, OUT_ = 0.1, 1.25, 5.0      # price of a cached read, a cache write and an output token,
                                        # relative to one ordinary input token
def run_cost(steps, fixed=8_000, tool=2_500, out=300, cache=True, keep=None, batch=10):
    """Every step re-sends the whole conversation. keep = how many recent tool results stay."""
    total, prefix, peak, results = 0, 0, 0, []
    for s in range(steps):
        if keep is not None and len([r for r in results if r]) > keep + batch:      # clear in batches
            results = [0] * (len(results) - keep) + results[-keep:]
            prefix = fixed                                       # the edit breaks the cache after here
        size = fixed + sum(results) + s * out
        hit = min(prefix, size) if cache else 0
        total += hit * READ + (size - hit) * (WRITE if cache else 1) + out * OUT_
        prefix = size; peak = max(peak, size); results.append(tool)
    return total, peak
# endregion
if __name__ == "__main__":
    st = range(1, 101); v = {"no caching": dict(cache=False), "caching": {}, "caching + clearing": dict(keep=5)}; fig, ax = plt.subplots(); R = {}
    for (n, k), c in zip(v.items(), (O, A, B)): y = [run_cost(s, **k)[0] / 1e6 for s in st]; ax.plot(st, y, color=c, label=n); R[n] = {s: [round(x) for x in run_cost(s, **k)] for s in (10, 50, 100)}
    ax.set(xlabel="Steps in one run", ylabel="Cost (millions of input tokens)"); ax.legend(frameon=False, loc="upper left"); save(fig, "ctxcost"); record("context", R=R)
