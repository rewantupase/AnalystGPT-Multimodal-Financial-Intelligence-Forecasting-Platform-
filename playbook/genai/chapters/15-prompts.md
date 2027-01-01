# Prompts as code
part: Trust
blurb: Version them, test them, and let a program improve them.

A prompt is part of your program. Treat it like code: in version control, reviewed, tested, released gradually, and easy to roll back.

## A structure that works

```text
Who you are and the goal, in two lines.
<context>  Facts it needs. Why this matters.  </context>
<rules>    The few real limits, each with its reason.  </rules>
<examples> Two or three that differ from one another.  </examples>
<input>    The user's data, clearly fenced.  </input>
What to return, and what to do when unsure.
```

**Give reasons.** "Keep it under 50 words, because it is read aloud on a phone call" works better than the rule alone, since the model can handle cases you did not list.

**Say what to do**, not only what to avoid. **Examples beat adjectives**: one good sample says more than "professional but friendly".

## What no longer helps much

Shouting in capitals, promising tips, "you are a world-class expert" on its own, and "think step by step" for models that already reason. Test on *your* tasks before you believe any trick, including these.

## Improve it with data

```dia
a 0 0 Prompt v1
b 1 0 Run on|40 examples
c 2 0 Score
d 3 0 Read the|failures
e 3 1 *Change one|thing
a > b
b > c
c > d
d > e
e >> b : keep if better
```
caption: The same loop whether a person or a program makes the change.

You can automate this. **DSPy** treats prompts as settings to be tuned: you write the steps and a metric, and it searches for instructions and examples. In the original paper, a few lines of it beat standard few-shot prompting by over 25% with GPT-3.5 and over 65% with Llama-2-13B.

- Keep a **held-out set**. Prompts overfit too.
- The metric is the hard part. A poor metric gives a prompt that is excellent at the wrong thing.
- Run again when you change models. Prompts do not always transfer.

## Prompt, retrieve or fine-tune?

| Problem | Reach for |
|---|---|
| It does not know a fact | Retrieval |
| It misunderstands the task | A better prompt and examples |
| Style or format drifts, at high volume | Fine-tuning |
| It is too slow or too dear | A smaller model, fine-tuned on a bigger one's output, if the licence allows |
| It cannot do it at all | A stronger model, or a smaller task |

> [!say] "A prompt change fixed one case and broke three."
> That tells me there's no regression set. I'd collect those four cases plus thirty or so others with expected results, and run every change against all of them. If one prompt keeps trading failures, it's doing too many jobs, so I'd split it: route first, then a specific prompt for each route.
