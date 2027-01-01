# Thinking longer
part: Learning to think
blurb: Spend compute when answering, not only when training. When it pays, and when it does not.

Hard sum? You take longer. Models can too. This is **test-time compute**.

| Way | How | Needs |
|---|---|---|
| **Longer thought** | Let it reason before answering | A model trained for it |
| **Many tries, vote** | Sample 20, take the most common | Short answers |
| **Many tries, check** | Sample 20, keep what passes | A checker |
| **Search** | Score partial steps, expand good ones | A step-level judge |
| **Improve** | Write, critique, rewrite | Real feedback |

## Coverage and choosing

Two separate questions. Did *any* sample get it right? And can you *find* it?

If each try works 20% of the time, and tries were independent:

| Tries | 1 | 5 | 10 | 20 |
|---|---|---|---|---|
| At least one right | 20% | 67% | 89% | 99% |

With a perfect checker, you get all of that. With a poor judge you may get hardly more than one try, and with too many tries, you find answers that *fool* the judge (the last chapter's chart). **So the checker sets the limit.** That is why maths and code moved first.

## Judging steps, not only answers

A right answer can come from wrong reasoning. "Let's Verify Step by Step" collected 800,000 human labels on individual steps, and a step-level judge picked correct solutions **78%** of the time, against 72% for one that saw only final answers. It is costly to label, and judges can be fooled, so most later work leans on checkable final answers.

## Train more, or think more?

One study found that with the budget spent wisely, per question, a small model could beat one **14 times larger** on problems it had some chance of solving. On the hardest problems extra thinking did little, and more pretraining was better. So:

- Easy question: answer at once.
- Medium: think. Best value.
- Far too hard: thinking wastes money. Use a stronger model or a tool.

A good system **decides how much to think** for each question.

## Practical points

- Set a thinking budget and measure quality at several levels. Gains flatten.
- More thinking can *hurt* simple tasks, by talking itself out of right answers.
- Thinking tokens cost money and seconds. Show progress.
- **The written thoughts may not be the real cause of the answer.** Useful for debugging, but not proof. Research on faithfulness has found models that used a hint without mentioning it.
- Distil: let a strong thinker write solutions, keep the checked ones, train a small model on them.

## Older cousins: search and learning together

AlphaZero played itself, and used tree search to find moves better than its instinct, then trained the instinct on those. Within 24 hours it reached superhuman chess, shogi and Go, knowing only the rules. The pattern of *search, then learn from the search* returns in many of today's reasoning recipes.

> [!say] "We can double training or double thinking time. Which?"
> Training is paid once, thinking is paid on every request, so volume matters first. Then the kind of task. If answers can be checked and the model sometimes succeeds, thinking time and sampling give fast gains. If it never succeeds, it lacks the knowledge, and training or retrieval is the fix. I'd plot accuracy against thinking budget on our own tasks, since that curve answers the question directly.
