# Statistics that matter
part: Foundations
blurb: Averages, intervals, p-values and the peeking trap, without the fog.

Statistics answers one question: **could this just be luck?**

## Why averages behave

{{fig:clt|40,000 simulated averages in each panel. Single values are badly skewed. Averages of 50 form a neat bell, whatever you started with.}}

That is the **central limit theorem**. Averages of independent values become bell-shaped and narrower as the sample grows. The width is the **standard error**:

$$standard error = standard deviation / √n$$

Want half the uncertainty? Collect four times the data. It fails when values are not independent (ten clicks from one user are not ten users) or when extremes dominate (wealth, insurance claims).

## Confidence intervals

"Conversion is 12%, 95% interval 10.8 to 13.2." Meaning: a procedure that builds intervals this way captures the truth 95% of the time. For a proportion: p ± 1.96 √(p(1 − p)/n).

**Bootstrap** works for nearly anything. Resample your data with replacement thousands of times, recompute the number each time, and take the middle 95%. Use it for medians, AUC, or any ratio with no formula.

## p-values without the confusion

A p-value is: *if nothing were going on, how often would I see a result at least this extreme?* It is **not** the probability that you are wrong, and it says nothing about whether the effect is large enough to care about.

| | Nothing really changed | Something really changed |
|---|---|---|
| You say "it worked" | Type I, false alarm | Correct |
| You say "no effect" | Correct | Type II, missed it |

**Power** is the chance of catching a real effect. Aim for 80%. A handy rule for two equal groups:

$$n per group ≈ 16 · p(1 − p) / δ²$$

Detecting a rise from 10% to 11% needs about **15,000 people in each group**. From 10% to 12% needs about 3,900. Small improvements need enormous tests.

## The peeking trap

Suppose two versions are *identical*. You check the test daily and stop as soon as it is significant.

{{code:stats.py#peek}}

{{fig:peek|4,000 simulated tests with no real difference. The promised 5% error rate only holds if you look once.}}

Twenty peeks gives **25%** false wins. Fix the sample size beforehand, or use a method designed for repeated looks (sequential testing).

## Distributions to recognise

| Name | Models | Example |
|---|---|---|
| Bernoulli, binomial | Yes or no, counted | Clicks out of views |
| Poisson | Events in a time period | Calls per hour |
| Normal | Sums of many small effects | Measurement error |
| Exponential | Waiting time | Time between orders |
| Log-normal, power law | A few huge values | Income, file sizes |

## Maximum likelihood, and why it is everywhere

Choose the parameters that make the data you saw most probable. Two results are worth remembering:

- Assume normal errors, and maximum likelihood *becomes* squared error.
- Assume yes/no outcomes, and it *becomes* cross-entropy.

So loss functions are not arbitrary. Each one is an assumption about noise. Add a **prior** belief that weights are small and you get regularisation: a normal prior gives L2, a Laplace prior gives L1.

> [!say] "What is a p-value?"
> It's how often we'd see a result this extreme or more if there were truly no effect. Small means the data are surprising under "no effect". It isn't the probability the hypothesis is true, and it doesn't tell me the size. So I report the effect and its interval first.

## Three traps

- **Simpson's paradox.** A trend in every group can reverse when groups are combined. Always split by the obvious groups.
- **Survivorship bias.** You only see those who remained.
- **Regression to the mean.** Extreme results tend to be followed by ordinary ones. The worst shop improves next month even if you do nothing.
