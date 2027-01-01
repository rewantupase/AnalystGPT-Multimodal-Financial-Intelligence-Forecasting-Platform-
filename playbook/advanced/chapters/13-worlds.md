# World models
part: Beyond text
blurb: Learn how things move, then plan by imagining. With the limit that matters most.

Before crossing a road you imagine what happens next. A **world model** is a network that predicts: given this state and this action, what follows?

With one, an agent can *practise in its head*. Real robots are slow and break. Imagined ones do not.

```dia
a 0 0 Now
b 1 0 *World model|learned
c 2 0 Many imagined|futures
d 3 0 Pick the best
e 3 1 Do one step
a > b
b > c
c > d
d > e
e >> a : look again
```
caption: Plan far, act once, look again. Looking again is what makes an imperfect model useful.

{{code:world.py#plan}}

## The problem: errors pile up

I trained a small network on noisy readings of a swinging pendulum, then let it imagine, feeding its own predictions back:

{{fig:world|Typical error when imagining ahead. Each step adds to the last mistake.}}

| Trained on | 1 step ahead | 10 steps | 50 steps | Swings up and balances |
|---|---|---|---|---|
| 200 examples | 0.19° | 4.6° | 12° | 0 of 6 |
| 20,000 examples | 0.04° | 1.5° | 6° | 6 of 6 |

Even the good model is off by 6° after 50 imagined steps, yet it balances every time, because it looks again after each action. With little data it never managed.

So plan a short way, act, and re-plan from what you *actually* see. It also helps to train the model on its own multi-step predictions.

There is a worse trap. A planner searches for the best *imagined* result, and so finds the places where the model is **wrong in its favour**. Use several models and avoid plans on which they disagree.

## The family

| | Idea |
|---|---|
| **World Models** (2018) | Compress the picture, predict, train a policy inside the "dream" |
| **MuZero** | Learn only what matters for winning. Matched AlphaZero without being told the rules |
| **DreamerV3** | One set of settings across 150+ tasks. First to collect Minecraft diamonds from scratch without human data |
| **JEPA** | Predict *meaning*, not pixels. Every leaf on a tree is not worth predicting |
| **Video models** | Predict frames, some controllable live |

Is a video model a world model? It can look right and still be wrong: objects vanish, water flows up. Good pictures do not prove good physics. Test with *actions*: if I push this, does it predict the right result?

> [!say] "When is model-based better than model-free?"
> When real steps are expensive, as in robotics, and when tasks change but the world doesn't, since one model serves many goals. Model-free is simpler, and often reaches a higher final level when simulation is cheap. The main risk in model-based is planning into the model's mistakes, so I'd use short horizons, re-plan often and use an ensemble to measure doubt.
