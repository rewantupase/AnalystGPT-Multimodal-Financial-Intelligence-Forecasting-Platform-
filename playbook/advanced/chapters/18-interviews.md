# Interviews and research skill
part: Get hired
blurb: What changes at this level, questions to practise, and work that gets noticed.

Advanced roles still test coding and basics, and then go *deep* in one place. Prep guides describe questions on batching for inference, how network links affect training speed, and putting an optimiser from a paper into a distributed framework. I found very little first-hand detail on research discussion rounds, so ask your recruiter.

## Common rounds

| Round | They want to see |
|---|---|
| **Estimate** | Memory, time and cost on a whiteboard |
| **Implement** | A ring, GQA, a sampler, a KV cache, from memory |
| **Debug** | Loss explodes at step 12,000. Now what? |
| **Paper** | Explain one, attack it, and extend it |
| **Research design** | Turn a vague idea into an experiment that could *fail* |

## Practise these sums

1. KV cache for a 32-layer model, 8 KV heads of size 128, 16-bit, 8,000 tokens? *2 × 32 × 8 × 128 × 2 × 8,000 ≈ 1.05 GB*
2. Adam training memory for 7 billion parameters in full precision? *112 GB, before activations*
3. Best single-stream speed for 13 GB of weights at 3.35 TB/s? *About 258 tokens a second*
4. Operations to train 7 billion parameters on 2 trillion tokens? *6 × 7e9 × 2e12 = 8.4e22*
5. On 1,000 GPUs at 400 trillion useful operations a second each? *2.1e5 seconds, about 2.4 days*

## Questions to practise aloud

> [!say] "Loss spikes at step 12,000. What now?"
> Roll back to the last good checkpoint and replay the same data, to see whether it repeats. If yes, look at that batch: broken text, or extreme lengths. If not, suspect hardware or chance. I'd look at gradient size and activation extremes by layer before the spike. Fixes, from mild to strong: skip the batch, tighter clipping, a lower rate, QK-norm or a better start. And I'd add an automatic check so that it isn't found by a person next time.

> [!say] "Critique a paper you like."
> Choose one you have rebuilt. Say what convinced you, the weakest comparison, what you'd run with one more week, and whether it has held up since. Real criticism of work you admire shows judgement.

> [!say] "How do you choose what to research?"
> I look for a question where either answer would change what we do. I check what's known, find the smallest experiment that could prove me wrong, and set a date to stop. If a day of work can kill the idea, that day comes first.

> [!say] "Your method beats the baseline by 0.5%."
> How many seeds, and how large is the spread? Was the baseline given equal tuning and compute? Does it hold on a second dataset and a second size? If all that stands, I'd ask whether it grows with scale, because a small gain that grows is interesting and one that shrinks is not.

## Work that gets noticed

- **A careful replication**, including what failed
- **A fix or feature** in PyTorch, vLLM, or a library you use
- **A clear explanation** of something hard, with your own figure
- **A small, true finding** with clean code and several seeds

Choose one. Finish it. Say exactly what is yours, and what you took from others.

## A last word

You will meet people who seem to know everything here. They do not. They know two folders deeply, and are honest about the rest. Do the same.
