# Many agents
part: Building agents
blurb: When splitting work helps, when it triples the bill, and how these systems fail.

The one strong reason for several agents is **separate context windows**. A researcher can read 50 pages and return one. The lead never sees the mess.

```dia
a 1 0 *Lead|plans, joins
b 0 1 Reader 1|own window
c 1 1 Reader 2|own window
d 2 1 Reader 3|own window
a > b
a > c
a > d
```
caption: Each reader returns a short, sourced summary. The lead joins and checks them. Reading splits well. Writing one thing together does not.

| Split when | Keep as one when |
|---|---|
| Parts are independent | Each step depends on the last |
| Mostly reading | Everyone edits the same thing |
| The answer is short, the search is long | All need the same full picture |
| Different permissions are needed | You only want "roles" |

Made-up teams ("you are the CEO, you are the tester") add messages and not ability. A good test: *could one agent with a better plan do this?* Usually yes.

## How they fail

One study read over 150 multi-agent runs closely (and later labelled more than 1,600). It sorted failures into **14 kinds under three headings**: poor system design, agents working against each other, and weak checking at the end. Examples: not knowing when to stop, losing context, ignoring another agent's input, skipping verification.

Many of these are *management* problems, and the fixes will look familiar.

## A brief that works

A sub-agent knows nothing except what you send. Give it:

1. The goal, and **why**
2. What is already known, and already ruled out
3. Exact limits: sources, tools, time
4. What to return, in what shape, and how long
5. What to do if it gets stuck

"Research the chip market" leads three agents to do the same search. "Find 2026 shipment numbers for these four companies, from filings only, as a table with links" does not.

## Talking to each other

- **Pass files, not stories.** A summary of a summary loses facts. Write results to a shared place and pass the link.
- **One writer.** Many can suggest, one decides.
- **Clear ownership.** Two agents editing one file will undo each other. Give each its own copy, then merge.

## The bill

Ten helpers can use ten times the tokens. Parallel work saves *time*, not money. Use it when the answer is worth it.

> [!say] "When would you choose multi-agent?"
> When the work splits into independent parts that each need a lot of reading, or when parts need different permissions. I'd start with one agent and measure. If its window fills with exploration, I'd move exploration to helpers that return short, sourced summaries. I keep one agent in charge of the final output, because shared decisions are where these systems break.
