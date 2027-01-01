# Attention
part: Sequences
blurb: A soft lookup, written from scratch. The most requested coding question in the field.

An RNN squeezes everything into one vector. In 2014, Bahdanau and colleagues argued that this fixed-length vector was the bottleneck in translation, and let the decoder *look back* at the whole input. In 2017 the transformer kept the looking and threw away the recurrence.

## A soft dictionary

A Python dictionary needs an exact key. Attention compares your **query** with every **key**, turns the matches into percentages, and returns that mix of the **values**.

```dia
a 0 0 Query|what am I after?
b 0 1 Keys|what each offers
c 1 0 Match|dot product
d 2 0 Softmax|percentages
e 3 0 *Weighted mix|of values
f 2 1 Values|the content
a > c
b > c
c > d
d > e
f > e
```
caption: Everything is differentiable, so the network learns what to look for.

$$attention = softmax(QKᵀ / √d) V$$

**Why divide by √d?** A dot product of d random terms has variance d. At d = 64, scores have a spread of 8, softmax picks one winner, and its gradient goes to almost nothing. Dividing restores the spread to 1.

## Write this from memory

{{code:practice.py#mha}}

The lab copies weights from PyTorch's own version and checks the outputs match.

**Say these while you write it:**

1. Split into heads, so each can look for something different. The cost stays the same.
2. Transpose so heads sit beside batch, and the multiply treats them separately.
3. Mask **before** softmax, with minus infinity. Zeroing afterwards leaves rows that do not sum to 1.
4. Softmax over the last axis, the keys.
5. Transpose back before reshaping. Skip this and it runs, with scrambled data.

| Variant | Queries from | Keys and values from |
|---|---|---|
| Self-attention | The same sequence | The same sequence |
| Cross-attention | The decoder, or the image | The encoder, or the text prompt |
| Causal | The same sequence | Only earlier positions |

## Order has to be added

Shuffle the inputs and attention gives the same outputs, shuffled. It has no idea of position. So we add position vectors, or rotate queries and keys by an angle that depends on position (RoPE, used in most language models).

## Cost

Time and memory for scores grow with length squared. Twice the text, four times the work. Flash attention computes the same answer in chunks, without storing the full grid; call `F.scaled_dot_product_attention` and you get it.

## RNN, CNN or attention?

| | Sees far | Parallel | Needs data |
|---|---|---|---|
| RNN | Poorly | No | Less |
| CNN | After many layers | Yes | Less |
| Attention | In one step | Yes | More |

> [!say] "Why multiple heads?"
> One head produces one set of percentages, so it must blend every kind of relationship. Several smaller heads can each specialise, one on the previous word, another on the subject, at about the same total cost, because each works in a smaller space. Many heads turn out to be redundant and can be removed after training.

Volume 1 builds a complete GPT from this block, with the KV cache.
