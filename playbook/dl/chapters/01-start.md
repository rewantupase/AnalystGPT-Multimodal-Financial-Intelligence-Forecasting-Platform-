# Start here
part: The plan
blurb: What deep learning adds, when to use it, and a ten-week route.

Classic machine learning needs you to design the features. Deep learning stacks many simple layers and **learns the features too**. Early layers find edges, later ones find shapes, later still find "shoe".

```dia
a 0 0 Data|as numbers
b 1 0 *Model|layers of weights
c 2 0 Loss|how wrong?
d 3 0 Gradients|who is to blame?
e 3 1 Optimiser|small correction
a > b
b > c
c > d
d > e
e >> b : repeat millions of times
```
caption: Every network in this book, from a tiny classifier to an image generator, is trained by this loop.

## When to use it

| Input | First choice |
|---|---|
| A table | Boosted trees (Volume 2) |
| Images, sound, video | A pretrained network, fine-tuned |
| Text | A pretrained language model (Volume 1) |
| Graphs, molecules | Graph network, or good features first |
| Little data, no related model | Something simpler |

Three things made it work: lots of data, GPUs, and a handful of tricks that let signals survive many layers. The tricks are the middle of this book.

## The five-line training loop

```python
for x, y in loader:
    loss = loss_fn(model(x), y)     # forward: how wrong are we?
    optimizer.zero_grad()           # clear old gradients
    loss.backward()                 # backward: who is to blame?
    optimizer.step()                # nudge every weight
```

Learn to write this without looking. Every line can break silently, and the Debugging chapter shows what each break looks like.

## Ten weeks

| Week | Read | Build |
|---|---|---|
| 1 | Tensors and neurons | A two-layer network in NumPy |
| 2 | Autograd engine | Your own engine, 96% on digits |
| 3 | Signals, Optimisers | AdamW by hand, a learning-rate sweep |
| 4 | Overfitting | The 1,000-image challenge |
| 5 | Convolutions, Vision | Fine-tune a pretrained model on your own photos |
| 6 | Sequences, Attention | Multi-head attention from memory |
| 7 | Autoencoders, GANs | A VAE that draws digits |
| 8 | Flow and diffusion | A generator with guidance |
| 9 | Without labels, Graphs | A contrastive model |
| 10 | Practice, Debugging, Shrinking, Interviews | One project, finished and written up |

You need Python, basic NumPy and the "Maths you need" chapter of Volume 1. Everything here runs on a laptop CPU in minutes. For your own projects, free Colab or Kaggle GPUs are enough.
