# Scaling laws
part: Big machines
blurb: Predict a large run from small ones. I measured one on my own data.

A training run may cost millions. Before you start, you want to *know* roughly how good it will be. Remarkably, you can.

## Straight lines on log paper

Plot loss against data, model size or compute, with both axes in powers of ten. You often get a straight line. So small runs predict large ones.

{{fig:scaling|Small networks on handwritten digits. Left: ten times more data cuts the loss by a similar factor each time. Right: every doubling of width helps, but by smaller steps.}}

{{code:scaling.py#fit}}

My fit: loss falls as data to the power of **−0.41**. So ten times more data cuts the loss to about 39% of what it was. Measured: 0.56 with 300 images, 0.26 with 3,000, and 0.07 with 60,000.

## Chinchilla: how to spend your compute

Operations ≈ 6 × N parameters × D tokens. Given a fixed budget, large model or more data?

The Chinchilla paper (2022) found they should grow **together**. Its 70-billion model, trained on 1.4 trillion tokens, beat the 280-billion Gopher for the same compute. That is about **20 tokens per parameter**.

**But that ignores use.** A model that serves millions of people pays for its size every day. So teams now train *smaller models for far longer* than 20 to 1. Llama 3's 8-billion model saw 15 trillion tokens, close to 1,900 to 1.

## How to use them

1. Train 5 to 8 small models over a range of sizes, with *tuned* learning rates.
2. Fit the line.
3. Predict the next size up. **Train it, and check.** If you are wrong, stop and find out why.
4. Only then go big.

**μP** (maximal update parametrisation) scales starting values and learning rates with width, so the best settings of a small model also suit a large one. Tune small, transfer up.

## Sudden abilities?

Some skills seem to appear suddenly with size. One paper argued that this often comes from the *score*. Suppose each of 10 digits is right with probability p, and only a full answer counts:

| Each digit right | 80% | 90% | 95% | 99% |
|---|---|---|---|---|
| All ten right | 11% | 35% | 60% | 90% |

Smooth progress below, a jump above. Use finer scores and the jump often fades. That does not make the jump useless: users care about full answers.

## Limits

- Lines bend. You approach a floor that data noise sets.
- Loss is not usefulness. Small loss gains can hide big skill changes, and the reverse.
- Data quality can *move the whole line*, which often beats more compute.
- High-quality text is finite, hence the interest in synthetic data, images, video and learning by practice.

> [!say] "You have 10^24 operations. What do you train?"
> With 20 tokens per parameter, compute is 6 × N × 20N = 120N². So N is about √(10^24 ÷ 120), close to 90 billion parameters and 1.8 trillion tokens. But I'd ask how it'll be used. If we serve it heavily, I'd choose perhaps 30 billion and over 5 trillion tokens, giving up a little training efficiency for cheaper use. I'd confirm with a ladder of small runs on our own data.
