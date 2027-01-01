# Optimisers and schedules
part: Foundations
blurb: SGD to AdamW, written by hand and swept across six learning rates.

The gradient points uphill. Step the other way. *How far* is the most important setting in deep learning.

{{fig:lrsweep|The same small network, 700 steps. Each curve is a valley. Too low wastes time, too high explodes. Adam's valley sits about 100 times lower than SGD's.}}

Two lessons. A bad learning rate loses more than a bad optimiser. And a good rate for one optimiser is useless for another.

## Four ideas, added one at a time

1. **SGD.** Step against the gradient of a small batch. Noisy, cheap.
2. **Momentum.** Keep a running average of steps, like a heavy ball. Smooths zigzags and speeds up long valleys.
3. **Adam.** Also track how large each weight's gradients usually are, and divide by it. Every weight gets its own step size.
4. **AdamW.** Shrink the weights directly (weight decay) and do not mix it into the gradient, where Adam's division would distort it.

{{code:optim.py#adam}}

After 20 steps, this matches PyTorch's AdamW.

**Bias correction** matters at the start. The averages begin at zero, so early values are too small. Dividing by (1 − βᵗ) fixes them, and fades to nothing later.

| | Use for | Typical rate |
|---|---|---|
| AdamW | Transformers, diffusion, nearly anything | 1e-4 to 1e-3 |
| SGD + momentum | CNNs from scratch | 0.01 to 0.1 |
| AdamW, fine-tuning | Pretrained models | 1e-5 to 5e-5 |

## Change the rate as you go

- **Warm-up**: rise from zero over the first steps. Early gradients are wild and Adam's averages are not ready.
- **Cosine decay**: fall smoothly to near zero. Big steps to explore, small steps to settle.

On 2,500 steps with the same peak rate, warm-up plus cosine beat a constant rate: 88.6% against 87.7%, and training loss 0.230 against 0.260. For one line of code.

## Batch size

Larger batches give smoother gradients and use the GPU better, with fewer updates per epoch. When you multiply the batch by k, a common start is to multiply the rate by k for SGD, or by √k for Adam. Then check, as these are rules of thumb.

Not enough memory? **Accumulate**: run four small batches, then step once.

{{code:practice.py#accum}}

(This exactness does not hold with BatchNorm, since each small batch uses its own statistics.)

## Finding the rate in ten minutes

1. Take one batch and check you can overfit it.
2. Try 1e-5, 1e-4, 1e-3, 1e-2 for a few hundred steps each.
3. Take the largest that is still stable, and go slightly lower.
4. Add warm-up and cosine.

> [!say] "Why does Adam need warm-up?"
> In the first steps the running average of squared gradients comes from very few samples, so the per-weight step sizes are unreliable, and the network is changing fastest right then. Warm-up keeps steps small until those estimates settle. It matters most for transformers and large batches.
