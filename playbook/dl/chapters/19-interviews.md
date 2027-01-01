# Interviews and papers
part: Get hired
blurb: What is asked, how to read a paper in an hour, and projects that stand out.

## What to expect

Reports of deep learning interviews are thin, so treat this as a guide. One 2026 candidate report describes writing PyTorch and then **debugging a broken model**. Guides also mention multi-head attention from scratch. Prepare five things:

1. **Code it**: attention, a training loop, IoU and NMS, softmax with cross-entropy.
2. **Debug it**: a script with three planted bugs. Practise with the last chapter.
3. **Explain it**: why ResNets train, why Adam needs warm-up, why diffusion beat GANs.
4. **Count it**: parameters, memory, output shapes.
5. **Defend it**: every choice in your own project.

## Quick maths to do aloud

| Question | Working |
|---|---|
| Weights in Linear(512, 1000)? | 512 × 1000 + 1000 = 513,000 |
| Conv 64→128, 3×3, with bias? | 9 × 64 × 128 + 128 = 73,856 |
| 224 input, 7×7, stride 2, padding 3? | (224 + 6 − 7)/2 + 1 = 112, rounding down |
| Memory of a 1B model in bfloat16? | 2 GB |
| Training it with Adam, full precision? | About 16 GB, plus activations |
| Starting loss with 50,000 classes? | ln(50,000) = 10.8 |

## Questions that separate people

> [!say] "Batch norm or layer norm, and why in transformers?"
> Batch norm uses statistics across examples, which goes wrong with small batches, varying lengths and padding, and behaves differently at test time. Layer norm uses only the one example, so it's the same in training, testing and when generating one token at a time.

> [!say] "Why did diffusion overtake GANs?"
> Training is a plain regression loss, so it's stable, and it covers the whole variety of the data, where GANs tend to skip parts. It's also easy to steer with text and guidance. The cost is many steps per image, which distillation has cut a lot. GANs are still strong when you need one very fast step.

> [!say] "Does a bigger network always overfit more?"
> No. Test error can rise as the model becomes just big enough to memorise the training set, then fall again beyond that. Regularisation and early stopping often remove the bump. In practice I go big, then regularise.

## Read a paper in an hour

1. **Five minutes**: title, abstract, figures, conclusion. What is the one claim?
2. **Twenty minutes**: method. Draw the data flow with shapes.
3. **Ten minutes**: results. Is the baseline fair, and equally tuned? Are there several seeds?
4. **Ten minutes**: the ablation table. Which part really matters?
5. **Ten minutes**: write five sentences: problem, idea, evidence, weakness, what you would try next.

Then reproduce one small figure. That alone puts you ahead of most applicants.

## Projects that stand out

| Project | Why |
|---|---|
| Fine-tune a vision model on **your own photos**, 500 or more | Real mess, real labels |
| Reproduce one figure from a paper on small data | Shows rigour |
| A generator with guidance, and a page explaining it | Visual, and deep |
| Shrink a model for a phone, with a speed-accuracy chart | Rare skill, very practical |
| A debugging write-up: "why my model was stuck at 72%" | Interviewers love these |
