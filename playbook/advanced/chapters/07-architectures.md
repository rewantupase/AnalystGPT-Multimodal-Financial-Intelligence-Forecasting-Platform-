# Long context and state space models
part: New designs
blurb: RoPE, attention's real cost, Mamba's trick, and why current models mix both.

Attention compares everything with everything. Twice the length, four times the work. And the cache grows forever. This chapter is about living with that, or escaping it.

## Where am I? Rotary positions

Attention alone cannot see order. **RoPE** turns each query and key by an angle that depends on its position. When two are compared, only the *difference* between angles remains, so the model sees distance. To stretch a model to longer inputs, slow the turning (YaRN and similar), then train a little more.

## Making attention cheaper

| Idea | How | Price |
|---|---|---|
| **FlashAttention** | Same maths, far less memory traffic | None. Use it always |
| **Sliding window** | Look at the last few thousand | Far facts only through layers |
| **Sparse** | Learn which blocks to look at | Complexity |
| **Ring attention** | Spread the sequence over GPUs | Hardware |
| **Linear attention** | Keep a running summary | Weaker exact recall |

StreamingLLM found that models park spare attention on the *first* few tokens. Throw those away, and a sliding window breaks. Keep them, and it ran to 4 million tokens. Running on is not the same as remembering, though: it still sees only the window.

## State space models

Go back to the RNN idea: a fixed-size memory. But make the update **linear**, and something lovely happens. The same calculation can be done three ways:

{{code:ssm.py#ssm}}

The lab proves that all three give the same answer. So you can *train* in parallel like a transformer and *generate* step by step with constant memory, like an RNN.

{{fig:ssm|How much of a past input remains. Keep 0.9 of memory per step and half is gone in 7 steps. Keep 0.999, and it takes 693.}}

- **S4** chose the decay rates with care, so memory reaches thousands of steps.
- **Mamba** made the rates depend on the *input*: remember this, ignore that. That breaks the fixed filter, and the third method, the scan, saves it. It reported results up to million-length sequences.

## The catch, and the answer

A fixed-size memory cannot hold everything. Ask for an exact phone number from 50 pages ago and it may be gone. Attention can simply look.

So many recent open models are **hybrids**: mostly linear or state space layers, and a full attention layer now and then, for example three to one. Others went back to full attention after trying. As of 2026 there is no settled winner, so be careful with anyone who says there is.

## Is the long context real?

"Supports one million tokens" means it *runs*. Test with your own work: facts at many depths, two facts that must be combined, similar distractors, and questions whose answer is absent. Single-fact "needle" tests are far too easy.

> [!say] "Will Mamba replace transformers?"
> I doubt a clean replacement. State space layers have linear cost and constant memory, which is great for long streams, audio and small devices. But a fixed-size state loses exact details, and attention is very good at looking those up. That's why many current designs mix them. For a new project I'd use a proven transformer, unless long inputs or memory are the main problem.
