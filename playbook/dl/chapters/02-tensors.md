# Tensors and neurons
part: Foundations
blurb: Shapes, layers and softmax. Most bugs in deep learning are shape bugs.

## A neuron

Multiply each input by a weight, add them up, add a bias, then bend the result.

$$output = bend(w<sub>1</sub>x<sub>1</sub> + w<sub>2</sub>x<sub>2</sub> + … + b)$$

A **layer** is many neurons reading the same inputs. That makes it one matrix multiply: `bend(x @ W + b)`.

**Why bend?** Without it, two layers collapse into one: (xW₁)W₂ = x(W₁W₂). A hundred straight layers are still a straight line. The bend, or activation, is what gives depth its power.

| Activation | Shape | Use |
|---|---|---|
| ReLU | max(0, x) | Default for plain networks and CNNs |
| GELU, SiLU | Smooth ReLU | Transformers, diffusion |
| Sigmoid | 0 to 1 | Yes/no outputs, gates |
| Tanh | −1 to 1 | Inside LSTMs |
| Softmax | Sums to 1 | Choosing one of many |

Sigmoid is a poor choice in hidden layers: its slope is at most 0.25, so ten layers can shrink a gradient by a million (0.25¹⁰).

## Shapes you must know

| Data | Shape |
|---|---|
| Table | (batch, features) |
| Text tokens | (batch, time, width) |
| Image in PyTorch | (batch, channels, height, width) |
| Attention scores | (batch, heads, time, time) |

`(32, 784) @ (784, 128)` gives `(32, 128)`. The inner sizes must match, and they vanish.

**Broadcasting** stretches size-1 dimensions, working from the right. It is useful and a famous trap:

```python
pred.shape    # (32, 1)
target.shape  # (32,)
(pred - target).shape   # (32, 32)  not 32! No error, and a meaningless loss.
```

Make the shapes equal, or assert them.

## Counting parameters

A dense layer from 784 to 128 has 784 × 128 + 128 = 100,480. A 3×3 convolution from 16 to 32 channels has 3 × 3 × 16 × 32 + 32 = 4,640, **whatever the size of the image**.

## view, reshape, transpose, permute

- `view` and `reshape` keep the order in memory and re-cut it.
- `transpose` and `permute` really swap axes.

Using `reshape` to swap axes runs fine and scrambles your data. To turn (B, H, W, C) into (B, C, H, W), use `permute(0, 3, 1, 2)`.

## Losses

| Task | Loss | Last layer |
|---|---|---|
| One of many | Cross-entropy | Raw scores (logits) |
| Several yes/no | Binary cross-entropy with logits | Raw scores |
| A number | MSE, or Huber if there are outliers | Nothing |

> [!trap] Softmax twice
> PyTorch's `cross_entropy` applies softmax for you. Add your own and training still works, only worse. In my test the loss stuck near 1.66 and never went close to zero, while accuracy looked almost normal.

> [!say] "Why do we need activation functions?"
> Without them, stacked linear layers equal a single linear layer, so depth adds nothing. The non-linearity lets each layer build on bent versions of the previous one, and enough of them can approximate any continuous function on a bounded region.
