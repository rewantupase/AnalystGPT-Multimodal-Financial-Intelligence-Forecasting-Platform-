"""A tiny autograd engine on arrays, checked against PyTorch, training a real classifier."""
import numpy as np, torch
from data import mnist
from plot import record
# region engine
class Tensor:
    def __init__(self, data, parents=(), back=lambda g: ()):
        self.data, self.parents, self.back = np.asarray(data, float), parents, back
        self.grad = np.zeros_like(self.data)

    def __matmul__(a, b):
        return Tensor(a.data @ b.data, (a, b), lambda g: (g @ b.data.T, a.data.T @ g))
    def __add__(a, b):
        return Tensor(a.data + b.data, (a, b), lambda g: (unbroadcast(g, a), unbroadcast(g, b)))
    def relu(a):
        return Tensor(np.maximum(a.data, 0), (a,), lambda g: (g * (a.data > 0),))
    def cross_entropy(a, y):
        z = a.data - a.data.max(1, keepdims=True)
        p = np.exp(z); p /= p.sum(1, keepdims=True); n = np.arange(len(y))
        loss = -np.log(p[n, y] + 1e-12).mean()
        d = p.copy(); d[n, y] -= 1                       # prediction minus truth
        return Tensor(loss, (a,), lambda g: (g * d / len(y),))

    def backward(self):
        order, seen = [], set()
        def visit(t):                                    # children before parents
            if id(t) in seen: return
            seen.add(id(t)); [visit(p) for p in t.parents]; order.append(t)
        visit(self); self.grad = np.ones_like(self.data)
        for t in reversed(order):
            for p, g in zip(t.parents, t.back(t.grad)): p.grad = p.grad + g     # += : a value may be used twice

def unbroadcast(g, t):
    """If NumPy stretched t to fit, sum the gradient back to t's shape."""
    while g.ndim > t.data.ndim: g = g.sum(0)
    for i, n in enumerate(t.data.shape):
        if n == 1 and g.shape[i] > 1: g = g.sum(i, keepdims=True)
    return g
# endregion
if __name__ == "__main__":
    rng = np.random.default_rng(0); X = rng.normal(size=(6, 5)); y = rng.integers(0, 3, 6); W, b, V = rng.normal(size=(5, 4)), rng.normal(size=4), rng.normal(size=(4, 3))
    t = [Tensor(a) for a in (W, b, V)]; ((Tensor(X) @ t[0] + t[1]).relu() @ t[2]).cross_entropy(y).backward()
    q = [torch.tensor(a, requires_grad=True) for a in (W, b, V)]; torch.nn.functional.cross_entropy((torch.tensor(X) @ q[0] + q[1]).relu() @ q[2], torch.tensor(y)).backward(); assert all(np.allclose(a.grad, c.grad.numpy()) for a, c in zip(t, q))
    a, l, c, m = mnist(); a, c = a.reshape(-1, 784) / 255., c.reshape(-1, 784) / 255.
    # region train
    P = [Tensor(rng.normal(0, np.sqrt(2 / i), (i, o))) for i, o in ((784, 128), (128, 10))]
    B = [Tensor(np.zeros(128)), Tensor(np.zeros(10))]
    net = lambda x: (Tensor(x) @ P[0] + B[0]).relu() @ P[1] + B[1]
    for epoch in range(3):
        for i in np.array_split(rng.permutation(len(a)), len(a) // 64):
            net(a[i]).cross_entropy(l[i]).backward()
            for p in P + B: p.data -= 0.1 * p.grad; p.grad[:] = 0
    accuracy = (net(c).data.argmax(1) == m).mean()
    # endregion
    record("engine", acc=float(accuracy))
