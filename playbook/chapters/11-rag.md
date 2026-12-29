# RAG
part: AI engineering
blurb: Chunking, keyword and vector search, reranking, and why your first version gets it wrong.

A model knows what was in its training data. It does not know your documents, or yesterday. Retrieval-augmented generation is an open-book exam: find the right pages, then answer from them.

```dia
a 0 0 Documents
b 1 0 Parse + clean
c 2 0 Chunk
d 3 0 Index|vectors + keywords
q 0 2 Question
r 1 2 *Retrieve|top 50
k 2 2 Rerank|keep 5
g 3 2 Generate|with citations
a > b
b > c
c > d
q > r
d > r : search
r > k
k > g
```
caption: Documents to Index runs when files change. Question to Generate runs every time someone asks.

## Chunking

{{code:rag.py#chunk}}

Small chunks are precise but lose their surroundings. Large chunks keep context but dilute the signal and cost tokens. Start around 300 to 500 tokens with 10 to 20% overlap, split at headings and paragraphs, and never through a table.

Two upgrades with high return:
- **Add context to each chunk** before indexing: document title, section, date. "Revenue rose 12%" is useless without *whose* and *when*.
- **Search small, return big**: match on small chunks, but hand the model the parent section.

## Two ways to search

**Keyword search (BM25)** scores shared words. Rare words count more, repeated words have diminishing returns, and long documents are penalised.

{{code:rag.py#bm25}}

**Dense search** embeds the question and the chunks and compares directions. It finds "car" when you ask for "automobile", but can miss exact codes such as "ERR-4012" or a ticker.

**Hybrid** uses both. Their scores are on different scales, so combine *positions*:

{{code:rag.py#rrf}}

## I measured it, and the popular answer lost

I indexed the 17 papers behind this book (1,552 chunks of 150 words) and wrote 24 questions with checkable answers.

{{fig:retrieval|Share of questions with a correct chunk in the top k. BM25 led at the top. My dense model here is a simple one (TF-IDF with SVD), not a modern neural embedding.}}

Every blog says hybrid wins. Here it did not at top 1 or top 5, because the dense half was weak and dragged the mix down. A neural embedding model would very likely change this picture. The lesson is not "BM25 is best". It is: **always run BM25 as a baseline, and measure on your own data.**

Chunk size mattered more than search method:

| Words per chunk | 60 | 150 | 300 | 600 |
|---|---|---|---|---|
| BM25, hit in top 5 | 63% | 71% | 92% | 96% |
| Hybrid, hit in top 5 | 46% | 67% | 83% | 88% |

Read that with care. Five 600-word chunks hold ten times the text of five 60-word ones, so of course they contain the answer more often. A fair test fixes the *total tokens* sent to the model. Interviewers love it when you spot this. And with 24 questions, one question is 4 points, so small gaps mean nothing.

## Vector indexes: trade a little accuracy for a lot of speed

Comparing against 10 million vectors one by one is too slow. Approximate indexes look only where the answer probably is.

- **IVF**: group vectors into clusters; search only the closest few.
- **HNSW**: a layered graph. Long jumps on top, short steps below, like taking a motorway and then local streets. Fast with high recall, but uses a lot of memory.

{{fig:ann|A simple IVF index over 60,000 deliberately hard synthetic vectors. Searching 32 of 256 clusters scans 11% of the data and finds 77% of the true top 10. Real embeddings usually cluster better than this.}}

HNSW has three dials: **M** (links per node; the paper suggests 5 to 48), **efConstruction** (build effort) and **efSearch** (query effort; raise it for recall).

If you have under a million vectors and already run PostgreSQL, **pgvector** is usually enough. One system to back up, and SQL filters come free.

**Filters matter.** Apply tenant and permission filters *inside* the search. Filter afterwards and you may get nothing back, or leak another customer's data.

## Reranking

Retrieval is quick and rough. A **cross-encoder** reads question and chunk *together* and scores the pair. It is far more accurate and far too slow for millions, so use it on the top 50. This is often the best single upgrade to a working system.

## Fixing questions

- **Rewrite with history**: "what about last year?" becomes "What was ACME's 2024 gross margin?"
- **Split** compound questions and search each part.
- **HyDE**: have the model draft a fake answer and search with that, because answers look more like documents than questions do.
- **Agentic retrieval**: give the model a search tool and let it look, read, and look again. Better on multi-step questions; slower and less predictable.

## Debugging: find which half broke

```dia
a 0 0 Wrong answer
b 1 0 *Was the right chunk|in the index?
c 2 0 Was it retrieved?
d 3 0 Did the model|use it?
b1 1 1 Fix parsing,|chunking
c1 2 1 Fix search,|add reranker
d1 3 1 Fix prompt, order,|less noise
a > b
b > c : yes
c > d : yes
b > b1 : no
c > c1 : no
d > d1 : no
```
caption: Never start by editing the prompt. Check these in order.

> [!say] "Your RAG gives a wrong answer though the right document exists."
> I'd split retrieval from generation. First, is the text actually in the index and readable? PDF tables often aren't. Second, is the right chunk in the top 50, and does it survive reranking? If not, I'd look at vocabulary mismatch, chunk boundaries and filters. Third, if it was in the prompt, I'd look for conflicting or outdated passages and an unclear instruction. Then I'd add the case to the eval set so it can't return quietly.

> [!trap] "Context windows are huge now, so RAG is dead"
> For one contract, do paste it all in; it is simpler. For a million documents you cannot. Even when it fits, you pay for every token on every question, and you still need permissions, freshness and citations. Long context changes *how much* you retrieve, not whether.

**GraphRAG** builds a graph of entities and relations. It helps with "how are these connected?" and "summarise the themes across everything". It is costly to build and keep fresh, so reach for it only after plain retrieval fails on such questions.
