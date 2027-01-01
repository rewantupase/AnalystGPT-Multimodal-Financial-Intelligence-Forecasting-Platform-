# Transformers
part: Language models
blurb: Tokens, attention, position and the full GPT, built and trained in 80 lines.

A language model does one thing: given some tokens, predict the next. Everything else, including chat, code and agents, is that step repeated.

```dia
a 0 0 Text|"The cat sat"
b 1 0 Tokens|[464, 3797, 3332]
c 2 0 Vectors|one per token
d 2 1 *N blocks|attention + MLP
e 1 1 Scores|for every token
f 0 1 Next token|" on"
a > b : split
b > c : look up
c > d
d > e : project
e > f : sample
f >> a : append and repeat
```
caption: The whole model. Token numbers are illustrative.

## Tokens: how text becomes numbers

Models do not see letters or words. **Byte-pair encoding** starts from bytes and repeatedly merges the most common neighbouring pair into a new token.

{{code:bpe.py#bpe}}

I trained it on 120,000 characters of Shakespeare with 300 merges. "The king will speak to the people" became 11 pieces: `T`, `he `, `k`, `ing `, `will `, `sp`, `ea`, `k `, `to the `, `peop`, `le`. Common phrases become one token; rare words shatter.

| Text | Characters | Tokens |
|---|---|---|
| The king will speak to the people | 33 | 11 |
| राजा लोगों से बात करेंगे | 24 | 64 |

The Hindi line is shorter to read but costs almost six times as much here, because this tokenizer has only seen English. Production tokenizers are far better, but the effect is real: **languages under-represented in tokenizer training cost more, run slower and fill the context sooner.** Measure it if you serve Indian languages.

This also explains why models miscount the letters in a word. They never saw the letters.

## Attention: every token asks a question

Take "The animal didn't cross the street because **it** was tired." To understand "it", the model must look back at "animal". Attention lets it.

Each token makes three vectors:

- **Query**: what am I looking for?
- **Key**: what do I contain?
- **Value**: what will I pass on if you pick me?

Compare one token's query with every key, turn the scores into percentages, and take that weighted mix of values.

$$Attention(Q, K, V) = softmax( QK<sup>T</sup> / √d ) V$$

Think of a library. Your query is the question, the keys are the spines of the books, and the values are what is inside.

**Why divide by √d?** With d-dimensional vectors, dot products grow with size about √d. Big scores push softmax to nearly one-hot, where gradients are tiny. The original paper gives exactly this reason.

**Why the mask?** During training the model sees the whole sentence at once. The causal mask hides future tokens so it cannot cheat.

**Why several heads?** One softmax can only express one pattern of looking. Heads run in parallel and specialise.

{{code:gpt.py#attention}}

This is the code to be able to write from memory. Say the shapes aloud as you go.

{{fig:attnmap|Two heads from the model trained below, reading "First Citizen:". Darker means more attention. The empty upper triangle is the causal mask. The two heads look in different places.}}

## Position: rotate the vectors

Attention alone has no sense of order: "dog bites man" and "man bites dog" would look the same. **RoPE** rotates each query and key by an angle that grows with position. The dot product of two rotated vectors then depends only on the *distance* between them, which is what grammar mostly cares about. Older models added position vectors to the input instead.

## The block, repeated

{{code:gpt.py#block}}

Attention moves information *between* tokens. The MLP processes each token *on its own* and holds most of the parameters. Residual connections add each result to a running stream. Normalising before each part ("pre-norm") makes deep stacks stable.

## Training it

{{code:gpt.py#step}}

{{fig:gpt_loss|{{gpt_params}} parameters, trained on 4 CPU threads in {{gpt_minutes}} minutes on 1 MB of Shakespeare. It starts near pure guessing, as it should.}}

{{samples}}

It learned names, line breaks, spelling and rhythm from nothing but "predict the next character". Scale the data and compute by many orders of magnitude and you get a modern base model.

## What modern models changed

| Change | Why |
|---|---|
| **Grouped-query attention** | Several query heads share one key/value head, so the KV cache shrinks |
| **SwiGLU** instead of GELU MLP | Better quality for the same compute |
| **RMSNorm** | Cheaper than LayerNorm, works as well |
| **Mixture of experts** | A router sends each token to a few expert MLPs: huge capacity, modest compute per token |
| **FlashAttention** | Same maths, reordered to avoid moving data to slow memory; exact, not approximate |

**MoE trade-off**: compute per token depends on *active* parameters, but memory must hold *all* of them.

Attention cost grows with the square of sequence length: double the prompt and you do four times the attention work. The MLP cost only doubles.

> [!say] "Explain a transformer to me."
> Text is split into tokens and each becomes a vector. A stack of identical blocks refines those vectors. In each block, attention lets every token pull in information from earlier tokens, weighted by relevance, and then an MLP processes each token separately. Residuals and normalisation keep it trainable. At the end we project to vocabulary scores and sample the next token. It beat RNNs because all positions train in parallel and any token can reach any other in one step.

## Encoder, decoder, or both

| Type | Sees | Good for |
|---|---|---|
| Encoder (BERT) | Whole text, both directions | Classification, embeddings, reranking |
| Decoder (GPT) | Only the past | Generation, and most general use |
| Encoder-decoder (T5) | Input fully, output causally | Translation, summarisation |

BERT-style models are not obsolete. For a classifier at 5,000 requests a second, a small encoder can be far cheaper than an LLM.
