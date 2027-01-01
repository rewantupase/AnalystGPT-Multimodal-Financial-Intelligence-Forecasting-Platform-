# Planning and self-checking
part: Building agents
blurb: ReAct, plans, reflection and voting. What helps, and what only looks clever.

## The patterns

| Pattern | How | Good when |
|---|---|---|
| **ReAct** | Think, act, look, repeat | The default. Each result changes the next step |
| **Plan, then do** | Write all steps, run them, revise if needed | Long tasks; when a person should approve the plan |
| **Reflect** | Try, see the failure, write a lesson, try again | There is a real test of success |
| **Search** | Try several branches, keep the best | Steps are cheap, and can be scored |
| **Vote** | Ask several times, take the majority | One short answer |

ReAct (2022) beat imitation and reinforcement learning by 34 and 10 percentage points on two interactive tasks, with one or two examples in the prompt. Modern models have much of this trained in, so you seldom need to write "Thought:" any more.

**Reasoning models** plan internally. Give them the goal, limits and a definition of done. Long step-by-step instructions can make them worse.

## Write a plan down

For anything over about ten steps, have the agent keep a short checklist in a file:

```text
Goal: move billing to the new API. Done when all tests pass and no old calls remain.
[x] List every old call (found 14, in calls.txt)
[x] Convert the 9 simple ones
[ ] Convert the 5 with retries   <- now
[ ] Delete the old client
Decided: keep the old timeout of 5 s, because the partner asked for it.
```

It survives compaction, it stops drift, and *you* can read it.

## Reflection needs a real signal

"Check your work" with nothing to check against mostly gives confident agreement. Reflection works when the world talks back: a failing test, a compiler error, a validation message, a different source. Reflexion reached 91% on the HumanEval coding test, against 80% for GPT-4, by using test feedback.

**Order of preference for a checker:**

1. Code that proves it: tests, types, sums that must match
2. A rule: every claim has a source, every ID exists
3. Another model call with a narrow question and fresh context
4. The same model asked "are you sure?"

## Voting has a ceiling

{{fig:voting|Each voter is right 70% of the time. Voting helps a lot only if they make different mistakes.}}

| 15 voters | Majority right |
|---|---|
| Independent mistakes | 95% |
| Half of the time they copy | 82% |
| 90% of the time they copy | 72% |

Ask the same model 15 times and its mistakes are largely shared. So vary the *approach*: different prompts, different evidence, different models. If all agree, be a little more confident and not certain.

> [!trap] Adding an agent to check the agent
> Two instances with the same knowledge share the same blind spots. Spend that effort on one real test instead.

> [!say] "How do you stop an agent going in circles?"
> First detect it: the same call with the same inputs, or no new information for several steps. Then tell it so plainly and suggest a different route, once. If it continues, stop and hand over with a summary. And I'd look for the cause, which is nearly always an unclear tool error or a goal without a clear end.
