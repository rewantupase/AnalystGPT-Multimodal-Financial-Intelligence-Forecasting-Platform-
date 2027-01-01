# Knowing what it does not know
part: Understanding
blurb: Conformal sets, ensembles and Gaussian processes: three ways to put an honest number on doubt.

Two kinds of doubt:

- **Noise**: the coin is fair. More data will not help.
- **Ignorance**: you have never seen this. More data will help.

A softmax of 0.98 tells you neither. It was forced to choose from the classes it knows.

## Conformal prediction: a promise you can keep

In place of one answer, return a *set* that contains the truth 90% of the time. It works with any model and needs only a few hundred spare labelled examples.

{{code:uncertain.py#conformal}}

On 8,000 garments, with a target of 90%:

| | |
|---|---|
| Truth inside the set | **89.2%** |
| Average set size | 1.05 |
| Only one answer | 94% |
| Truth inside, for **bags** | 98% |
| Truth inside, for **shirts** | **73%** |

The promise holds **on average**. Look at shirts: 73%, because they are easily confused with other tops. If you need the promise for each group, calibrate each group separately.

It also assumes that new data resembles the calibration data. When the world changes, the promise breaks.

## Ensembles: ask five strangers

Train the same network five times from different starts. Where they agree, trust. Where they differ, be careful.

I trained on garments, then showed **handwritten digits**, which belong to no class at all:

| | One network | Five together |
|---|---|---|
| Accuracy on garments | 87.1% | **88.3%** |
| Digits labelled with over 90% confidence | 16% | **8%** |
| Telling digits from garments (1 is perfect) | 0.86 | **0.91** |

Simple, strong, and five times the cost. Cheaper versions: dropout left on, several heads, or the last few checkpoints.

## Gaussian processes: doubt built in

{{code:uncertain.py#gp}}

{{fig:gp|Certain near the points, unsure in the gap and beyond the edges. This is what honest doubt looks like.}}

Lovely for small data. Cost grows with the *cube* of the number of points, so beyond some thousands you need approximations.

**Bayesian optimisation** uses this to choose the next experiment: try where the guess is good *or* the doubt is large. Worth it when each test costs hours or money, as with tuning or chemistry.

## What to do with doubt

Doubt is only useful if it changes an action: ask a person, ask the user, collect this label, take the safe option, or say "I don't know". Decide the action first, then the threshold.

**For language models**: ask several times and see whether the *meaning* agrees. Stated confidence helps a little after calibration. Neither catches a mistake that the model makes every time.

> [!say] "How do you get reliable confidence from a neural network?"
> First calibrate on held-out data, with temperature scaling, and plot the reliability curve. If I need a guarantee, conformal prediction gives sets with a set coverage, and I'd check it by segment. For unusual inputs, a small ensemble or a separate detector, since softmax can be confident about nonsense. And I'd monitor calibration in production, because all of it weakens as data changes.
