# Workflow or agent?
part: Foundations
blurb: The first design decision, and the one most teams get wrong.

- **Workflow**: *your code* decides what happens next. The model fills in steps.
- **Agent**: *the model* decides what happens next.

Agents cost more, take longer and fail in stranger ways. Use one only when the path cannot be known in advance.

```dia
a 0 0 Can you list|the steps?
b 1 0 *Workflow|code in charge
c 0 1 Can you check|the result?
d 1 1 Person decides|model assists
e 0 2 Is a mistake|reversible?
f 1 2 Agent + approval|before acting
g 0 3 *Agent|with budget
a > b : yes
a > c : no
c > d : no
c > e : yes
e > f : no
e > g : yes
```
caption: Three questions settle most cases.

## Five workflow patterns

| Pattern | How | Example |
|---|---|---|
| **Chain** | Step, check, next step | Outline, check, draft, translate |
| **Route** | Sort first, then a specialist prompt | Refund, technical, sales |
| **Parallel** | Split the work, or ask several times | Review a contract for ten risks at once |
| **Orchestrate** | One model splits, others do, one joins | Edit an unknown number of files |
| **Evaluate and improve** | Write, critique, rewrite | Translation with a strict reviewer |

Most products described as "agents" are one of these, and are better for it.

## A lesson from coding agents

Agentless, a 2024 system, had no agent at all. It ran three fixed steps: find the place, write a fix, check the fix. It solved **32%** of the SWE-bench Lite tasks for **$0.70** each, better and cheaper than the open-source agents of that time. Models have improved hugely since and strong agents now lead. The lesson survives: **build the boring version first, or you will never know what the agent adds.**

## Levels of freedom

| Level | The system may | Needs |
|---|---|---|
| 1 | Suggest | A person who reads |
| 2 | Draft an action; a person clicks | Good previews |
| 3 | Act, when reversible | Undo, logs |
| 4 | Act within limits | Budgets, monitoring, strong evals |
| 5 | Act freely | Rarely justified |

Move up one level at a time, with evidence. Different actions in one product can sit at different levels.

> [!say] "We want an AI agent for customer support."
> I'd first look at the last few hundred tickets. If most fall into a few known paths, I'd build a router and fixed flows with model calls inside, because they're cheaper and testable. I'd keep an agent for the messy remainder, give it a few narrow tools, and require approval for refunds over a limit. Success is tickets properly resolved, not replies sent.
