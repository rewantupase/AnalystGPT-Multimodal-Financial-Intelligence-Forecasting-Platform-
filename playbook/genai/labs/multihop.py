"""Agentic retrieval: questions whose second clue is hidden inside the first answer."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from plot import *
rng = np.random.default_rng(3)
if __name__ == "__main__":
    N = 400; sy = "ba do ki lu me no ra si ta vo ze pi".split(); nm = lambda: "".join(rng.choice(sy, 4)); names = set()
    while len(names) < 3 * N: names.add(nm())
    names = list(names); co, pe, ci = names[:N], names[N:2*N], names[2*N:]; perm = rng.permutation(N); docs, meta = [], []
    for i in range(N): docs += [f"{co[i]} is a software company. Its chief executive is {pe[i]}.", f"{pe[i]} grew up in the town of {ci[i]} and studied physics.", f"The town of {ci[i]} is known for its {['river','castle','market','bridge'][i%4]} festival."]
    vec = TfidfVectorizer(token_pattern=r"\w+").fit(docs); M = vec.transform(docs); search = lambda q, k: (M @ vec.transform([q]).T).toarray()[:, 0].argsort()[::-1][:k]
    # region agentic
    def one_shot(question, k):
        return set(search(question, k))

    def agentic(question, hops, per_hop):
        """Search, read, pull out the new name, search again with it."""
        found, query, known = set(), question, set(words(question))
        for _ in range(hops):
            hits = search(query, per_hop); found |= set(hits)
            new = [w for w in words(docs[hits[0]]) if w in NAMES and w not in known]
            if not new: break
            known |= set(new); query = new[0]
        return found
    # endregion
    NAMES = set(names); words = lambda s: s.lower().replace(".", "").split(); R = {}
    Q = {1: lambda i: (f"Who is the chief executive of {co[i]}?", 3 * i), 2: lambda i: (f"Where did the chief executive of {co[i]} grow up?", 3 * i + 1), 3: lambda i: (f"What festival is held in the town where the chief executive of {co[i]} grew up?", 3 * i + 2)}
    for h, f in Q.items(): R[h] = {n: float(np.mean([f(i)[1] in g(f(i)[0]) for i in range(N)])) for n, g in (("one search, 6 results", lambda q: one_shot(q, 6)), ("one search, 30 results", lambda q: one_shot(q, 30)), ("3 small searches", lambda q: agentic(q, 3, 2)))}
    fig, ax = plt.subplots()
    for j, (n, c) in enumerate(zip(R[1], (A, O, B))):
        v = [100 * R[h][n] for h in R]; ax.bar(np.arange(3) + (j - 1) * .27, v, .24, color=c, label=n); [ax.text(x + (j - 1) * .27, q + 1.5, f"{q:.0f}", ha="center", fontsize=10) for x, q in enumerate(v)]
    ax.set_xticks(range(3), ["1 fact", "2 facts in a chain", "3 in a chain"]); ax.set(ylabel="Right passage found (%)", ylim=(0, 112)); ax.grid(axis="x", visible=False); ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(.5, 1), ncol=3, fontsize=10); save(fig, "multihop"); record("multihop", R=R)
