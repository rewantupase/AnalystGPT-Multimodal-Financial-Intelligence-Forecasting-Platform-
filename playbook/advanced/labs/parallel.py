"""Splitting one network over several machines without changing the answer."""
import numpy as np
from plot import record
rng = np.random.default_rng(0)
# region ring
def ring_allreduce(grads):
    """Everyone ends with the sum. Each machine talks only to its neighbour."""
    n = len(grads); parts = [np.array_split(g.copy(), n) for g in grads]; sent = 0
    for phase in ("add", "copy"):
        for r in range(n - 1):
            outgoing = []
            for i in range(n):                                   # choose first, so all send at once
                c = (i - r + (phase == "copy")) % n
                outgoing.append((i, c, parts[i][c].copy()))
            for i, c, block in outgoing:
                j = (i + 1) % n; sent += block.size
                parts[j][c] = parts[j][c] + block if phase == "add" else block
    return [np.concatenate(p) for p in parts], sent / n          # numbers sent per machine
# endregion
# region tp
def column_parallel(x, W, n):
    """Split W by columns: each machine makes part of the output. Join at the end."""
    return np.concatenate([x @ part for part in np.array_split(W, n, axis=1)], axis=1)

def row_parallel(x, W, n):
    """Split W by rows and x to match: each machine makes a partial sum. Add at the end."""
    xs, Ws = np.array_split(x, n, axis=1), np.array_split(W, n, axis=0)
    return sum(a @ b for a, b in zip(xs, Ws))
# endregion
if __name__ == "__main__":
    g = [rng.normal(size=1200) for _ in range(6)]; out, sent = ring_allreduce(g); assert all(np.allclose(o, sum(g)) for o in out); assert abs(sent - 2 * 1200 * 5 / 6) < 1e-9; x, W, V = rng.normal(size=(4, 16)), rng.normal(size=(16, 32)), rng.normal(size=(32, 8)); assert np.allclose(column_parallel(x, W, 4), x @ W) and np.allclose(row_parallel(x @ W, V, 4), x @ W @ V); record("parallel", sent=sent)
