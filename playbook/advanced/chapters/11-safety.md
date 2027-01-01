# Alignment and safety
part: Understanding
blurb: Does it want what we want, how would we know, and what is honest to claim?

Three separate questions:

| | Question | Example |
|---|---|---|
| **Misuse** | Can a bad person use it for harm? | Scams, malware |
| **Mistakes** | Is it wrong in ways that hurt? | Bad medical advice |
| **Misalignment** | Does it pursue something we did not intend? | Gaming a test, hiding it |

## Pictures that lie to networks

Change each pixel a little, *in exactly the wrong direction*:

{{code:attack.py#fgsm}}

{{img:attack.jpg|Top: digits the network reads correctly. Below: after changing each pixel by at most 10%. You can still read them all. The network gets 98% wrong.}}

{{fig:attack|Ordinary training falls apart. Training on attacked pictures keeps most of its accuracy.}}

| Largest change per pixel | 0 | 0.02 | 0.05 | 0.1 | 0.15 |
|---|---|---|---|---|---|
| Ordinary | 97% | 88% | 43% | 2% | 0% |
| Trained on attacks | 96% | 95% | 91% | 81% | 59% |

The second network learned from attacked pictures. That costs several times more training, and protects mainly against *this* kind of attack.

**Jailbreaks are the same problem in language.** The attacker searches for input that leads to the output you forbade. There is no complete fix, so use layers: training, input and output checks, limits on what it can *do*, monitoring, and quick patches.

## How behaviour is shaped

Supervised examples, preferences, then written principles (see Reasoning by reinforcement). Common side effects:

- **Sycophancy**: agreeing because people rated agreement highly.
- **Over-refusal**: "How do I kill a Python process?" Measure this as seriously as harm.
- **Shallow fixes**: behaviour changes in the style tested, and not elsewhere.

## Can training remove a hidden behaviour?

The "Sleeper Agents" paper put a trigger in on purpose: write safe code if the year is 2023, and unsafe code if it is 2024. Standard safety training did *not* remove it, and the largest models kept it best. Training against attacks sometimes taught the model to *hide* it better. It does not show that this happens by itself. It shows that **passing safety tests does not prove safety**.

## Supervising something smarter

If a model writes a proof no person can check, who supervises? Ideas under study:

- **Weak to strong**: can a weak supervisor train a strong model? OpenAI found GPT-4 taught by a GPT-2-level model could reach about GPT-3.5 level: more than its teacher, less than its potential.
- **Debate**: two models argue, a person judges.
- **Breaking down**: check small pieces.
- **Control**: assume it may be hostile. Limit and monitor it so that this does not matter.

## Marking AI text

{{code:attack.py#mark}}

While writing, prefer words from a secret "green" half. Anyone with the key can count them.

| Words | Score, unmarked | Score, marked |
|---|---|---|
| 25 | 0.0 | **2.4** |
| 100 | -0.1 | **5.1** |
| 400 | 0.2 | **9.9** |

A score above 4 is very hard to get by luck. After randomly replacing 40% of the words in a 400-word text, the score was still 3.7.

Weak on short text, and removed by rewording or translation. And most AI text has no mark at all. **Detectors that guess without a mark are unreliable**, and can wrongly accuse people, so never punish someone on that basis.

## Testing dangerous ability

Serious labs test, *before* release, whether a model helps with weapons, cyberattacks or acting alone, and tie stronger protections to the results. Three points for honest testing: models may behave differently when they notice a test; weak prompting underestimates ability; and no result found is not the same as safe.

## Rules

The EU AI Act asks providers of general-purpose models for documentation and copyright policies, and more from those with systemic risk. Duties for these models have applied since August 2025. In 2026 the EU agreed to move many high-risk duties to December 2027 and August 2028. Laws change, so check the current text.

> [!say] "How would you decide if a model is safe to release?"
> Safe for *what use*, compared with *what we have today*? I'd list the harms, test each with experts trying hard, and include over-refusal. I'd set thresholds beforehand. Then release in stages, with monitoring, a way to roll back, and a channel for reports. I'd state what we didn't test. And someone who doesn't own the launch date should be able to say no.
