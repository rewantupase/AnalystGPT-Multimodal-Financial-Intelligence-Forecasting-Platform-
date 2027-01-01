# Start here
part: The plan
blurb: What counts as advanced, how to choose a direction, and how to read a paper.

Volumes 1 to 4 make you a strong engineer. This one is for the **next** level: how the largest models are trained and served, how they learn to reason, what goes on inside them, and where AI goes beyond text.

You do not need all of it. **Nobody knows all of it.** Skim everything once, then go deep in one.

| If you like | Go deep in | Typical role |
|---|---|---|
| Speed and machines | GPUs, Distributed training, Fast inference | ML systems, inference |
| Maths and experiments | Scaling laws, Reasoning, New architectures | Research engineer |
| How and why | Interpretability, Safety, Doubt | Safety and alignment |
| The physical world | World models, Robots, 3D | Robotics, simulation |
| Science and trust | AI for science, Privacy | Applied research |

## How to read a paper in three passes

1. **Ten minutes.** Title, abstract, figures, conclusion. *What do they claim?* Stop here for 80% of papers.
2. **An hour.** Method and main table. *What did they compare against, and was it fair?* Look for what is missing.
3. **Two days.** Rebuild the smallest version that could show the effect. This is where understanding comes from.

For each paper write four lines: the problem, the one new idea, the strongest evidence, and the weakest point.

## Questions that find weak results

- Was the baseline tuned as hard as the new method?
- How many seeds? Is the gain larger than the noise?
- Same compute and same data on both sides?
- Could the test be in the training data?
- Which part of the method does the work? Is there an ablation?

## How honest is this volume?

Every experiment here is tiny: seconds or minutes on a CPU. They show the *mechanism* and never the frontier result. Claims about large systems come from papers, named where used. Anything about "the latest" will date, and is marked.

> [!trap] Advanced first
> Studying Mixture of Experts before you can debug a training loop is a common mistake. In interviews, basics are checked first and harder. If Volumes 1 to 3 feel shaky, this can wait.

## A twelve-week plan

Weeks 1 to 2: skim all folders. Weeks 3 to 5: reproduce one small result from your chosen direction. Weeks 6 to 10: ask one new question about it, and test it. Weeks 11 to 12: write it up clearly, with the failures. That write-up is worth more than ten certificates.
