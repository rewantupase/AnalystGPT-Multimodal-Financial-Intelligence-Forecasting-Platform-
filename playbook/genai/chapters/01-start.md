# Start here
part: The plan
blurb: What agentic and generative AI work really involves, and an eight-week route.

Volume 1 showed how language models work. This one is about **building things with them that hold up**: agents that take actions, systems that generate images and speech, and the tests and guards around both.

An agent is simple to define: **a model that uses tools in a loop until a goal is met**. Making one is an afternoon. Making one that you would let near a customer's money is the job.

{{fig:compound|If each step is right 95% of the time, a 20-step task finishes correctly about a third of the time.}}

This chart explains the entire field. Everything here either makes a step more reliable, makes tasks shorter, or catches errors before they spread.

| Right per step | 5 steps | 10 steps | 20 steps | 50 steps |
|---|---|---|---|---|
| 90% | 59% | 35% | 12% | 1% |
| 95% | 77% | 60% | 36% | 8% |
| 99% | 95% | 90% | 82% | 61% |

### Try it

{{widget:odds}}

## What a check is worth

{{code:odds.py#odds}}

For 20 steps at 95% each, with up to three tries per step:

| Bad steps the checker catches | Tasks finished |
|---|---|
| None | 36% |
| Half | 59% |
| 80% | 81% |
| 95% | **95%** |

A good checker is worth more than a slightly better model. This is why agents do best where checking is cheap: code has tests, forms have validation, sums have answers.

This simple sum assumes steps fail independently and mistakes are never repaired later. Real agents do notice and recover, so treat it as a way to think and not as a forecast.

## Eight weeks

| Week | Read | Build |
|---|---|---|
| 1 | Workflow or agent, Context | One task solved with plain code and one model call |
| 2 | Tools, MCP | Three tools, with errors that teach |
| 3 | The harness, Planning | A loop with budget, approval and resume |
| 4 | Memory, Agentic retrieval | An assistant over your own documents |
| 5 | Evals | 30 test tasks from real failures |
| 6 | Security | Attack your own agent; fix the design |
| 7 | Images, Voice | One generative feature, measured |
| 8 | Operations, Design cases, Interviews | Ship it, and write the story |

## What is and is not tested here

There is no paid model behind this book. The labs run the *machinery* (loops, tool checks, a working MCP server, guards, statistics) with scripted or simulated models, and train a small image generator for real. Where a number comes from a paper, the paper is named. Model names and prices change monthly, so look those up.
