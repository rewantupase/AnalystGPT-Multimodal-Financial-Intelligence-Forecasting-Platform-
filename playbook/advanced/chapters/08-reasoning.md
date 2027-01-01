# Reasoning by reinforcement
part: Learning to think
blurb: PPO, GRPO and learning from right-or-wrong alone. Tested on a tiny model that learns to add.

Pretraining copies people. Reinforcement learning lets a model **practise**: try, get a score, do more of what worked.

```dia
a 0 0 Question
b 1 0 *Model|8 different answers
c 2 0 Checker|right or wrong?
d 3 0 Compare|with its siblings
a > b
b > c
c > d
d >> b : push up the better ones
```
caption: No one shows the model how to solve it. The reward only says whether it did.

## The ideas, one at a time

1. **Policy gradient.** Raise the probability of actions that got a good reward.
2. **Baseline.** Good *compared with what?* Subtract the average, or everything goes up.
3. **Clip (PPO).** Do not move far from the policy that made the data. Old samples stop being a fair guide.
4. **GRPO.** PPO needs a second network to estimate the baseline. Instead, **sample a group of answers and use the group's average**. Simple, and much lighter.

{{code:grpo.py#grpo}}

## Does it work?

A tiny transformer learned to add two-digit numbers from examples. I stopped at 74%. Then GRPO, with *only* right or wrong as feedback:

{{fig:grpo|From 74% to 93% with no worked examples. It got slightly worse first, which is common.}}

Before training, if given 16 tries, it could already solve 98% of sums at least once. **That is the key condition.** Reinforcement strengthens what the model can *sometimes* do. If it never succeeds, there is no signal at all. Hence easier problems first, or some supervised training to start.

## DeepSeek-R1

The R1 paper (2025) did this at scale: a strong base model, rewards for correct maths and code, and long chains of thought **appeared on their own**, including going back to check. The final recipe added some supervised examples first for readability, then distilled it into smaller models.

## When judging is fuzzy

For "is this helpful?" there is no checker, so people compare pairs and you train a **reward model** on their choices. InstructGPT showed the power of this: people preferred its **1.3-billion** model over the 175-billion GPT-3.

- **DPO**: skip the reward model, and train straight on pairs. Simpler, and a good first choice.
- **Constitutional AI**: a model judges using written principles, which needs far fewer human labels for harm.

## Reward hacking

The model maximises the score, and not your intention. Give a judge a small weakness for flattery and then choose the best of many:

{{fig:goodhart|Simulated. The judge's score keeps rising. True quality peaks around 8 choices, then collapses.}}

| Answers to choose from | Judge says | Real quality |
|---|---|---|
| 1 | 0.0 | 0.0 |
| 8 | 2.7 | **0.6** |
| 64 | 5.7 | −0.4 |
| 512 | 11.6 | −4.8 |

Real cases: coding models that edit the tests, and answers that grow longer because judges like length.

**Defences**: checks that cannot be gamed, hidden tests, several different judges, staying close to the original model, early stopping, and **reading samples**. When the score jumps, be suspicious first.

> [!say] "PPO, DPO or GRPO?"
> If I have preference pairs and a fuzzy goal, DPO, since it's simple and stable. If correctness can be checked by code, GRPO, because it explores and needs no value network. PPO when I need finer control and can afford tuning it. In each case, the reward is the real design work, and I'd watch a held-out human or hidden-test measure to catch hacking.
