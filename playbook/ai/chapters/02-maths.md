# The maths you need
part: Foundations
blurb: Vectors, gradients, probability and cross-entropy. Four ideas carry nearly everything.

You do not need a maths degree. You need four ideas well enough to use them without looking them up.

## 1. A vector is a list of numbers, and direction is meaning

An embedding model turns text into a list of, say, 768 numbers. Texts with similar meaning point in similar directions. So "how similar are these?" becomes "what is the angle between them?"

$$a · b = a<sub>1</sub>b<sub>1</sub> + a<sub>2</sub>b<sub>2</sub> + … = |a| |b| cos θ$$

- **Dot product**: multiply matching entries and add. Big when vectors point the same way *and* are long.
- **Cosine similarity**: the dot product after dividing out the lengths. Only direction counts. It runs from −1 to 1.

If every vector is scaled to length 1, the two give the same ranking. That is why vector databases ask you to normalise and then use the faster dot product.

Work one by hand: a = (3, 4), b = (4, 3). Dot product 3×4 + 4×3 = 24. Both have length 5. Cosine = 24 / 25 = 0.96, so nearly the same direction.

## 2. A matrix is a machine that transforms vectors

Multiplying a vector by a matrix rotates, stretches or squashes it. A neural network layer is a matrix multiply followed by a small bend (the activation function). Without the bend, stacking layers would be pointless, because two matrix multiplies in a row equal one matrix multiply.

Keep one rule in your head for shapes: **(n × k) times (k × m) gives (n × m)**. Inner sizes must match and they vanish. Most deep learning bugs are shape bugs, so write shapes in comments.

**Rank** is how many truly independent directions a matrix has. A 4096 × 4096 matrix has 16.8 million numbers, but if it has rank 8 you can store it as two thin matrices with 65,536 numbers in total. That single fact is the whole idea behind LoRA.

## 3. A gradient says which way is uphill

The derivative of a loss with respect to a weight answers: if I nudge this weight up slightly, does the loss go up or down, and how fast? The gradient is that answer for every weight at once. Training steps the other way.

$$w ← w − η · ∂L/∂w$$

The **learning rate** η is the step size. Here is the same simple problem with three choices:

{{fig:lr|Same problem, same start, three step sizes. Too small crawls. Slightly too big gets worse every step. Loss scale is logarithmic.}}

The **chain rule** handles nested functions: if y depends on u and u depends on x, multiply the rates. dy/dx = dy/du · du/dx. Backpropagation is the chain rule applied from the loss backwards, reusing work as it goes.

## 4. Probability, and the one loss you must know

**Softmax** turns any scores into probabilities that add to 1:

$$p<sub>i</sub> = e<sup>z<sub>i</sub></sup> / Σ<sub>j</sub> e<sup>z<sub>j</sub></sup>$$

**Cross-entropy** is the surprise at the right answer: L = −log p(correct). If the model gave the right token 90%, loss is 0.105. If it gave 1%, loss is 4.6. Confident and wrong is punished hardest.

**Perplexity** is e<sup>loss</sup>. A perplexity of 8 means the model is as unsure as if it were picking evenly among 8 options.

**KL divergence** measures how far one distribution is from another. It is not symmetric. You will meet it in distillation (match the teacher) and in RLHF and DPO (do not drift too far from the original model).

### Bayes in one worked example

A fraud model catches 99% of fraud and wrongly flags 1% of honest payments. One payment in 1,000 is fraud. An alert fires. How likely is fraud?

Take 100,000 payments. 100 are fraud and 99 get flagged. 99,900 are honest and 999 get flagged. So of 1,098 alerts, 99 are real: **9%**.

> [!say] "Your model is 99% accurate. Is it good?"
> I can't tell yet. If only 1% of cases are positive, a model that always says no is also 99% accurate. I'd ask for the base rate, then precision and recall at the threshold we'd actually use.

## The statistics that save you in production

- **Mean versus median versus p99.** Latency is skewed, so averages hide pain. Report p50, p95 and p99.
- **Standard error** shrinks with the square root of the sample. Four times the data gives half the error.
- **Correlation is not cause.** Users of your AI feature may retain better because keen users try new features. Run an A/B test.
- **Many comparisons.** Try 20 useless prompt variants at 5% significance and you should expect one to look like a winner.

## Check yourself

- Why does softmax with huge input scores give tiny gradients? *It saturates: one probability is near 1, the rest near 0, and small changes barely move them. That is why attention divides by √d.*
- Why use log-probabilities? *Multiplying thousands of small numbers underflows to zero. Adding logs does not.*
