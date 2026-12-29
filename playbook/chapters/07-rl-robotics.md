# Reinforcement learning and robotics
part: Language models
blurb: Learning from reward, from a small grid to LLM reasoning, plus how a robot arm finds a cup.

Supervised learning is given the answers. Reinforcement learning is given only a score, often late, and must work out which actions earned it.

```dia
a 0 0 *Agent|chooses an action
b 2 0 World|changes, gives reward
a > b : action
b >> a : new state + reward
```
caption: The loop behind game players, robots and reasoning models.

| Word | Meaning |
|---|---|
| State | What the agent can see |
| Policy | How it picks an action |
| Return | Total future reward, with later reward discounted by γ |
| Value V(s) | Expected return from here |
| Q(s, a) | Expected return if I do *a* now, then act well |
| Advantage | How much better *a* is than usual here: Q − V |

## Q-learning in 25 lines

Keep a table of guesses. After every move, shift the guess toward "reward now plus best guess from the next square".

{{code:rl.py#q}}

{{fig:qlearn|Left: the agent finds the goal reliably within about 50 episodes. Right: its learned move in each square. Arrows steer away from the pit; pale squares are ones it values less or rarely visits.}}

**Explore or exploit?** With probability ε it tries something random. Without that, it settles for the first thing that works.

A table fails when there are too many states. **DQN** replaces it with a neural network, and stabilises training with a replay buffer and a slow-moving target network.

## Policy gradients, and the link to LLMs

Instead of learning values, adjust the policy directly: **make actions that beat expectations more likely.** That is REINFORCE. Subtracting a baseline cuts the noise. **PPO** adds a limit on how far each update may move, because one bad jump can destroy a policy.

Now map it to an LLM. State is the text so far, the action is the next token, and reward arrives at the end: a human preference, or "the answer was correct". RLHF and GRPO are policy gradients on text.

> [!say] "On-policy or off-policy?"
> On-policy methods like PPO learn only from data made by the current policy: stable, but data-hungry. Off-policy methods like Q-learning can reuse old or other agents' data: more efficient, less stable.

## Robotics in ten minutes

```dia
a 0 0 Sense|cameras, joint angles
b 1 0 Estimate|where am I?
c 2 0 Plan|a safe path
d 3 0 Control|motor commands
a > b
b > c
c > d
d >> a : the world moved
```
caption: The classic stack. Learned policies increasingly replace the middle.

**Forward kinematics**: given joint angles, where is the hand? Easy. **Inverse kinematics**: I want the hand *there*, so what angles? Harder, since there may be two answers or none.

{{code:rl.py#arm}}

To put this arm's hand at (1.1, 0.9), the shoulder goes to {{arm1}}° and the elbow to {{arm2}}°. The lab feeds those angles back through forward kinematics to confirm.

**PID control** then holds it there: push in proportion to the error (P), correct steady offset (I), damp overshoot (D).

**Sim-to-real gap.** Policies trained in simulation fail on real friction and lighting. *Domain randomisation* varies these in simulation until reality looks like just another variation.

**Vision-language-action models** take camera images and an instruction and output actions, using the transformer you already know. Real robots add what chatbots lack: hard real-time limits, scarce data and physical danger. Keep a simple, separately tested safety layer that can always stop the motors.
