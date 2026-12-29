# Agents
part: AI engineering
blurb: A model, some tools and a loop. How to build one that stops, recovers and can be tested.

An agent is an LLM in a loop with tools. It decides what to do, sees what happened, and decides again.

```dia
a 0 0 Goal
b 1 0 *Model decides
c 2 0 Your code checks|and runs the tool
d 3 0 Result
e 0 1 Final answer
a > b
b > c : tool request
c > d
d >> b : goes into context
b > e : no tool needed
```
caption: The model never runs anything. It asks; your code decides whether to do it.

## Do you need one?

| Shape | Use when |
|---|---|
| Single call | The task fits in one prompt |
| Fixed workflow (chain, route, parallel) | You know the steps in advance |
| Agent | Steps depend on what is discovered along the way |

Choose the simplest that works. Here is why. If each step succeeds independently with some probability, the whole run succeeds with that probability multiplied by itself:

| Per-step success | 5 steps | 10 steps | 20 steps |
|---|---|---|---|
| 99% | 95% | 90% | 82% |
| 95% | 77% | 60% | 36% |
| 90% | 59% | 35% | 12% |

Real agents can notice and repair mistakes, so this is a pessimistic model. But it shows where effort pays: fewer steps, more reliable tools, and checks along the way.

## The loop, done properly

Most tutorials show ten lines. This version has what production needs: a step limit, a token limit, argument checks, repeat detection, and errors returned to the model as information.

{{code:agent.py#agent}}

## Test the loop without an LLM

Script a fake model. Now your tests are free, instant and give the same result every time.

{{code:agent.py#agenttest}}

The first test makes the model forget an argument, and proves that the loop tells it so and recovers. The second proves that a stuck agent stops.

## Designing tools

The model sees only the name, description and parameters. Write them as you would for a new colleague.

- **Match tasks, not endpoints.** One `find_free_slot` beats three calendar calls.
- **Make errors teach.** "Date must be YYYY-MM-DD, got 5/3" gets fixed. "400" does not.
- **Keep results small.** Return what is needed and offer paging.
- **Make writes idempotent.** Agents retry. Use a request key so nobody is charged twice.
- **Mark danger.** Reads can run freely. Sending, paying and deleting need confirmation.

## MCP in one paragraph

The **Model Context Protocol** is a standard plug between AI apps and tools. Write one server for your database, and any compatible app can use it. Servers offer *tools* (actions), *resources* (data) and *prompts* (templates). The 2026-07-28 revision was a big break with the past: the protocol became stateless, with version and capabilities sent on every request, so any server instance can answer any call behind an ordinary load balancer. If an article talks about session IDs or the HTTP+SSE transport, it describes an older version.

## Memory

- **Working**: the current context.
- **Episodic**: what happened before, searched when relevant.
- **Semantic**: short facts, such as "prefers metric units".
- **Procedural**: how to do things: saved instructions or skills.

The hard part is forgetting. Date every memory, let new facts replace old ones, and let users see and delete theirs.

## Many agents?

A lead agent that hands separate research tasks to helpers can be faster, and keeps each context clean. The costs: far more tokens, and helpers that make conflicting assumptions. It suits work that splits into independent reading. It suits tightly linked work, such as several agents editing one codebase, much less.

## How agents fail

| Failure | Guard |
|---|---|
| Loops forever | Step, token and time limits; repeat detection |
| Claims success without doing it | Check the real state: did the row change? did tests pass? |
| Wrong tool | Fewer tools, clearer names, test selection separately |
| Drifts from the goal | Restate goal and plan as it goes |
| Obeys text in a web page | See the Security chapter |

> [!say] "How do you evaluate an agent?"
> By outcome first: I check the final state of the environment, not what it says it did. I run each task several times, because one success may be luck. Then I look at the path: steps, cost, wrong tool calls, unsafe attempts. I read failing traces by hand and group them, and the biggest group is what I fix next.
