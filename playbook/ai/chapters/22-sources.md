# Sources
part: Get hired
blurb: What to read next, what was checked, and where every borrowed fact came from.

## If you only read five things

1. **Attention Is All You Need**, sections 3.1 to 3.3
2. **Mathematics for Machine Learning** (free book), part I
3. **AI Engineering** by Chip Huyen; the companion repo has free chapter summaries and over 1,000 links
4. **System Design Primer** on GitHub
5. Karpathy's **Neural Networks: Zero to Hero** videos

## Papers behind the chapters

I downloaded these and checked the figures quoted in this book against the text.

| Paper | Used for |
|---|---|
| [Attention Is All You Need](https://arxiv.org/abs/1706.03762) | Attention, √d scaling |
| [RoFormer (RoPE)](https://arxiv.org/abs/2104.09864) | Position |
| [GQA](https://arxiv.org/abs/2305.13245) | Grouped-query attention |
| [FlashAttention](https://arxiv.org/abs/2205.14135) | Fast exact attention |
| [Chinchilla](https://arxiv.org/abs/2203.15556) | Scaling laws |
| [LoRA](https://arxiv.org/abs/2106.09685) | Low-rank tuning |
| [QLoRA](https://arxiv.org/abs/2305.14314) | 4-bit tuning, memory figures |
| [DPO](https://arxiv.org/abs/2305.18290) | Preference loss |
| [DeepSeek-R1](https://arxiv.org/abs/2501.12948) | GRPO, reasoning |
| [DDPM](https://arxiv.org/abs/2006.11239) | Diffusion |
| [vLLM, PagedAttention](https://arxiv.org/abs/2309.06180) | KV cache waste, throughput |
| [Speculative decoding](https://arxiv.org/abs/2211.17192) | 2 to 3 times speedup |
| [RAG](https://arxiv.org/abs/2005.11401) | Original method |
| [HNSW](https://arxiv.org/abs/1603.09320) | Vector index, range of M |
| [Lost in the Middle](https://arxiv.org/abs/2307.03172) | Position in long prompts |
| [ReAct](https://arxiv.org/abs/2210.03629) | Agent loop |
| [MT-Bench, LLM as a judge](https://arxiv.org/abs/2306.05685) | Judge agreement and bias |

## Books and guides

- [Mathematics for Machine Learning](https://mml-book.github.io/), Deisenroth, Faisal and Ong
- [AI Engineering, companion repo](https://github.com/chiphuyen/aie-book), Chip Huyen
- [System Design Primer](https://github.com/donnemartin/system-design-primer), Donne Martin

## Things that change, checked December 2026

These came from search results, not from full reading, so open the original before you quote them.

- [MCP changelog, 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/changelog)
- [OWASP GenAI project](https://genai.owasp.org/) and [a write-up of the 2026 list](https://www.honeyhive.ai/learn/owasp-llm-top-10)
- [FinanceBench](https://arxiv.org/abs/2311.11944)
- Job posts: [3,449-post analysis](https://dev.to/gnana_6392e836fd500a957dc/ai-engineer-skills-companies-want-in-2026-3449-posting-analysis-5f9l), [1,000+ job descriptions](https://alexeyondata.substack.com/p/what-1000-job-descriptions-reveal)
- Interview format: [techinterview.org](https://www.techinterview.org/post/3233476824/ai-engineer-interview-rag-agents-evals/), [Penn Career Services](https://careerservices.upenn.edu/blog/2026/06/25/45-ai-engineer-interview-questions-answers-2026-guide/)

## Photographs

"Flower" by vultilion and "China" by danielbuechele, both [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), distributed with scikit-learn. Cropped and processed here to show noise, patches and edges.

## Limits of this book

- Latency figures, starting settings and rules of thumb without a source are working experience in the field, not measurements. Test them.
- The GPT, retrieval and agent labs are small teaching versions.
- Short code blocks without a file name (the prompt, schema, async and SQL examples) show a pattern and were not part of the lab run.
- Model names, prices and laws change quickly. Look them up on the day.
