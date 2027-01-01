"""Byte-pair encoding: the algorithm behind most LLM tokenizers."""
from collections import Counter
from plot import record
# region bpe
def merge(ids, pair, new_id):
    out, i = [], 0
    while i < len(ids):
        if i + 1 < len(ids) and (ids[i], ids[i + 1]) == pair:
            out.append(new_id); i += 2
        else:
            out.append(ids[i]); i += 1
    return out

def train(text, n_merges):
    ids, merges = list(text.encode("utf-8")), {}
    for k in range(n_merges):
        pair, count = Counter(zip(ids, ids[1:])).most_common(1)[0]
        if count < 2: break
        merges[pair] = 256 + k                 # new token = most frequent neighbours
        ids = merge(ids, pair, 256 + k)
    return merges

def encode(text, merges):
    ids = list(text.encode("utf-8"))
    for pair, new_id in merges.items():        # replay merges in the order learned
        ids = merge(ids, pair, new_id)
    return ids

def decode(ids, merges):
    vocab = {i: bytes([i]) for i in range(256)}
    for (a, b), i in merges.items(): vocab[i] = vocab[a] + vocab[b]
    return b"".join(vocab[i] for i in ids).decode("utf-8", errors="replace")
# endregion
if __name__ == "__main__":
    import sys
    text = open(sys.argv[1]).read()[:120_000]
    m = train(text, 300); r = {}
    for name, s in {"English": "The king will speak to the people", "Hindi": "राजा लोगों से बात करेंगे", "Number": "1234567890"}.items():
        ids = encode(s, m); assert decode(ids, m) == s; r[name] = [len(s), len(s.encode()), len(ids)]
    record("bpe", sizes=r, pieces=[decode([i], m) for i in encode("The king will speak to the people", m)], compression=len(text.encode()) / len(encode(text, m)))
