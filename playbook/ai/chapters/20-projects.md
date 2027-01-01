# Projects that get interviews
part: Get hired
blurb: Three projects, how to present them, and a CV that survives a ten-second read.

A hiring manager gives your GitHub about a minute. A tutorial chatbot looks like everyone else's. What stands out is evidence that you *measured* something and made a decision because of it.

## Fix this first

Right now the AnalystGPT repository holds a README and a diagram, and no application code. On a CV that is a risk: someone will open it. Until the parts exist, label it "design, in progress". Then build stage 1 from the last chapter. **A small thing that works beats a large diagram.**

## Three projects are enough

| Project | Shows | Must include |
|---|---|---|
| **Filing Q&A** (AnalystGPT stage 1) | RAG, evals | 100 graded questions, results table, citations, public link |
| **An agent that does a real job** | Tools, safety, testing | Step limits, tests with a fake model, cost per task, failure list |
| **Something under the hood** | You understand models | LoRA fine-tune with before and after, or a load test of a self-hosted model |

Choose problems you know: a relative's shop, a local language, your college. You will have better questions, better test data and a better story.

## The README that works

1. One sentence: what it does and for whom.
2. A 30-second GIF and a live link.
3. **A results table.**
4. One diagram of what *exists*.
5. Three decisions, with the option you rejected and why.
6. What does not work yet.
7. How to run it in one command.

An example of the table, with made-up numbers to show the format:

| Version | Recall@5 | Correct | p95 time | Cost per 1,000 |
|---|---|---|---|---|
| Vectors only | 0.61 | 58% | 2.1 s | $4.10 |
| + BM25 | 0.74 | 66% | 2.2 s | $4.10 |
| + reranker | 0.83 | 74% | 2.6 s | $4.60 |
| 8 → 4 chunks | 0.81 | 75% | 1.9 s | $2.70 |

## CV bullets

Pattern: **did what, using what, with what measured result.** Only use numbers you can defend under questioning.

- Weak: "Worked on a RAG chatbot using LangChain and Pinecone."
- Strong: "Built document Q&A over 1,200 filings; raised recall@5 from 0.61 to 0.83 with hybrid search and reranking, measured on 100 hand-labelled questions."

The second is also only an example. Replace every figure with yours.

One page. Links that work. Skills you could be questioned on for five minutes each, and nothing else. Match the words in the job post where they are true of you.

## Getting seen

- **Referrals** beat cold applications. Message engineers, not only recruiters: mention something specific they built, link one relevant project, ask one question.
- **Write one post per project** about a problem and what you measured. "Why hybrid search made my results worse" is a post people read.
- **Contribute** to a tool you use. A documentation fix or a reproduced bug counts.
- **Apply widely and track it.** No replies after 40 applications means the CV is the problem. Interviews but no offers means practice is.

**Titles vary**: AI engineer, applied AI engineer, ML engineer, LLM engineer, forward-deployed engineer, GenAI developer. Read the duties, not the title.
