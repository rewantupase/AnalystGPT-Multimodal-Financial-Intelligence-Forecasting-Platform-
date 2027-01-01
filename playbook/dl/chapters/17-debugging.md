# Debugging networks
part: Practice
blurb: Neural networks fail silently. Six bugs, planted on purpose, and what each one looks like.

Ordinary bugs crash. Deep learning bugs train happily and give you 72%. I planted one bug at a time in the same small network:

| Bug | Final loss | Test accuracy | How it looks |
|---|---|---|---|
| None | 0.46 | **84.7%** | |
| Softmax applied twice | 1.66 | 83.5% | Accuracy nearly fine, loss will not fall |
| Forgot `zero_grad()` | 0.82 | 72.0% | Slow, jumpy, unstable |
| Forgot `model.eval()` | 0.46 | 77.3% | Training fine, testing worse and varying |
| Test data not normalised | 0.46 | **12.1%** | Training fine, testing near guessing |
| Labels shuffled | 2.32 | 7.0% | Loss stuck near ln(10) = 2.30 |

Look at the first one. *Accuracy alone would never have told you.*

## Know your starting loss

With k classes, an untrained model should have a loss of **ln(k)**: 2.30 for 10 classes, 6.91 for 1,000. Higher means a bad start. If it stays there, the model is learning nothing, so suspect the labels.

## The order that saves days

1. **Look at the data after all transforms.** Draw the exact tensors going in, with labels.
2. **Check the loss at step zero** against ln(k).
3. **Overfit one batch.** Twenty examples, no regularisation, loss must go to nearly zero. If not, you have a bug, not a modelling problem.
4. **Feed zeros instead of the real input.** It should do worse. If it does not, the model is ignoring the input.
5. **Then the full data**, with a simple model first.
6. **Add one thing at a time.**

```dia
a 0 0 Overfits one|batch?
b 1 0 Fix the bug|labels, loss, shapes
c 0 1 Training loss|low?
d 1 1 Bigger model|better rate
e 0 2 Validation|loss low?
f 1 2 More data|augment, regularise
g 0 3 *Test it|by segment
a > b : no
a > c : yes
c > d : no
c > e : yes
e > f : no
e > g : yes
```
caption: Work from the top. Most people start at the bottom.

## Reading curves

| You see | Likely cause |
|---|---|
| Loss flat from the start | Rate far off, labels wrong, frozen weights, dead ReLUs |
| Falls, then suddenly explodes | Rate too high; add clipping and warm-up |
| Training falls, validation rises | Overfitting |
| Validation *better* than training | Dropout is on only in training, or an easy or leaky validation set |
| A repeating pattern every epoch | Data is not shuffled |
| Steps down at times | Learning-rate schedule. Normal |

## Worth logging

Gradient length, learning rate, share of ReLUs at zero, and the ratio of update size to weight size (around 0.001 is a common healthy value). And always a few *actual predictions*.

> [!say] "The network isn't learning. Walk me through it."
> I'd look at real batches with labels, then compare the first loss with ln of the class count. Then try to overfit twenty examples. If that fails it's a bug, so I'd check the loss function, label alignment, whether gradients reach every layer, and whether the optimiser holds the right parameters. If it works, I'd sweep the learning rate. I change one thing at a time.
