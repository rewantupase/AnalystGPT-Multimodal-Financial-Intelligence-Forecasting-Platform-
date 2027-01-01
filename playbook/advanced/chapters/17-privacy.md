# Private and federated learning
part: Beyond text
blurb: Learn from data you never see, and prove that no one person can be picked out.

Models leak. They can repeat training text word for word, and an attacker can often tell whether *you* were in the data. Removing names is not enough, since a few facts together identify most people.

## Federated learning: move the model, not the data

```dia
a 1 0 *Server|one model
b 0 1 Phone 1|trains here
c 1 1 Phone 2|trains here
d 2 1 Phone 3|trains here
a > b
a > c
a > d
```
caption: Each phone sends back changed weights only. The server averages them, and repeats.

{{code:privacy.py#fed}}

The trouble is that people differ. I gave ten phones handwritten digits, once mixed, and once with *one digit each*:

{{fig:fed|Same data in total. When each phone holds only one digit, they pull in different directions.}}

| | After 1 round | After 5 | After 30 |
|---|---|---|---|
| Mixed, 40 local steps | 88% | 91% | 92% |
| One digit each, 40 local steps | 37% | 74% | 86% |
| One digit each, 5 local steps | 54% | 77% | 87% |

Doing more work on each phone saves messages, which is the point of the method: its paper reported 10 to 100 times fewer rounds. But it also lets phones drift apart. Other realities: phones drop out, batteries, slow networks, and bad actors sending poison.

**And updates can leak.** From a gradient, one can sometimes rebuild the picture that made it. So federated learning is *not privacy by itself*. Add **secure aggregation**, where the server sees only the sum, and the next idea.

## Differential privacy: a mathematical promise

*The result would be almost the same without you.* If so, nobody can learn much about you from it.

Two steps: **limit** how much any one person can change the model, then **add noise** large enough to hide that.

{{code:privacy.py#dp}}

The strength is **epsilon**, ε. Smaller is more private. Roughly: below 1 is strong, 1 to 10 is common in practice, and far above 10 promises little.

The same digits, with 20,000 people and 60 steps:

| Noise | ε | Accuracy |
|---|---|---|
| None, clipping only | no promise | 90% |
| 20 | 1.9 | 90% |
| 50 | 0.8 | 89% |
| 120 | 0.3 | 85% |
| 400 | 0.1 | 61% |

With 20,000 people in the batch, the noise is shared among many, so the price is moderate. For *small groups* it is higher, and that is a fairness issue: rare cases lose the most accuracy.

ε adds up. Each query, each training run, each release spends some of the budget.

## Which tool for which fear?

| Fear | Tool |
|---|---|
| The server sees raw data | Federated learning, secure aggregation |
| The *finished model* leaks a person | **Differential privacy** |
| The cloud provider looks | Trusted hardware, encrypted computing (slow) |
| "Delete my data" | Keep lineage, retrain. True *unlearning* is unsolved |
| You need to share data | Synthetic data, **made with** differential privacy. Without it, it can leak too |

Ask first: do we need this data at all? The safest data is what you never collected.

> [!say] "Hospitals want a joint model but cannot share data."
> Federated learning keeps records on site. With few, reliable hospitals, it's simpler than with phones. I'd expect differences in machines and patients, so I'd compare each hospital's own model, the joint one, and the joint one fine-tuned locally. Since updates can leak, I'd add secure aggregation and differential privacy with a stated ε. Legal and ethics teams come in at the start, as the agreement takes longer than the code.
