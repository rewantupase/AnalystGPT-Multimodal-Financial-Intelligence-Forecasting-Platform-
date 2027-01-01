# Agentic retrieval
part: Building agents
blurb: When one search cannot find the answer, because the second clue is inside the first.

Volume 1 covers the base: chunking, hybrid search, reranking. Learn that first. This chapter is about questions where one search is not enough.

*"Which festival is held in the town where Kimera's chief executive grew up?"* No single passage mentions both Kimera and the festival. You must find the boss, then the town, then the festival.

{{code:multihop.py#agentic}}

{{fig:multihop|400 invented companies, 1,200 passages. The last clue never shares a name with the question, so more results from one search do not help.}}

Even 30 results found nothing, while three tiny searches found it every time. This dataset is built to make the point, so real gaps are smaller. But the cause is real: **similarity search finds what looks like the question, not what follows from the answer.**

## Ways to search

| Approach | How | Cost |
|---|---|---|
| One shot | Embed, take the top few | Lowest |
| Rewrite | Turn the chat into a proper query | One small call |
| Break up | Split into sub-questions, in parallel | A few calls |
| **Agentic** | Search, read, decide, search again | Many calls |
| **Graph** | Extract people, places and links beforehand | Heavy preparation |

**GraphRAG** targets a different kind of question: "What are the main themes across all of this?" No passage contains that answer, so it groups related items and summarises the groups beforehand.

**No index at all.** For code and well-organised files, agents with plain `grep`, `find` and `open` do very well. Exact names matter, files change by the minute, and an index would go stale.

## Design for a searching agent

- Show titles, dates and sections, and let it open what it wants.
- Support filters: date, team, document type.
- Say when nothing was found, and suggest a change.
- Give it a search budget, and a clear right to say "I could not find this".
- Keep the evidence with each claim. Then check in code that the quote really appears in the source.

## Know when to stop

Both failures are common: stopping after the first plausible page, and searching forever. Ask for a stated check: *what would I still need to know to be sure?*

> [!say] "RAG or long context?"
> If everything fits and rarely changes, putting it in the window with caching is simplest. RAG wins when there's too much, when it changes often, when people have different permissions, or when I need to cite a source. They combine well: retrieve generously, then let a long window hold full documents and not fragments.
