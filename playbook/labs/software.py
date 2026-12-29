"""Backend building blocks and interview patterns, with tests."""
import bisect, hashlib, heapq, random, time
from collections import OrderedDict, deque, Counter, defaultdict
from plot import *
# region bucket
class TokenBucket:
    """Allow bursts up to `cap`, refill at `rate` per second."""
    def __init__(self, rate, cap, clock=time.monotonic):
        self.rate, self.cap, self.clock = rate, cap, clock
        self.tokens, self.last = cap, clock()

    def allow(self, cost=1):                      # for LLMs, cost = token count
        now = self.clock()
        self.tokens = min(self.cap, self.tokens + (now - self.last) * self.rate)
        self.last = now
        if self.tokens < cost: return False
        self.tokens -= cost
        return True
# endregion
# region retry
def with_retry(fn, tries=5, base=0.5, cap=20, retry_on=(TimeoutError, ConnectionError), sleep=time.sleep):
    for i in range(tries):
        try: return fn()
        except retry_on:
            if i == tries - 1: raise
            sleep(random.uniform(0, min(cap, base * 2 ** i)))   # full jitter
# endregion
# region ring
class HashRing:
    """Adding a server moves about 1/N of keys, not nearly all of them."""
    def __init__(self, nodes, replicas=200):
        self.ring = sorted((self._h(f"{n}#{i}"), n) for n in nodes for i in range(replicas))
        self.keys = [h for h, _ in self.ring]
    _h = staticmethod(lambda s: int(hashlib.md5(s.encode()).hexdigest(), 16))
    def get(self, key):
        return self.ring[bisect.bisect(self.keys, self._h(key)) % len(self.ring)][1]
# endregion
# region lru
class LRU:
    def __init__(self, cap): self.cap, self.d = cap, OrderedDict()
    def get(self, k):
        if k not in self.d: return None
        self.d.move_to_end(k); return self.d[k]
    def put(self, k, v):
        self.d[k] = v; self.d.move_to_end(k)
        if len(self.d) > self.cap: self.d.popitem(last=False)
# endregion
# region patterns
def longest_unique(s):                            # sliding window
    seen, left, best = {}, 0, 0
    for r, c in enumerate(s):
        if seen.get(c, -1) >= left: left = seen[c] + 1
        seen[c] = r; best = max(best, r - left + 1)
    return best

def top_k(nums, k):                               # heap of size k: O(n log k)
    h = []
    for x in nums:
        heapq.heappush(h, x)
        if len(h) > k: heapq.heappop(h)
    return sorted(h, reverse=True)

def min_speed(piles, hours):                      # binary search on the ANSWER
    lo, hi = 1, max(piles)
    while lo < hi:
        mid = (lo + hi) // 2
        if sum(-(-p // mid) for p in piles) <= hours: hi = mid
        else: lo = mid + 1
    return lo

def shortest_path(grid):                          # BFS: fewest steps
    q, seen = deque([(0, 0, 0)]), {(0, 0)}
    while q:
        r, c, d = q.popleft()
        if (r, c) == (len(grid) - 1, len(grid[0]) - 1): return d
        for nr, nc in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)):
            if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and not grid[nr][nc] and (nr, nc) not in seen:
                seen.add((nr, nc)); q.append((nr, nc, d + 1))
    return -1

def course_order(n, prereqs):                     # topological sort
    after, need = defaultdict(list), [0] * n
    for a, b in prereqs: after[b].append(a); need[a] += 1
    q, out = deque(i for i in range(n) if not need[i]), []
    while q:
        x = q.popleft(); out.append(x)
        for y in after[x]:
            need[y] -= 1
            if not need[y]: q.append(y)
    return out if len(out) == n else []           # empty = there is a cycle

def edit_distance(a, b):                          # dynamic programming
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (x != y))
    return row[-1]
# endregion
if __name__ == "__main__":
    t = [0.0]; b = TokenBucket(1, 3, lambda: t[0]); assert [b.allow() for _ in range(4)] == [True] * 3 + [False]; t[0] = 2; assert b.allow() and b.allow() and not b.allow()
    calls = []; 
    def flaky():
        calls.append(1)
        if len(calls) < 3: raise TimeoutError
        return "ok"
    assert with_retry(flaky, sleep=lambda s: None) == "ok" and len(calls) == 3
    K = [f"k{i}" for i in range(20000)]; r4, r5 = HashRing("ABCD"), HashRing("ABCDE"); moved = sum(r4.get(k) != r5.get(k) for k in K) / len(K); mod = sum(int(hashlib.md5(k.encode()).hexdigest(), 16) % 4 != int(hashlib.md5(k.encode()).hexdigest(), 16) % 5 for k in K) / len(K)
    c = LRU(2); c.put(1, 1); c.put(2, 2); c.get(1); c.put(3, 3); assert c.get(2) is None and c.get(1) == 1
    assert longest_unique("abcabcbb") == 3 and top_k([3, 1, 5, 9, 2], 2) == [9, 5] and min_speed([3, 6, 7, 11], 8) == 4 and shortest_path([[0, 0, 0], [1, 1, 0], [0, 0, 0]]) == 4
    assert course_order(4, [(1, 0), (2, 0), (3, 1), (3, 2)])[-1] == 3 and course_order(2, [(0, 1), (1, 0)]) == [] and edit_distance("kitten", "sitting") == 3
    record("software", ring_moved=moved, modulo_moved=mod)
