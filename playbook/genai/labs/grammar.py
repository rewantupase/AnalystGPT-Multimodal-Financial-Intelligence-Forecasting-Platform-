"""Constrained decoding: a model that knows nothing still cannot produce invalid JSON."""
import json, re, numpy as np
from plot import record
# region grammar
# The shape we want: {"mood":"good"|"bad","score":0..9}
TOKENS = ['{', '}', '"mood"', '"score"', ':', ',', '"good"', '"bad"', 'Sure!', ' ', *"0123456789", '<end>']
NEXT = {"start": {'{': "key1"}, "key1": {'"mood"': "colon1"}, "colon1": {':': "value1"},
        "value1": {'"good"': "comma", '"bad"': "comma"}, "comma": {',': "key2"}, "key2": {'"score"': "colon2"},
        "colon2": {':': "value2"}, "value2": {d: "close" for d in "0123456789"}, "close": {'}': "done"}, "done": {'<end>': None}}

def generate(logits_fn, constrained):
    state, text = "start", ""
    for _ in range(40):
        logits = logits_fn(text)
        if constrained:                                      # forbid every token the grammar does not allow here
            allowed = [t in NEXT[state] for t in TOKENS]
            logits = np.where(allowed, logits, -np.inf)
        p = np.exp(logits - logits.max()); token = TOKENS[rng.choice(len(p), p=p / p.sum())]
        if token == '<end>': break
        text += token
        if constrained: state = NEXT[state][token]
    return text
# endregion
if __name__ == "__main__":
    rng = np.random.default_rng(0)
    def ok(s):
        try: d = json.loads(s); return isinstance(d, dict) and set(d) == {"mood", "score"} and d["mood"] in ("good", "bad")
        except ValueError: return False
    noise = lambda t: rng.normal(size=len(TOKENS))
    def decent(t):                                           # right token most of the time, chatty at times
        st = "start"; rest = t
        while rest and st:
            m = [k for k in NEXT[st] if rest.startswith(k)]
            if not m: break
            rest = rest[len(m[0]):]; st = NEXT[st][m[0]]
        z = rng.normal(size=len(TOKENS)); z[[TOKENS.index(k) for k in (NEXT[st] or {'<end>': 0})]] += 5.5; return z
    R = {n: [float(np.mean([ok(generate(f, c)) for _ in range(2000)])) for c in (False, True)] for n, f in (("random", noise), ("decent", decent))}; assert R["random"][1] == 1; record("grammar", **R, example=generate(noise, True))
