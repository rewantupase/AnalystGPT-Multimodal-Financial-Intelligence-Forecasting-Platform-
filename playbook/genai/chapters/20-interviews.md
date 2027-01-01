# Interviews and projects
part: Ship it
blurb: What agent and GenAI roles ask, with answers to practise, and projects that prove it.

## The shape of it

Community guides for 2026 agree on a pattern: usually four or five rounds, of which perhaps one is classic algorithms. The rest: practical coding, a system design round about retrieval or agents, a discussion of your own project, and behaviour. Many use a take-home where you build a small agent and then defend it. Evals come up again and again.

These are guides, not company statements, so ask the recruiter what to expect.

## Live coding you may be given

- An agent loop with tools, a step limit and error handling (Volume 1 and The harness)
- Retry with backoff, and a rate limiter (Volume 1)
- Streaming with cancellation
- Validate and repair model output (Structured output)
- Retrieval over a folder of files, with an evaluation
- **Fix this agent**: it loops, leaks, or double-pays

## Questions to practise aloud

> [!say] "Tell me about an agent that failed."
> Have a real one. What you saw, how you found the cause in the transcript, what you changed in the *system*, and the number before and after. Saying "I improved the prompt" is weaker than "I made the tool refuse that input".

> [!say] "How do you know it's ready to launch?"
> The bar is set before we look at results: success on real tasks, zero harmful actions in the red-team set, cost and time within budget, and no worse than today's process. Then it launches to a small group with rollback, and widens only if live numbers match the offline ones.

> [!say] "Would a better model make your design obsolete?"
> Parts of it. I keep the pieces that compensate for weak models thin and easy to remove, and I re-test them at each upgrade, because old workarounds can hold a new model back. Permissions, budgets, durable state and evals stay, since those are about trust and not intelligence.

> [!say] "Framework or from scratch?"
> I'd learn the loop from scratch, because it's short and debugging needs it. In production I'd use a framework if its persistence, tracing and integrations save real work and I can still see the exact prompts sent. I avoid designs where I can't.

> [!say] "How do you keep up?"
> I keep a small set of my own tasks and run new models on them. I read provider engineering blogs and changelogs, and a few papers properly. Most launches change nothing on my tasks, and that's useful to know.

## Three projects

| Project | What it must include |
|---|---|
| **An agent that does one real job for you** | 30 evals, a guard against injection, cost per task, a page of failures |
| **An MCP server for something you use** | Good errors, permissions, tests, and a demo in a real client |
| **A media tool with control** | Fixed prompts and seeds, side-by-side comparisons, an honest list of limits |

Put the **eval table** at the top of the README. Very few people do.

## The night before

Draw the harness from memory. Recite the three ingredients of a leak. Work out pass^3 for 80% (51%). Prepare one failure story and one question you truly want answered.
