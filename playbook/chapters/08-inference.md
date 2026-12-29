# Inference engineering
part: Language models
blurb: KV cache, batching, quantisation and GPU sizing. How to make models fast and cheap.

Training happens once. Inference happens on every request, forever. This chapter is where you save real money, and few candidates know it well.

## Two phases with different limits

```dia
a 0 0 Prefill|read the whole prompt|in parallel
b 1 0 First token
c 2 0 *Decode|one token at a time
a > b : limited by compute
b > c : limited by memory speed
```
caption: Long prompts hurt the time to first token. Long answers hurt the total.

- **TTFT**, time to first token: what users feel as "is it working?"
- **TPOT**, time per output token: how fast text streams.
- **Throughput**: total tokens per second across everyone. This sets your cost.

Total latency ≈ TTFT + (output tokens × TPOT).

**Why is decode limited by memory?** Every new token must read all the weights from GPU memory. A useful ceiling is: tokens per second ≤ memory bandwidth ÷ model size. An 8B model in 16-bit is 16 GB. At 3.35 TB/s (an H100 SXM), one user cannot exceed about 209 tokens per second. Quantise to 4-bit and the ceiling is about four times higher.

## KV cache: do not redo old work

Keys and values of earlier tokens never change, so store them. Then each step processes one new token and not the whole sequence.

{{fig:kvcache|Measured on the small Shakespeare GPT. Same output, checked in the lab. Without the cache, every token re-reads everything before it.}}

The price is memory:

$$bytes per token = 2 × layers × KV heads × head size × bytes per number$$

For a Llama-3-8B shape (32 layers, 8 KV heads, head size 128, 16-bit) that is 2 × 32 × 8 × 128 × 2 = **128 KB per token**, or 1 GB for an 8,192-token conversation. With 60 such users you need 60 GB for the cache alone, more than the model itself. This is why grouped-query attention matters.

**Size it yourself:** {{widget:vram}}

**Paged attention**, from the vLLM paper, stores the cache in small blocks like virtual memory. The paper found existing systems used only 20.4% to 38.2% of their cache memory for actual tokens, and reported 2 to 4 times the throughput after fixing it.

**Prefix caching** reuses the cache when many requests start the same way. So put stable content first (system prompt, tools, examples) and changing content last. A timestamp at the top of your prompt quietly destroys this.

## Continuous batching

GPUs are efficient when many requests run together. But answers differ in length. Static batching makes everyone wait for the longest. Continuous batching gives a freed slot to the next request immediately.

{{fig:batching|Each bar is one request. With 400 simulated requests and 16 slots, static batching kept slots 26% busy and continuous 86%, finishing 3.3 times sooner.}}

## Quantisation: fewer bits per weight

{{code:gpt.py#quant}}

{{fig:quant|The same trained model with weights rounded to fewer bits. Orange marks a loss more than 0.05 above the original.}}

{{quant_text}}

Real 4-bit methods such as **GPTQ** and **AWQ** are smarter than this simple rounding, and protect the weights that matter most. Rules of thumb: 8-bit is nearly free, 4-bit usually costs a little, and below 4 you must check carefully. Always check on *your* task, since long reasoning and rare languages tend to suffer first.

## Speculative decoding

A small draft model proposes several tokens; the large one checks them all in one pass. Agreement gives several tokens for the price of one.

{{code:serving.py#spec}}

It is not an approximation. In 200,000 trials, the output frequencies matched the big model's distribution to within 0.6 percentage points, with 80% of proposals accepted. The original paper reports 2 to 3 times faster on T5-XXL with identical outputs. It helps most when the GPU has spare compute, so gains shrink at high load.

## Sampling

{{code:serving.py#sample}}

{{widget:sampling}}

| Task | Setting |
|---|---|
| Extraction, classification, code | Temperature 0 to 0.2 |
| Chat | 0.6 to 0.8 with top-p 0.9 to 0.95 |
| Brainstorming | 0.9 to 1.1 |

Some reasoning models fix or ignore these settings, so check your provider's documentation. Temperature 0 is also *not* a guarantee of identical output: batching and floating-point order can change a close call.

## Queues: why 90% busy feels broken

{{fig:queue|Standard single-server queue formula. Past about 80% utilisation, waiting explodes, and the slowest users suffer first.}}

Plan for 60 to 70% at peak. Going from 90% to 95% busy doubles the wait.

> [!real] Making a slow LLM feature fast, in order
> 1. Measure TTFT and TPOT separately. Trace the whole request; retrieval may be the slow part.
> 2. Stream the output. Perceived speed improves at once.
> 3. Ask for shorter answers. Output tokens are the slow, expensive ones.
> 4. Move stable text to the front for prefix caching.
> 5. Route easy requests to a smaller model.
> 6. Run independent calls in parallel.
> 7. If self-hosting: continuous batching, quantisation, then speculative decoding.

> [!say] "How would you serve a 70B model?"
> First the numbers. 16-bit weights are 140 GB, so more than one 80 GB GPU; 4-bit is 35 GB and fits on one with room for cache. Cache is about 320 KB a token for that shape, so 8K contexts cost 2.5 GB each. I'd ask for concurrency, context length and latency targets, start with an engine such as vLLM at 4 or 8-bit, check quality on our eval set, and load-test for p95 TTFT before adding tensor parallelism.
