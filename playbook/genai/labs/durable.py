"""An agent loop that survives crashes, respects a budget, and asks before doing harm."""
import json, pathlib, tempfile
from plot import record
# region durable
class Crash(Exception): pass

class Journal:
    """Write down every finished step. After a crash, read the answers back and do not redo the work."""
    def __init__(self, path):
        self.path = pathlib.Path(path); self.done = {}
        if self.path.exists():
            for line in self.path.read_text().splitlines():
                e = json.loads(line); self.done[e["key"]] = e["value"]

    def step(self, key, work):
        if key in self.done: return self.done[key]          # replay
        value = work()
        with self.path.open("a") as f: f.write(json.dumps({"key": key, "value": value}) + "\n"); f.flush()
        self.done[key] = value
        return value

def run_agent(model, tools, journal, approve, max_steps=10, max_cost=1.0):
    history, cost = [], 0.0
    for n in range(max_steps):
        move = journal.step(f"{n}:think", lambda: model(history)); cost += move["cost"]
        if "answer" in move: return {"status": "done", "answer": move["answer"], "cost": cost}
        if cost > max_cost: return {"status": "stopped", "why": "budget", "cost": cost}
        fn, risky = tools[move["tool"]]
        if risky and not journal.step(f"{n}:approve", lambda: approve(move)):
            history.append({"move": move, "seen": "The user said no. Offer another way."}); continue
        seen = journal.step(f"{n}:act", lambda: fn(**move["args"], request_id=f"run1:{n}"))
        history.append({"move": move, "seen": seen})
    return {"status": "stopped", "why": "too many steps", "cost": cost}
# endregion
class Bank:
    """The outside world. Same request_id twice = same refund, once."""
    def __init__(s): s.seen = {}; s.calls = 0
    def refund(s, amount, request_id): s.calls += 1; s.seen.setdefault(request_id, amount); return f"refunded {amount}"
def model(h): s = len(h); return [{"tool": "look", "args": {}, "cost": .1}, {"tool": "refund", "args": {"amount": 40}, "cost": .1}, {"answer": "Refunded 40.", "cost": .1}][s]
if __name__ == "__main__":
    d = pathlib.Path(tempfile.mkdtemp()); T = lambda b: {"look": (lambda request_id: "order is late", False), "refund": (b.refund, True)}; b = Bank(); assert run_agent(model, T(b), Journal(d / "a"), lambda m: True)["status"] == "done"; n = 0
    for when in ("before", "after"):                 # crash on every step, before or after it is written down
        for k in range(6):
            b, p = Bank(), d / f"{when}{k}"; j = Journal(p); real = j.step; c = [0]
            def step(key, work):
                if when == "before" and c[0] == k: v = work(); raise Crash
                v = real(key, work)
                if when == "after" and c[0] == k: raise Crash
                c[0] += 1; return v
            j.step = step
            try: run_agent(model, T(b), j, lambda m: True)
            except Crash: n += 1
            r = run_agent(model, T(b), Journal(p), lambda m: True); assert r["status"] == "done" and sum(b.seen.values()) == 40, (when, k)
    b = Bank(); h = {"n": 0}
    def polite(hh): return {"answer": "ok", "cost": .1} if hh and "no" in hh[-1]["seen"] else {"tool": "refund", "args": {"amount": 40}, "cost": .1}
    run_agent(polite, T(b), Journal(d / "z"), lambda m: False); assert not b.seen; loop = lambda hh: {"tool": "look", "args": {}, "cost": .3}; assert run_agent(loop, T(b), Journal(d / "y"), None)["why"] == "budget"; record("durable", crashes=n)
