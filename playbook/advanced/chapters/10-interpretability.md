# Looking inside
part: Understanding
blurb: Superposition, sparse autoencoders, and a network that suddenly understands. All reproduced small.

We built these systems, and mostly cannot say how they work. **Interpretability** tries to read them, as biology reads cells.

## Why single neurons confuse us

One neuron may fire for car wheels, and also for Korean text and for quotes. Why? Because the model knows more ideas than it has neurons. So it stores ideas as *directions*, packed closely. This is **superposition**.

Force five ideas through two neurons:

{{fig:superposition|Left: when ideas always appear, the network keeps the two most important. Right: when each is rare, it fits all five, spread like a star.}}

{{code:interp.py#toy}}

If ideas rarely appear together, they rarely collide. Sharing space is worth the small confusion.

## Unpacking: sparse autoencoders

Train a *wider* network on the activations, allowed to use only a few units at once. Each unit tends to become one idea.

{{code:interp.py#sae}}

I hid 128 random directions in 32 dimensions, and gave only the mixtures. The autoencoder recovered **all 128**, with a typical match of 0.997 (1 is perfect). Random directions match only 0.46.

My toy is ideal: the ideas truly *are* sparse directions. In real models nobody has the answer sheet, some ideas are missed, and others get split. Labs have found features for places, people, code bugs and even flattery in large models. How complete these are is still open.

## Watch it understand: grokking

Teach a network sums that wrap around, like a clock, from a *part* of the table:

{{fig:grok|It memorises within 100 steps. Thousands of steps later, it suddenly gets unseen sums right.}}

Memorised by step 100, understood near step 5,500. Without weight decay, unseen accuracy was still **0%** at step 6,000. Researchers took such a network apart, and found that it had learned to do the sum with *waves*, a trigonometric trick nobody taught it. They also saw that the circuit grew steadily *before* the jump became visible.

## The toolbox

| Tool | Question |
|---|---|
| **Probe** | Is this information in there? |
| **Ablation** | What breaks if I remove this part? |
| **Activation patching** | If I copy this state from run A to run B, does the answer follow? |
| **Steering** | If I add this direction, does behaviour change? |
| **Logit lens** | What would it say if it stopped at layer 10? |
| **Attribution graphs** | Which features caused which? |

**Presence is not use.** A probe may find information that the model ignores. Only *changing* something and watching the result shows cause. ROME used this to find facts in the middle layers, and then edited them. Edits often have side effects, though.

> [!say] "Is interpretability useful in practice?"
> Partly, today. Probes are cheap monitors for things such as harmful requests. Ablation and patching help debug why a model relies on the wrong cue. Full explanation of a large model isn't possible yet, and I'd be careful with neat stories about single neurons. I'd demand a causal test: change the feature, predict the effect, and check it on new examples.
