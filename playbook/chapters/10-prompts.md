# Prompts and context
part: AI engineering
blurb: Instructions that hold up in production, structured output, and spending the context window well.

A prompt is a specification for a very capable new colleague who knows nothing about your company and cannot ask questions. If a smart human would misread it, so will the model.

## Anatomy of a production prompt

```text
You write short risk notes for equity analysts.                    ← role and audience

Use ONLY the passages in <context>. If they do not contain the     ← task, and the rule
answer, reply exactly: NOT_FOUND.                                     for not knowing

Why this matters: analysts paste these notes into client reports,  ← reason, so it can
so an unsupported claim is worse than no answer.                      judge edge cases

<example>                                                          ← one or two examples,
Q: Did margins fall?                                                  including a hard one
A: Yes. Gross margin fell from 44% to 41% [doc 2].
</example>

<context>{passages}</context>                                      ← data, clearly fenced
Q: {question}                                                      ← changing part last
```

Five habits that matter more than any magic phrase:

1. **Say what to do**, not only what to avoid.
2. **Give the reason.** It helps with cases you did not foresee.
3. **Give an exit**: "if unsure, say X". Without one, the model guesses.
4. **Show examples** of tricky cases. Models copy examples closely, including their mistakes.
5. **Keep prompts in version control** and run evals on every change, just like code.

**Chain of thought**, asking for working before the answer, helps non-reasoning models with multi-step problems. Reasoning models already do it, so give them the goal and constraints and do not script their steps. Visible reasoning is also not a guaranteed record of how the answer was really reached.

## Structured output

If code reads the answer, never parse free text. Define a schema and use your provider's structured output mode. It masks tokens that would break the schema, so the *shape* is guaranteed.

```python
from pydantic import BaseModel, Field
from typing import Literal

class RiskNote(BaseModel):
    evidence: str = Field(description="Exact quote from the filing")   # first: ground it
    category: Literal["credit", "legal", "supply", "other"]            # closed list
    severity: int = Field(ge=1, le=5)
    found: bool                                                        # room to say "no"
```

The shape is guaranteed; the *truth* is not. A perfectly valid JSON object can hold a made-up number. So check meaning too: does `evidence` really appear in the source? That is one line of code and it catches a surprising amount.

Order fields so evidence comes before conclusions. The model writes left to right.

## Context engineering

The context window is a budget. Everything competes for it.

```dia
a 0 0 System rules
b 0 1 Tool definitions
c 0 2 Retrieved passages
d 0 3 History, memory
m 2 1 *Context window|limited, costly,|attention fades
o 3 1 Answer
a > m
b > m
c > m
d > m
m > o
```
caption: Deciding what goes in, in what order, and what to leave out is now a bigger job than wording.

**Longer is not better.** "Lost in the Middle" found a U-shape: models used information best at the start and end of a long input, and worst in the middle. Newer models have improved, but irrelevant text still costs money and time and can distract. Put the best passages first and the question last.

| Problem | Move |
|---|---|
| History grows forever | Summarise older turns, keep decisions and open tasks word for word |
| Tool returns 50,000 tokens | Return a summary and an ID the model can use to fetch more |
| Too many tools | Load only those relevant to the task |
| Costs rising | Stable text first so prefix caching applies |
| User preferences | Save short facts outside the context, load when relevant |

> [!say] "The model ignores one of my instructions. What now?"
> I'd look at the final assembled prompt, since the bug is often in the template. Then check for a conflict: another instruction or an example that shows the opposite. Then position, whether it's buried in the middle. I'd add a short reason and an example of the right behaviour. If the rule is truly critical, I'd enforce it in code and not rely on the prompt.
