# Making models small
part: Practice
blurb: Distil, prune, quantise. What each one costs, measured on the same network.

A model that is too slow or too large is not finished. Three tools, and you can combine them.

## Quantise: fewer bits for each weight

{{code:compress.py#quant}}

| Bits | 32 | 8 | 6 | 4 | 3 | 2 |
|---|---|---|---|---|---|---|
| Accuracy | 89.6% | 89.6% | 89.6% | 89.3% | 71.2% | 20.0% |

Free down to 6 bits, tiny loss at 4, then a cliff. **Always find your cliff.** It falls in a different place for every model.

- **After training** (PTQ): quick, usually fine at 8 bits. Use a few hundred real samples to set ranges for activations.
- **During training** (QAT): pretend to round in the forward pass, so the model learns to cope. Use it when PTQ loses too much.
- Per-channel scales beat a single scale, since one large weight would otherwise ruin everyone's precision.

## Prune: remove weights

{{fig:prune|Removing the smallest weights of the two big layers. Retraining for 500 steps repairs most of the damage.}}

| Removed | 50% | 90% | 95% | 99% |
|---|---|---|---|---|
| Just cut | 89.5% | 77.6% | 66.9% | 33.0% |
| Cut, then retrain | 89.5% | **89.1%** | 88.0% | 83.9% |

Ninety per cent of the weights removed for half a point. The **lottery ticket** paper found something stranger: small subnetworks that, trained alone from their original starting values, match the full network.

The catch: zeros scattered around **do not run faster** on a normal GPU. For real speed, remove whole channels, heads or layers.

## Distil: a small model learns from a large one

{{code:compress.py#distil}}

A label says "shirt". The teacher says "shirt 70%, T-shirt 20%, coat 9%". Those doubts teach what resembles what. The high temperature T makes them visible.

With 5,000 images, averaged over three runs:

| | Weights | Accuracy |
|---|---|---|
| Teacher (trained on all 60,000) | 669,706 | 89.6% |
| Small, alone | 19,690 | 82.8% |
| Small, distilled | 19,690 | **84.1%** |

A gain of 1.3 points, for free. Distillation helps most when you have plenty of *unlabelled* data, because the teacher can label it.

## In what order?

1. Choose a smaller architecture. Often enough.
2. Distil into it.
3. Quantise to 8 bits.
4. Prune channels if still too slow.
5. Export (ONNX, TensorRT, Core ML, LiteRT) and **measure on the real device**.

**Fewer operations is not the same as faster.** Memory movement often decides. Time it with warm-up runs, and report the 95th percentile.

> [!say] "Our model takes 200 ms on a phone. We need 50."
> I'd profile on the phone first, as one unsupported operation falling back to the CPU is often half the time. Then lower the input resolution, which cuts cost with the square. Then 8-bit quantisation on the phone's neural chip, then a smaller backbone distilled from the current one. I'd track accuracy by segment all along, because small models lose the rare cases first.
