# Robots
part: Beyond text
blurb: Learning by watching, two classic failures with fixes, and vision-language-action models.

The simplest plan: record a person doing the task, and train a network to copy. It fails in two famous ways.

## Failure 1: the average is a crash

Half of the people pass an obstacle on the left, half on the right. Ordinary training (squared error) learns the average: **straight into it**.

{{fig:policy|Left: a perfect average of good examples. Right: a flow policy picks a side each time.}}

{{code:robot.py#policy}}

| | Hits the obstacle |
|---|---|
| Average | 100% |
| Flow policy | **0%**, going each way about half the time |

This is why generative models moved into robotics. Diffusion Policy reported an average gain of 46.9% over earlier methods across its benchmarks.

## Failure 2: small errors snowball

The demonstrator is good, so the recordings show only *good* situations. The copy drifts a little, sees something new, makes a larger mistake, and so on.

I simulated lane keeping with side winds. The expert relaxes near the middle and corrects firmly outside. Calm recordings never show a correction:

| | Leaves the road |
|---|---|
| The expert | 0% |
| A copy | **90%** |
| A copy with 4× more calm recordings | 88% |
| Copy, drive, *ask the expert what to do there*, retrain once | **0%** |

More of the same data did not help. The *right* data did. That last row is **DAgger**. In practice a person takes over when the robot drifts, and those moments are the most valuable data you have.

Another trick is **action chunking**: predict the next half second of movement and not one tiny step, so there are fewer chances to drift. ACT used it to learn delicate two-handed tasks, at 80% to 90% success, from about ten minutes of demonstrations.

## Vision-language-action models

Take a model that already understands pictures and words. Teach it to output *movements*.

```dia
a 0 0 Camera
b 0 1 "Put the cup|on the shelf"
c 1 0 *Vision-language|model, slow
d 2 0 Action part|fast, smooth
e 3 0 Motors
a > c
b > c
c > d
d > e
```
caption: A slow thinker and a fast mover. Many current designs look like this.

| | |
|---|---|
| **RT-2** | Movements written as text tokens. Could follow requests that were never in the robot data |
| **OpenVLA** | 7 billion parameters, open, trained on 970,000 robot episodes |
| **π0** | Flow matching for actions, up to 50 a second |

A 2026 trend is policies built on *video or world models*. One NVIDIA page counts papers on them rising from 5 to 260.

## Where it really stands

A 2026 preprint review reports policies above 90% on standard tests that fall **close to 0%** when objects, wording or layout change. So ask every demo: how many tries, how different from training, what speed, and did anyone help?

**Simulation to reality**: vary friction, light, weight and delay at random in simulation, so that the real world looks like just one more variation.

> [!say] "Our robot works in the lab and fails at the customer's."
> I'd sort failures by cause: seeing, deciding or moving. Usually it's seeing: other lighting, other objects. I'd collect corrections at the customer's site, with a person taking over, as those are worth more than more lab demonstrations. I'd add variation in training, slow down when the model is unsure, and report success on *new* places separately from known ones.
