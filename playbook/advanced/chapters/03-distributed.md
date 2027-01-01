# Training on many GPUs
part: Big machines
blurb: Split the data, the layers, the matrices or the weights. Tested to give identical answers.

One GPU cannot hold a large model, or finish in your lifetime. There are four ways to split.

```dia
a 0 0 *Data|same model, different examples
b 1 0 Sharded|weights spread out, fetched when needed
c 0 1 Tensor|each matrix cut in pieces
d 1 1 Pipeline|each GPU holds some layers
```
caption: Large runs combine them: tensor inside a machine, pipeline between, data across everything.

| | Splits | Talks | Good when |
|---|---|---|---|
| **DDP** | Data | Gradients, once a step | The model fits on one GPU |
| **FSDP, ZeRO** | Data and weights | Weights and gradients, each layer | It does not fit; simplest next step |
| **Tensor parallel** | Each matrix | Every layer, twice | Fast links inside one machine |
| **Pipeline** | Layers | Between stages | Across machines |
| **Context** | The sequence | Attention blocks | Very long inputs |

## The ring: how gradients are added

With six GPUs, sending everything to one leader would choke it. So each cuts its gradient into six parts, and passes parts around a ring. First pass: add. Second pass: copy.

{{code:parallel.py#ring}}

Each GPU sends 2 × (n − 1)/n × the gradient's size. For 1,200 numbers and 6 GPUs, that is **2,000**. Nearly the same for 6 GPUs or 6,000. That is the beauty of it.

Run a thousand machines and the trouble becomes *waiting*: one slow machine holds up everybody.

## Cutting a matrix

{{code:parallel.py#tp}}

Megatron's trick: cut the first matrix of a pair by **columns**, and the second by **rows**. The pieces fit together, and you talk only *once*, at the end. The lab checks that the answer equals the uncut version.

## Sharding: FSDP

Each GPU keeps only its slice of weights, gradients and optimiser state. Before a layer runs, the slices are gathered. Afterwards they are dropped. Current PyTorch calls it `fully_shard`:

```python
# Sketch: needs several GPUs, started with torchrun. Not run here.
policy = MixedPrecisionPolicy(param_dtype=torch.bfloat16, reduce_dtype=torch.float32)
for layer in model.layers:
    fully_shard(layer, mp_policy=policy)      # one unit per block
fully_shard(model, mp_policy=policy)
opt = torch.optim.AdamW(model.parameters())   # create it AFTER sharding
```

Gradients are added in float32, because they can differ a lot between GPUs.

## Pipeline: watch the bubble

Stage 2 waits for stage 1. With `p` stages and `m` small batches, the idle share is (p − 1)/(m + p − 1). Four stages and 4 pieces: **43%** wasted. With 32 pieces: **9%**.

## When machines die

At ten thousand GPUs, something breaks daily. So:

- Save checkpoints often, in the background, in parallel. If saving takes `C` and failures come every `M`, save about every √(2·C·M).
- Keep data order in the checkpoint, or you will repeat or skip data.
- Test *loading* on a different number of GPUs.
- Watch loss, gradient size and per-machine speed. Silent wrong answers from a faulty chip are real.

## Diagnosing bad scaling

| You see | Likely |
|---|---|
| 2 GPUs are barely faster than 1 | Data loading, or a small batch |
| Good to 8, poor at 16 | You left the machine; the network is slower |
| Some steps are very slow | One slow GPU, checkpoints, storage |
| Loss differs from one GPU | Batch size and rate, different shuffles, BatchNorm, dropped samples |

> [!say] "How would you train a 70B model on 512 GPUs?"
> Weights, gradients and Adam state come to about 1.1 TB in full precision, so it must be sharded. I'd start with FSDP in bf16 and activation checkpointing, and measure. If communication dominates, tensor parallelism within each 8-GPU machine and data parallelism across. I'd first prove a small model matches the single-GPU loss curve, then tune throughput for an hour, then launch with asynchronous checkpoints, automatic restart and alerts. I'd estimate time from 6 × parameters × tokens at around 40% efficiency.
