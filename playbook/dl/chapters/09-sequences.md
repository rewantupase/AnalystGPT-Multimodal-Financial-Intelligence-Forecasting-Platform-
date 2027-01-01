# Sequences and memory
part: Sequences
blurb: RNNs and LSTMs, built and then broken. Why attention took over.

Text, sound, sensor readings: order matters and length varies.

## An RNN: one step, repeated

Keep a small memory. At each step, mix it with the new input using **the same weights**.

$$memory<sub>t</sub> = tanh(W · input<sub>t</sub> + U · memory<sub>t−1</sub>)$$

The trouble: after 100 steps, the gradient has been multiplied by nearly the same matrix 100 times. It vanishes or explodes.

## An LSTM: a notebook with gates

Add a second memory, the notebook, changed mostly by **adding**. Three gates, each between 0 and 1, decide what to erase, what to write and what to show.

```dia
a 0 0 Old notebook
b 1 0 Erase|forget gate
c 2 0 *Write|input gate
d 3 0 New notebook
e 3 1 Show|output gate
a > b
b > c
c > d
d > e
```
caption: The top line is a skip connection through time.

{{code:rnn.py#lstm}}

The lab checks it against PyTorch's `LSTMCell`. A **GRU** merges some gates: fewer weights, usually similar results.

## How far back can they remember?

Show a symbol, then a stretch of random noise, then ask for the first symbol. All three were trained for 500 steps.

{{fig:memory|Each model has a cliff. Attention does not, because looking back 150 steps is as easy as looking back 5.}}

| Steps to remember | 5 | 10 | 20 | 150 |
|---|---|---|---|---|
| RNN | 100% | 13% | 13% | 12% |
| LSTM | 100% | **100%** | 12% | 12% |
| Attention | 100% | 100% | 100% | **100%** |

Guessing gives 12.5%. Longer training and careful starting values would push the LSTM's cliff further out, so read this as *how hard it is to learn*, and not as a hard limit.

## Tricks still worth knowing

- **Teacher forcing**: in training, feed the true previous word and not the model's guess. Fast, but the model never practises recovering from its own mistakes.
- **Packing and masks**: padding must not count in the loss.
- **Bidirectional**: read both ways. Only when the whole input is available.
- **Sequence to sequence**: an encoder reads, a decoder writes. Attention was invented to connect them.

## Are RNNs dead?

For language, mostly. They still make sense for tiny devices and streaming, where constant memory per step matters. And the idea is back: **state space models** such as Mamba keep a running memory but can be trained in parallel. Volume 5 builds one.

> [!say] "Why did transformers replace RNNs?"
> Two reasons. RNNs work one step after another, so they can't use a GPU fully, while attention handles all positions together. And information in an RNN must survive every step in between, where attention connects any two positions directly. The cost is that attention grows with length squared and needs position information added.
