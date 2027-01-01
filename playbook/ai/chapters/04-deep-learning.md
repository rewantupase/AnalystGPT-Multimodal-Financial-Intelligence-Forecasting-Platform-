# Deep learning
part: Foundations
blurb: Backprop written by hand, the tricks that make deep networks train, and how to debug one.

A neural network is a chain of simple steps with adjustable numbers in it. Training repeats four moves: guess, measure the error, work out who is to blame, adjust.

```dia
a 0 0 Forward|make a guess
b 1 0 Loss|how wrong?
c 2 0 *Backward|who is to blame?
d 3 0 Update|nudge weights
a > b
b > c
c > d
d >> a : next batch
```
caption: One training step. "Backward" is backpropagation: the chain rule run from the loss to every weight.

## Backprop with nothing hidden

This is a complete two-layer network. There is no framework, so you can see every gradient.

{{code:backprop.py#net}}

Read the backward half slowly. Each line takes the blame arriving from the layer above and passes it down. The weight gradient is always **input × blame**.

{{fig:moons|The network learning to separate two interleaved shapes. Background colour is the predicted class. It starts as mush, finds a straight cut, then bends. Final training accuracy 95%.}}

How do you know hand-written gradients are right? Nudge a weight and watch the loss. This check is worth remembering for interviews:

{{code:backprop.py#check}}

## Why deep networks used to fail, and what fixed them

Blame is multiplied through every layer. Multiply fifty numbers below 1 and nothing is left: **vanishing gradients**. Multiply fifty above 1 and you get infinity: **exploding gradients**.

| Fix | What it does in plain words |
|---|---|
| ReLU, GELU, SiLU | Slope near 1 when active, so blame passes through |
| Residual connection, x + f(x) | A motorway past each layer; gradient always has a clear route |
| Normalisation (LayerNorm, RMSNorm) | Keeps each layer's numbers in a sensible range |
| Careful initialisation | Starts with signals neither growing nor shrinking |
| Gradient clipping | Caps the step when one batch goes wild |

**BatchNorm versus LayerNorm.** BatchNorm uses statistics across the batch, so it depends on who else is in the batch and behaves differently at inference. LayerNorm uses only the current example, which suits variable-length text and batch size 1. Transformers use LayerNorm or its cheaper cousin RMSNorm.

## Optimisers

- **SGD**: step against the gradient of a random mini-batch.
- **Momentum**: keep rolling in the average recent direction.
- **Adam**: momentum plus a separate step size for each weight, based on how noisy its gradient has been.
- **AdamW**: Adam with weight decay applied correctly. The usual default for transformers.

Use a short **warmup** (Adam's statistics are unreliable in the first steps) and then decay the learning rate, often on a cosine curve.

## Regularisation

Dropout switches off random units during training so none becomes indispensable. It is turned off at inference, and forgetting `model.eval()` is a classic bug. Early stopping, weight decay and more data matter at least as much.

## Networks for images: sliding a small window

A convolution slides one small filter across the whole picture. The same weights are reused everywhere, so a cat is a cat in any corner, and there are far fewer parameters than a dense layer.

{{img:conv.jpg|Left: a photograph. Right: the response to two 3 × 3 edge filters (Sobel). A CNN learns filters like these by itself, then combines edges into textures, parts and objects.}}

## Sequences before transformers

An **RNN** reads one token at a time and carries a summary forward. An **LSTM** adds gates that decide what to keep and forget. Two weaknesses finished them for language: they cannot be parallelised across time, and everything must squeeze through one fixed-size summary. Attention fixes both. LSTMs still suit small streaming problems.

## Debugging a network that will not learn

Work in this order. It finds nearly everything.

1. **Look at the data after preprocessing**, exactly as the model sees it. Decode the tokens. Print the labels.
2. **Check the starting loss.** With C balanced classes it should be about ln(C). My 65-character GPT should start near 4.17.
3. **Overfit one batch.** If the model cannot memorise 10 examples, there is a bug, not a tuning problem.
4. **Sweep the learning rate** by factors of 3.
5. **Watch gradient norms.** Zero means something is disconnected. Spikes mean clip or lower the rate.
6. **Only then** touch the architecture.

| Symptom | First suspect |
|---|---|
| Loss is NaN | Learning rate too high, log(0), fp16 overflow |
| Loss is flat from step 0 | Frozen weights, wrong labels, missing `zero_grad` |
| Great training loss, poor validation | Overfitting or a split problem |
| Good in the notebook, bad when served | Missing `eval()`, or different preprocessing |

> [!say] "Your loss went to NaN overnight. What do you do?"
> Find the first bad step from the logs and reload the checkpoint before it. Replay that batch to see whether it's data, such as an empty sequence or a zero denominator, or optimisation. If gradient norms were climbing beforehand, it's the learning rate or missing clipping. If it's one batch, I fix the data and add an assertion.
