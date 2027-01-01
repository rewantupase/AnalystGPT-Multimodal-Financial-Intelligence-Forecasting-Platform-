# Fast inference
part: Big machines
blurb: Attention variants, paging, guessing ahead, quantising and splitting the work.

Generation has two phases with opposite needs:

| | Prefill (read the prompt) | Decode (write) |
|---|---|---|
| Work | All tokens together | One at a time |
| Limited by | Compute | **Memory speed** |
| User feels | Time to first token | Speed of typing |

## A smaller cache

Each past token stores keys and values in every layer. Ways to shrink this:

| Name | Idea | Cache |
|---|---|---|
| Multi-head | Each head has its own | 100% |
| **Grouped-query (GQA)** | 4 to 8 heads share | 12 to 25% |
| Multi-query | All share one | Smallest, some loss |
| **Latent (MLA)** | Store a compressed vector, expand when used | Very small; DeepSeek |
| Sliding window | Only recent tokens | Constant |

## Paging: waste nothing

Before vLLM, servers reserved room for the longest possible reply. Its authors measured that only 20% to 38% of that memory held anything useful. **PagedAttention** hands out small blocks when needed, as an operating system does, and shares blocks between requests with the same start. Throughput rose 2 to 4 times.

**Continuous batching**: when one reply ends, a new request takes its place at the next step. Nobody waits for the longest.

## Guess ahead: speculative decoding

A small model drafts 4 tokens. The large one checks all four **in one pass**, since reading is cheap. Keep those it agrees with.

With the right accept rule, output follows *exactly* the large model's distribution. It is not an approximation. If each guess is accepted with probability a, and you draft k:

$$tokens per large pass = (1 − a<sup>k+1</sup>) ÷ (1 − a)$$

| Accept rate | k = 4 |
|---|---|
| 50% | 1.9 |
| 70% | 2.8 |
| 90% | 4.1 |

The original papers report speed-ups of 2 to 2.5 times or so. **At high load it can hurt**, since spare compute is what you are spending. Medusa adds extra heads to the large model to do the guessing, so no second model is needed.

## Fewer bits

| Method | Idea |
|---|---|
| **GPTQ** | Round one column at a time, adjusting the rest to make up for it. 175 billion parameters in about 4 GPU hours |
| **AWQ** | About 1% of weights matter most. Scale to protect them |
| **SmoothQuant** | Move extreme values from activations into weights, so both fit 8 bits |
| **KV quantisation** | Compress the cache too |

Test on *your* task, particularly maths, code, long inputs and less common languages. Averages hide damage.

## Split the phases

A long prompt arriving freezes everyone's typing. Answers:

- **Chunked prefill**: read it in slices, between decode steps.
- **Disaggregation**: some GPUs only read, others only write, and the cache is sent across. DistServe reported up to 7.4 times more requests within its time limits.

```dia
a 0 0 Request
b 1 0 Router|same prefix, same GPU
c 2 0 Prefill GPUs|compute
d 3 0 *Decode GPUs|memory
e 4 0 Stream
a > b
b > c
c > d : cache
d > e
```
caption: Send requests with the same start to the same place, and reading is skipped.

## In what order?

Measure. Then: good serving engine, prefix caching, 8-bit or 4-bit, batch limits that suit your time targets, speculative decoding if load is low, disaggregation at large scale. Report **goodput**: requests per second *that met the time limit*.

> [!say] "First token takes 4 seconds. Typing speed is fine."
> So it's the prefill or the queue. I'd split those first. If it's the queue, add capacity or limit batch size. If it's the prefill, check prompt length and the prefix-cache hit rate, because one changing value at the top can destroy it. Then shorten prompts, chunk long ones so they don't block others, or use separate prefill machines. Quantising weights would mainly help decoding, so it isn't my first move.
