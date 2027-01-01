# Mixture of experts
part: New designs
blurb: A huge model where most of it sleeps. Built, with its favourite failure.

You want the knowledge of a large model at the running cost of a small one. So build many small networks, and for each token **wake only a few**.

```dia
a 1 0 Token
b 1 1 *Router|scores the experts
c 0 2 Expert 3|weight 0.7
d 2 2 Expert 6|weight 0.3
a > b
b > c
b > d
```
caption: Only two of eight experts run, and their answers are added. The rest cost memory but no compute.

| Model | Total | Active per token |
|---|---|---|
| Mixtral 8x7B | 47 billion | 13 billion |
| DeepSeek-V3 | 671 billion | 37 billion |

{{code:moe.py#moe}}

Experts do **not** become "the biology expert" and "the French expert". They tend to specialise in less human ways, such as kinds of token.

## The failure: everyone picks the same one

An expert that gets more tokens learns more, so it is chosen more. I started the router with a small bias and trained twice:

{{fig:moe|Share of the work for each of eight experts. An even share is 12.5%.}}

| | Error | Busiest expert |
|---|---|---|
| Ordinary network, similar cost per token | 0.265 | |
| Experts, no balance term | 0.094 | 25% |
| Experts, with balance term | **0.090** | 16% |

Two honest notes. My problem has sixteen separate patterns, so it *suits* experts. And no expert died completely, even without balancing, so the harm was small here. In large models imbalance also wastes *hardware*: the busiest GPU sets the pace for all.

**Fixes**: a balance loss as above, or a small bias added to each expert's score and adjusted as load changes (DeepSeek-V3), which avoids disturbing the main loss.

## The costs

- **Memory.** All experts must be loaded, even asleep. Cheap to *run*, dear to *hold*.
- **Communication.** Experts live on different GPUs, so tokens travel, twice per layer.
- **Small batches suffer.** Few tokens per expert means poor use of the GPU.
- **Fine-tuning** is harder to keep stable.

So MoE shines for large services with many users, and less so on one machine.

> [!say] "MoE or dense?"
> For a large service with heavy traffic, MoE: more quality per operation, and enough tokens to keep experts busy. For a single GPU, a phone or low traffic, dense, as memory is the limit and MoE needs all its weights loaded. When comparing them, I'd compare by active parameters for speed and by total for memory.
