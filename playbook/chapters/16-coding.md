# Coding patterns
part: Software
blurb: Ten patterns that cover most coding rounds, with a method for problems you have not seen.

Do not memorise 500 problems. Learn to spot about ten patterns.

| Clue in the question | Pattern | Usual cost |
|---|---|---|
| "Pair that sums to", "seen before?" | Hash map | O(n) |
| Sorted array, two ends | Two pointers | O(n) |
| "Longest substring or subarray that…" | Sliding window | O(n) |
| "Smallest X such that it works" | Binary search on the answer | O(n log range) |
| "Top k", "k closest" | Heap | O(n log k) |
| "Fewest steps" in a grid or graph | BFS | O(V + E) |
| "All combinations" | Backtracking | Exponential |
| "Must come before" | Topological sort | O(V + E) |
| "Next greater element" | Monotonic stack | O(n) |
| "How many ways", "min cost" with overlap | Dynamic programming | States × choices |

## Six to know cold

{{code:software.py#patterns}}

**How to see DP.** Ask: what is the smallest information I need about the past to decide now? That is your state. For edit distance it is "how much of each string have I used?" Write the plain recursion, notice repeated calls, cache them, then turn it into a table.

## What fast enough means

Roughly 10⁷ simple steps a second in Python.

| n up to | You can afford |
|---|---|
| 20 | O(2ⁿ) |
| 500 | O(n³) |
| 5,000 | O(n²), just |
| 1,000,000 | O(n log n) |

## The 40-minute script

1. **Repeat the problem** and ask about edges: empty? duplicates? negative? how large? (3 min)
2. **Work an example** by hand. (3 min)
3. **Say the brute force** and its cost. This is a safety net. (2 min)
4. **Improve it.** What work repeats? Can a map, sort or heap remove it? (5 min)
5. **Agree the plan** before typing. (1 min)
6. **Code**, saying what each part does. (15 min)
7. **Trace** your example, then an edge case. (6 min)
8. **State time and space.** (1 min)

Stuck? Say so usefully: "The slow part is finding the minimum each time. I want something that keeps it for me… a heap." Thinking aloud invites hints. Silence does not.

## AI-flavoured coding rounds

These come up for AI roles, and every one is solved in this book:

- Attention with a causal mask (Transformers)
- Top-k and top-p sampling, a KV cache (Inference)
- BPE merge (Transformers)
- BM25, reciprocal rank fusion, chunking (RAG)
- An agent loop with a limit (Agents)
- LRU cache, token bucket (next chapter)
- k-means and logistic regression in NumPy

> [!trap] If AI tools are allowed in the round
> Some companies now let you use an assistant. They are watching your judgement: do you give clear instructions, read what comes back, test it and catch the bug? Never submit a line you cannot explain. If you are unsure of the rules, ask.
