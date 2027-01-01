# GPUs, memory and speed
part: Big machines
blurb: Why most AI work waits for memory, and sums you can do on paper.

A GPU has thousands of small calculators and one problem: **feeding them**.

```dia
a 0 0 *Calculators|huge speed
b 1 0 On-chip memory|tiny, fastest
c 2 0 HBM|80-192 GB, terabytes/s
d 3 0 Other GPUs|NVLink, 1-2 TB/s
e 4 0 Other machines|network, 50 GB/s
a > b
b > c
c > d
d > e
```
caption: Each step away from the calculators is larger and slower. Good systems keep work close.

| | H100 (SXM) | B200 (SXM) |
|---|---|---|
| Memory | 80 GB | 180 to 192 GB, by source |
| Memory speed | 3.35 TB/s | 8 TB/s |
| Link to other GPUs | 0.9 TB/s | 1.8 TB/s |
| 8-bit operations a second | about 2,000 trillion | about 4,500 trillion |

(From published spec tables. Check the vendor's datasheet before you buy.)

## The one idea: compute-bound or memory-bound

Count the operations done for each byte loaded. That is **intensity**.

$$time = the larger of: operations ÷ compute speed, bytes ÷ memory speed$$

An H100 can do about 600 8-bit operations for each byte it loads. Work with lower intensity leaves calculators idle. This picture is called the **roofline model**.

| Work | Intensity | Limited by |
|---|---|---|
| Large matrix × large matrix (training, reading a prompt) | High | Compute |
| Matrix × one vector (writing one token) | About 2 | **Memory** |
| Adding, norms, activations | Below 1 | Memory |

**So writing tokens is slow because of memory, not maths.** Each new token needs all the weights to be read once.

## Sums to do on paper

**Fastest possible single reply.** A 70-billion-parameter model in 8 bits is 70 GB. At 3.35 TB/s:

$$3,350 ÷ 70 ≈ 48 tokens a second, at best$$

Batching 50 users reads the weights once for everyone, which is why batching is nearly free until memory fills.

**Memory for the KV cache**, per token:

$$2 × layers × KV heads × head size × bytes$$

With 80 layers, 8 KV heads, size 128, 2 bytes: **about 0.33 MB a token**. A 100,000-token chat needs 33 GB.

**Training operations**: about **6 × parameters × tokens**. Two for the forward pass, four for the backward.

**Memory to train with Adam**: about 16 bytes per parameter in full precision, before activations.

### Try it

{{widget:train}}

The efficiency number is how much of the advertised speed you really get. Real training runs often land at 30% to 50%.

## Number formats

| Format | Bits | Use |
|---|---|---|
| float32 | 32 | Optimiser state, sums |
| bfloat16 | 16 | The normal choice for training. Same range as float32, less detail |
| float16 | 16 | Small range; needs loss scaling |
| FP8 | 8 | Training with care. DeepSeek-V3 used it |
| INT8, INT4, FP4 | 8, 4 | Inference |

## Finding the bottleneck

1. Is the GPU waiting for *data*? Look at gaps between steps.
2. Then *compute or memory*? Compare achieved with possible operations.
3. Then *communication*? Look at time inside all-reduce.
4. Fix the largest. Measure again.

`nvidia-smi` showing 100% only means *something* was running. A GPU waiting for memory also says 100%. Use a real profiler.

**Do you need to write kernels?** Rarely. `torch.compile`, and libraries such as FlashAttention, cover most needs. FlashAttention won by *moving less memory*, and not by doing less maths.

> [!say] "Why does batching help generation so much?"
> Generating a token means streaming all the weights from memory for very little arithmetic, so one user leaves the compute units mostly idle. With a batch, the weights are read once and used for every sequence. Throughput rises almost in line until compute saturates, or KV cache memory runs out, which is usually first. Each user's speed falls somewhat, so there's a trade-off to set.
