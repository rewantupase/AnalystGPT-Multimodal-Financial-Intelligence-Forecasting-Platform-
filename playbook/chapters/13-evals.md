# Evals
part: AI engineering
blurb: Proving that a change made things better. The skill that separates seniors from demos.

Without evals you are choosing by vibes. You fix one example, break three others, and find out from customers. This is the skill to show off, because most candidates cannot.

```dia
a 0 0 Real traffic
b 1 0 Read failures|and group them
c 2 0 *Eval set
d 3 0 Change|something
e 3 1 Compare on|same questions
f 2 1 Ship to a few
a > b
b > c
c > d
d > e
e > f : better
f >> a : watch
```
caption: The loop that improves a product. Reading failures comes before choosing metrics.

## Build the first set this week

1. Collect 50 real questions. If you have no users, write them with someone who does the job.
2. Run your system. Read **every** output. Write one sentence on what is wrong with each.
3. Group the notes. You will find about five failure types.
4. Write a check for each type.
5. Add every production bug from now on.

Cover typical cases, hard cases, cases with **no answer** (does it admit that?), and hostile ones. Keep a held-out part you do not tune on.

## Choose the cheapest check that works

| Check | Example | Use for |
|---|---|---|
| Code | JSON is valid, number matches, quote exists in source | Everything you can |
| Reference | Same meaning as the known answer | Factual questions |
| LLM judge | "Is every claim supported by the passages?" | Fuzzy qualities |
| Human | Expert review | Truth, and checking the judge |

### For RAG, score the halves separately

| Metric | Question |
|---|---|
| Recall@k | Did we fetch the right passage? |
| MRR, NDCG | How near the top? |
| Faithfulness | Is every claim supported by the passages? |
| Correctness | Is the answer actually right? |
| Abstention | Does it say "not found" when it should? |

Faithful and correct are different. An answer can faithfully repeat an outdated document.

## LLM judges, and their biases

The MT-Bench paper found strong judges agreed with humans over 80% of the time, about as often as humans agree with each other. It also documented three biases:

- **Position**: favours an answer because of where it appears. Fix: judge both orders.
- **Verbosity**: favours longer answers. Fix: say length earns nothing, and check it.
- **Self-enhancement**: may favour its own style. Fix: use a different model family.

Ask narrow yes/no questions, one quality at a time. "Rate helpfulness 1 to 10" gives noise.

**Test the judge.** Label 100 examples yourself and compare. Do not use raw agreement. Suppose 90 of 100 answers are good and a lazy judge always says "good":

| Judge | Agreement | Cohen's κ |
|---|---|---|
| Always says "good" | 90% | **0.00** |
| Real judge, 5 mistakes | 95% | **0.73** |

κ removes the agreement you would get by luck. The lazy judge is exposed at once.

{{code:evals.py#boot}}

## Is the improvement real?

{{fig:evalsize|If true accuracy is 80%, this is the range your measurement could easily land in. With 50 questions, a 5-point "gain" is often nothing.}}

Halving the uncertainty takes four times the questions. There is a cheaper trick: run both versions on the **same** questions and compare pair by pair. In my example with 200 questions, version B went from 78% to 83%. The unpaired ranges overlap, but the paired bootstrap gives a gain of 5 points with a 95% interval of 1 to 9. It is above zero, so probably real.

> [!trap] Benchmark scores
> Public benchmarks leak into training data, and they are not your task. Use them to shortlist models, and your own set to choose.

## In production

- Run quick evals in CI. **Fail the build** if a key score drops.
- Release to 5% of users, then A/B test on something the business cares about.
- Watch behaviour as well as thumbs: retries, edits, copy, hand-offs to a person. Few users click thumbs.
- Grade a sample of live traffic daily with your checked judge.

> [!say] "How do you know your AI feature works?"
> I start from what success means for the user, then read real outputs to see how it fails. I turn each failure type into a check: code where possible, a judge I've validated against human labels where not. That set runs in CI on every prompt or model change, with paired comparison so I don't chase noise. Then a small rollout measured on the business metric, and live failures flow back into the set.
