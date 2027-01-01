# Evaluating agents
part: Trust
blurb: How many tests, how to score them, and how to tell progress from luck.

An agent takes many paths to the same goal. So grade **the state of the world at the end**, not the route. Was the refund made, once, for the right amount?

| Word | Meaning |
|---|---|
| Task | One test, with a starting state and a way to check |
| Trial | One attempt. Always run several |
| Transcript | Everything that happened |
| Outcome | The final state, which is what you score |
| Grader | Code, a model, or a person |

## Start small, from real failures

Twenty to fifty tasks taken from things that really went wrong beats 1,000 invented ones. Include cases where the right move is to *refuse*, *ask*, or *do nothing*. Each trial needs a clean start: leftovers from the last one can make results look better than they are.

If a task fails every single time, suspect the task before the model.

## Working once is not working

{{fig:passk|An agent that succeeds 75% of the time. Showing it once and relying on it are very different.}}

- **pass@k**: at least one of k tries works. Right when you can pick the best, as in code with tests.
- **pass^k**: *all* k tries work. Right for customers, who each get one try.

At 75%, three in a row happens only **42%** of the time. The τ-bench authors found a leading 2024 model under 50% on single tries, and below 25% for eight in a row on retail tasks.

## Is the change real?

{{fig:evalci|True rate 80%. With 20 tasks, the real number could be anywhere from 58% to 92%.}}

{{code:evals.py#ci}}

Twenty out of twenty is not 100%. The honest range is **84% to 100%**.

Suppose version B is truly better, 82% against 74%. How often would your test notice?

| Tasks | Same tasks for both, paired | Different tasks |
|---|---|---|
| 50 | 8% | 9% |
| 100 | **30%** | 15% |
| 200 | **54%** | 23% |
| 400 | **91%** | 42% |

Use the *same* tasks and compare pair by pair. And accept that 50 tasks can only reveal big changes. (This is a simulation where the versions mostly fail on the same hard tasks, as real ones do.)

## Judges need judging

A model can grade tone or completeness. The MT-Bench study found GPT-4's judgements agreed with people over 80% of the time, about as often as people agree with each other. It also found biases: for the **first** answer shown, for **longer** ones, and for **its own** writing.

Do not trust agreement alone. Here is a "judge" that says *pass* every time, on answers that are 90% good:

| Judge | Agreement | Kappa |
|---|---|---|
| Always says pass | 90% | **0.00** |
| A decent judge | 90% | 0.59 |

Same agreement, and one is worthless. **Kappa** removes what luck would give. Also look at failures alone: how many bad answers did it catch?

**To build one**: label 100 cases yourself. One narrow question per judge. Ask for the reason, then pass, fail or *unsure*. Swap the order when comparing. Check against your labels again whenever the model changes.

## What to record

Success, pass^k, cost, time, steps, tool errors, human interventions, and **harm**: wrong actions taken. Put harm in its own column. A version that solves 3% more and deletes one wrong file is not better.

## The routine

1. Read 20 transcripts every week. Nothing replaces this.
2. Each production failure becomes a task.
3. Hard tasks measure progress. Once solved reliably, they move to the regression set, which should stay near 100%.
4. Run the small set on every change, and the full set each night.

> [!say] "How do you evaluate an agent?"
> I grade end states with code wherever I can, from tasks based on real failures, several trials each in a clean environment. I report the all-trials pass rate, because users get one try, plus cost and harmful actions. For fuzzy qualities I use a narrow model judge that I've checked against my own labels. Versions are compared on the same tasks with an interval, and I read transcripts, since the score tells me that it failed and the transcript tells me why.
