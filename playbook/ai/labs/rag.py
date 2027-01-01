"""Retrieval over 17 real papers: BM25, dense, hybrid, chunk size, and an ANN index."""
import glob, math, re, sys, time
from collections import Counter
import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import MiniBatchKMeans
from plot import *
# region bm25
tok = lambda s: re.findall(r"[a-z0-9]+", s.lower())

class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.tf = [Counter(tok(d)) for d in docs]
        self.len = np.array([sum(t.values()) for t in self.tf]); self.avg = self.len.mean()
        df, n = Counter(w for t in self.tf for w in t), len(docs)
        self.idf = {w: math.log(1 + (n - c + .5) / (c + .5)) for w, c in df.items()}  # rare = valuable
        self.k1, self.b = k1, b

    def scores(self, q):
        out = np.zeros(len(self.tf))
        for w in tok(q):
            if w not in self.idf: continue
            f = np.array([t[w] for t in self.tf])
            out += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.len / self.avg))
        return out
# endregion
# region rrf
def rrf(rankings, k=60):
    """Reciprocal rank fusion: combine lists by position, ignoring raw scores."""
    fused = Counter()
    for ranking in rankings:
        for pos, doc in enumerate(ranking): fused[doc] += 1 / (k + pos + 1)
    return [d for d, _ in fused.most_common()]
# endregion
# region chunk
def chunk(text, size, overlap=0.15):
    words, step = text.split(), max(1, int(size * (1 - overlap)))
    return [" ".join(words[i:i + size]) for i in range(0, max(1, len(words) - int(size * overlap)), step)]
# endregion
# (question, paper that holds the answer, regex that must appear in the chunk)
GOLD = [("How many days did the big translation model train on eight GPUs?", "attention", r"3\.5 days"),
 ("What BLEU score did the Transformer get on English to German?", "attention", r"28\.4"),
 ("Why are dot products divided by the square root of the key dimension?", "attention", r"extremely small gradients"),
 ("By how much can LoRA cut the number of trainable parameters versus GPT-3 full finetuning?", "lora", r"10,000"),
 ("How should model size and training tokens grow together?", "chinchilla", r"scaled equally|increased equally|doubling of model size"),
 ("How many tokens was Chinchilla trained on?", "chinchilla", r"1\.4 trillion"),
 ("What throughput gain does vLLM report over existing serving systems?", "vllm", r"2-4×|2-4x"),
 ("What fraction of KV cache memory is actually used by existing systems?", "vllm", r"20\.4%"),
 ("How often does GPT-4 as a judge agree with humans?", "judge", r"80%"),
 ("Do LLM judges prefer longer answers?", "judge", r"verbosity bias"),
 ("Do graders favour the answer shown first?", "judge", r"[Pp]osition bias"),
 ("How much faster is speculative decoding on T5-XXL?", "specdec", r"2X-3X"),
 ("Where in a long prompt do models lose information?", "lostmiddle", r"U-shaped|middle of"),
 ("What range of M is reasonable for HNSW?", "hnsw", r"from 5 to 48"),
 ("Can I finetune a 65B model on a single GPU?", "qlora", r"single 48GB|24GB|single GPU"),
 ("What is the 4-bit NormalFloat data type?", "qlora", r"NormalFloat"),
 ("How many diffusion timesteps were used?", "ddpm", r"T = 1000"),
 ("What reinforcement learning algorithm trained DeepSeek-R1?", "r1", r"GRPO"),
 ("Does the reward model need a separate critic?", "r1", r"critic"),
 ("What does beta control in direct preference optimization?", "dpo", r"β is a parameter|controlling the deviation"),
 ("How does ReAct reduce made-up facts?", "react", r"hallucinat"),
 ("How do you convert a multi-head checkpoint to grouped queries?", "gqa", r"mean.pool|checkpoint"),
 ("How does rotary embedding encode relative position?", "rope", r"relative position"),
 ("Which document index does the retrieval-augmented generator use?", "rag", r"Wikipedia")]
def build(texts, size):
    C, src = [], []
    for n, t in texts.items():
        c = chunk(t, size); C += c; src += [n] * len(c)
    return C, src
