# Sources
part: Ship it
blurb: Papers, specifications and articles behind this volume, and its limits.

## Read these in full

- Anthropic: [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- [MCP specification, 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/changelog) (read from its GitHub source)
- [OWASP Top 10 for Agentic Applications](https://genai.owasp.org/resource/owasp-top-10-for-agentic-application) (names taken from summaries)

## Papers checked

| Topic | Papers |
|---|---|
| Agents | [ReAct](https://arxiv.org/abs/2210.03629), [Reflexion](https://arxiv.org/abs/2303.11366), [CodeAct](https://arxiv.org/abs/2402.01030), [SWE-agent](https://arxiv.org/abs/2405.15793), [Agentless](https://arxiv.org/abs/2407.01489), [Why do multi-agent LLM systems fail?](https://arxiv.org/abs/2503.13657) |
| Benchmarks | [SWE-bench](https://arxiv.org/abs/2310.06770), [τ-bench](https://arxiv.org/abs/2406.12045), [OSWorld](https://arxiv.org/abs/2404.07972), [WebArena](https://arxiv.org/abs/2307.13854) |
| Memory and retrieval | [MemGPT](https://arxiv.org/abs/2310.08560), [Generative Agents](https://arxiv.org/abs/2304.03442), [GraphRAG](https://arxiv.org/abs/2404.16130), [Lost in the Middle](https://arxiv.org/abs/2307.03172) |
| Prompts and cost | [DSPy](https://arxiv.org/abs/2310.03714), [FrugalGPT](https://arxiv.org/abs/2305.05176), [LLM as a judge](https://arxiv.org/abs/2306.05685), [Guided generation](https://arxiv.org/abs/2307.09702) |
| Security | [AgentDojo](https://arxiv.org/abs/2406.13352), [CaMeL](https://arxiv.org/abs/2503.18813) |
| Media | [Classifier-free guidance](https://arxiv.org/abs/2207.12598), [Latent diffusion](https://arxiv.org/abs/2112.10752), [DiT](https://arxiv.org/abs/2212.09748), [ControlNet](https://arxiv.org/abs/2302.05543), [Whisper](https://arxiv.org/abs/2212.04356) |

Other pages, read as search summaries only: [prompt caching prices](https://platform.claude.com/docs/en/about-claude/pricing), [A2A 1.0](https://aaif.io/blog/a2a-v1-0-a-builder-s-guide-part-1-discovery-tasks-and-clients), [cascade or speech-to-speech](https://deepgram.com/learn/speech-to-speech-vs-cascade-voice-agent-architecture), [voice latency test](https://huggingface.co/blog/dvalle08/voice-agent-latency-playbook), [interview formats](https://www.tryexponent.com/blog/ai-engineer-interview-questions).

## Limits

- No commercial model was called. Agent labs use scripted models, so they prove the surrounding code and not how clever any model is.
- Voting, cascade, cost and evaluation charts are simulations. Their assumptions are in the code.
- The multi-step search data is invented and deliberately clean.
- Benchmark scores are from the original papers and are old. Look up current ones.
- This field moves monthly. Check anything with a version number.
