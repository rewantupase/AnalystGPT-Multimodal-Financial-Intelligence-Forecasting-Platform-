# Build an autograd engine
part: Foundations
blurb: How PyTorch knows who to blame, in forty lines that reach 96% on digits.

Training needs the slope of the loss with respect to every weight. With a million weights, wiggling each one in turn needs a million runs. **Backpropagation gets all of them in one backward pass.**

## The idea

Each operation remembers two things: who its inputs were, and how to pass blame back to them.

```dia
a 0 0 Weights
b 1 0 Multiply
c 2 0 Bend
d 3 0 *Loss
a > b
b > c
c > d
d >> a : multiply local slopes on the way back
```
caption: Forward computes values. Backward walks the same graph in reverse.

| Operation | Blame passed back, given g from above |
|---|---|
| a + b | g to both |
| a × b | g × b to a, and g × a to b |
| A @ B | g @ Bᵀ to A, and Aᵀ @ g to B |
| relu(a) | g where a > 0, otherwise 0 |
| softmax + cross-entropy | probability − truth |

## The engine

{{code:engine.py#engine}}

Three details people get wrong:

1. **Order.** A node passes blame only when it has received it all. That is the topological sort.
2. **`+=` and not `=`.** If a value is used twice, its blame is the *sum*. It is also why PyTorch needs `zero_grad()`.
3. **Unbroadcast.** If a bias of shape (128,) was stretched to (64, 128), its gradients must be summed back down.

The lab compares this engine with PyTorch on a small network, and the gradients match.

## Does it really train?

{{code:engine.py#train}}

Three passes over 60,000 digits: **96.1%** on unseen ones. No framework at all.

## Why backward and not forward?

You have many weights and one loss. Reverse mode costs one pass per *output*, forward mode one pass per *input*. One output, a million inputs: go backwards. The price is memory, because forward values must be kept until they are used. That is why training needs far more memory than inference.

**Checkpointing** trades that memory for time: throw away most forward values and recompute them when needed.

> [!say] "Explain backpropagation."
> It's the chain rule, organised so no work is repeated. The forward pass stores each operation's inputs. Then, starting from the loss, each operation multiplies the incoming gradient by its own local slope and hands it to its inputs, adding up where a value was used more than once. One backward pass gives every weight's gradient, at a cost similar to a forward pass.

## In PyTorch

- `loss.backward()` adds to `.grad`.
- `with torch.no_grad():` stops recording; use it for evaluation.
- `x.detach()` cuts the graph, for example to freeze the generator while training a GAN's detective.
- Store `loss.item()`, not `loss`. Keeping the tensor keeps its entire graph, and memory grows until you crash.
