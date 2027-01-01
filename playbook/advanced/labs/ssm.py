"""State space models: one recurrence, three ways to compute it, same answer."""
import numpy as np
from plot import *
rng = np.random.default_rng(0)
# region ssm
def recurrent(u, a, b, c):
    """One step at a time, constant memory. Perfect for generating."""
    h, y = np.zeros_like(a), []
    for x in u: h = a * h + b * x; y.append((c * h).sum())
    return np.array(y)

def convolution(u, a, b, c):
    """The same thing as one long filter. Perfect for training in parallel."""
    n = len(u); kernel = ((a[:, None] ** np.arange(n)) * (b * c)[:, None]).sum(0)
    return np.fft.irfft(np.fft.rfft(u, 2 * n) * np.fft.rfft(kernel, 2 * n), 2 * n)[:n]

def scan(u, a, b, c):
    """Also parallel, and works when a changes at every step, which a fixed filter cannot do."""
    A, H = np.tile(a, (len(u), 1)), np.outer(u, b); gap = 1
    while gap < len(u):                                # log2(n) rounds, each one fully parallel
        H[gap:], A[gap:] = H[gap:] + A[gap:] * H[:-gap], A[gap:] * A[:-gap]
        gap *= 2
    return H @ c
# endregion
if __name__ == "__main__":
    u, a, b, c = rng.normal(size=300), rng.uniform(.5, .99, 16), rng.normal(size=16), rng.normal(size=16); y = recurrent(u, a, b, c); assert np.allclose(y, convolution(u, a, b, c)) and np.allclose(y, scan(u, a, b, c))
    fig, ax = plt.subplots(); t = np.arange(400)
    for q, k in ((.9, O), (.99, A), (.999, B)): ax.plot(t, q**t, color=k); i = {.9: 22, .99: 110, .999: 300}[q]; ax.annotate(f"keep {q}", (i, q**i), xytext=(6, 5), textcoords="offset points")
    ax.set(xlabel="Steps ago", ylabel="Memory that remains"); save(fig, "ssm"); record("ssm", half={str(q): float(np.log(.5) / np.log(q)) for q in (.9, .99, .999)})