def evaluate(texts, size, ks=(1, 3, 5, 10)):
    C, src = build(texts, size); bm = BM25(C); tv = TfidfVectorizer(sublinear_tf=True, stop_words="english", ngram_range=(1, 2), min_df=2); M = tv.fit_transform(C)
    sv = TruncatedSVD(min(256, len(C) - 1), random_state=0); D = sv.fit_transform(M); D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-9
    R = {"BM25": [], "Dense": [], "Hybrid": []}
    for q, p, rx in GOLD:
        gold = {i for i, (c, s) in enumerate(zip(C, src)) if s == p and re.search(rx, c)}; assert gold, q
        v = sv.transform(tv.transform([q]))[0]; v /= np.linalg.norm(v) + 1e-9
        a, b = np.argsort(-bm.scores(q))[:50], np.argsort(-(D @ v))[:50]
        for n, r in (("BM25", a), ("Dense", b), ("Hybrid", rrf([a.tolist(), b.tolist()]))): R[n].append(next((i + 1 for i, d in enumerate(r) if d in gold), 10**6))
    return {n: {f"hit@{k}": float(np.mean([x <= k for x in r])) for k in ks} | {"mrr": float(np.mean([1 / x for x in r])), "ranks": [x if x < 1e6 else None for x in r]} for n, r in R.items()}, len(C)
if __name__ == "__main__":
    texts = {f.split("/")[-1][:-4]: open(f, errors="ignore").read() for f in glob.glob(sys.argv[1] + "/*.txt") if not re.search("mml|shakes", f)}
    res = {}
    for s in (60, 150, 300, 600): res[s] = evaluate(texts, s)
    r = res[150][0]; fig, ax = plt.subplots(); w = .26
    for i, (n, c) in enumerate(zip(r, (B, O, A))):
        v = [r[n][f"hit@{k}"] * 100 for k in (1, 3, 5, 10)]; ax.bar(np.arange(4) + (i - 1) * w, v, w * .9, color=c, label=n)
        for x, y in enumerate(v): ax.text(x + (i - 1) * w, y + 1.5, f"{y:.0f}", ha="center", fontsize=10)
    ax.set_xticks(range(4), ["top 1", "top 3", "top 5", "top 10"]); ax.set(ylabel="Questions with a correct chunk (%)", ylim=(0, 112)); ax.grid(axis="x", visible=False); ax.legend(frameon=False, ncol=3, loc="upper left"); save(fig, "retrieval")
    # IVF index: search only the nearest clusters. Clustered synthetic vectors.
    rng = np.random.default_rng(0); cen = rng.normal(size=(300, 64)); V = (cen[rng.integers(300, size=60000)] + rng.normal(0, 1.7, (60000, 64))).astype("f4"); V /= np.linalg.norm(V, axis=1, keepdims=True); Qs = V[:300] + rng.normal(0, .08, (300, 64)).astype("f4")
    truth = np.argsort(-(Qs @ V.T), 1)[:, :10]; km = MiniBatchKMeans(256, random_state=0, n_init=1).fit(V); lists = [np.where(km.labels_ == i)[0] for i in range(256)]; near = np.argsort(-(Qs @ km.cluster_centers_.T), 1); pts = []
    for np_ in (1, 2, 4, 8, 16, 32, 64):
        rec = scan = 0
        for i, q in enumerate(Qs):
            c = np.concatenate([lists[j] for j in near[i, :np_]]); top = c[np.argsort(-(V[c] @ q))[:10]]; rec += len(set(top) & set(truth[i])) / 10; scan += len(c) / len(V)
        pts.append((np_, 100 * scan / 300, 100 * rec / 300))
    fig, ax = plt.subplots(); ax.plot([p[1] for p in pts], [p[2] for p in pts], color=B, marker="o"); ax.set(xlabel="Share of database scanned (%)", ylabel="Recall@10 vs exact search (%)", ylim=(0, 104))
    for p in (pts[0], pts[3], pts[5]): ax.annotate(f"{p[0]} cluster{'s' * (p[0] > 1)}: {p[2]:.0f}%", p[1:], xytext=(10, -14), textcoords="offset points")
    save(fig, "ann"); record("rag", chunks={k: v[1] for k, v in res.items()}, sizes={k: {n: [round(x["hit@5"], 3), round(x["mrr"], 3)] for n, x in v[0].items()} for k, v in res.items()}, main=r, ann=pts)
