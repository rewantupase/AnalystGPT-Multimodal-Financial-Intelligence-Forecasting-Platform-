# The harness
part: Building agents
blurb: The code around the model: budgets, approvals, crash recovery. This is the real engineering.

The loop is ten lines. What makes it production software is everything around it.

```dia
a 0 0 *Model|proposes one action
b 1 0 Validate|shape, limits
c 2 0 Allowed?|or ask a person
d 3 0 Run|timeout, sandbox
e 3 1 Write down|journal, trace
a > b
b > c
c > d
d > e
e >> a : next step
```
caption: The model proposes. Code decides.

{{code:durable.py#durable}}

## Crashes will happen

Agents run for minutes or hours. Servers restart. If you start again from zero, you may **refund the customer twice**.

The idea is a **journal**: write each finished step to disk. After a crash, replay the answers and continue. Note that the model's own decisions are recorded too, because asking again may give a different answer.

One gap remains. The crash can fall *after* the refund but *before* it is written down. So the action itself must be safe to repeat: the `request_id` lets the bank say "I have already done this one."

The lab crashes the run at 12 different points, before and after each write, restarts, and checks that exactly one refund of 40 happened each time. Remove either the journal or the ID and it breaks.

In real work, engines such as Temporal, Restate or a database-backed queue do this for you.

## Limits every agent needs

| Limit | Why |
|---|---|
| Steps | Loops |
| Money and tokens | One bad run can cost more than a month |
| Time, per tool and in total | Hung calls |
| Same call repeated 3 times | It is stuck. Say so, or stop |
| Number of writes | Limits the damage |

When a limit is reached, **stop well**: summarise what was done, what is left, and hand over.

## Asking a person

Approve *actions*, not vibes. Show exactly what will happen: "Send this email to 214 people." Three rules:

- Ask rarely. If people approve 50 things a day, they stop reading.
- Ask about what cannot be undone: money, sending, deleting, permissions.
- "No" is information. Give the model the reason and let it find another way.

The run may wait for a day for an answer. With a journal that costs nothing: save, exit, resume.

## Traces

For each step record: prompt version, model, inputs, outputs, tokens, cost, time, and the parent step. When somebody says "it did something weird on Tuesday", you need to be able to replay Tuesday. Remove personal data before storing.

> [!say] "Design an agent that runs for six hours."
> Treat it as a durable workflow. Each model call and tool call is a recorded step, so a restart replays and continues. Writes carry idempotency keys. Progress lives in files or a database, not only in the context, and I compact the context between phases. There are budgets for money, steps and time, checkpoints where the work is verified, and a status that a person can read and stop at any point.
