# Training and fine-tuning
part: Language models
blurb: From raw text to a helpful assistant, plus LoRA, DPO and when not to fine-tune.

```dia
a 0 0 Pretraining|predict next token|on trillions of tokens
b 1 0 Instruction tuning|learn to answer|from examples
c 2 0 Preference tuning|learn which answer|people prefer
d 3 0 *Reasoning RL|reward verifiably|correct answers
a > b : base model
b > c : follows orders
c > d : assistant
```
caption: A typical recipe. Labs reorder and repeat these stages.

## Pretraining, briefly

You will probably never pretrain a large model, but you will be asked about it.

**Scaling laws.** Loss falls predictably as you add parameters, data and compute. The Chinchilla paper trained over 400 models and concluded that model size and training tokens should grow *equally*. Its own 70B model used 1.4 trillion tokens, about **20 tokens per parameter**. Many later models train on far more than that on purpose: extra training costs money once, while a smaller model saves money on every request.

**Data quality wins.** Deduplicate, filter junk, balance sources, and remove benchmark questions.

**Splitting work across GPUs:**

| Method | What is split |
|---|---|
| Data parallel | Each GPU has the full model and a different batch |
| FSDP or ZeRO | Weights, gradients and optimiser state are sharded |
| Tensor parallel | Each matrix is cut across GPUs |
| Pipeline parallel | Different layers live on different GPUs |

**Memory rule of thumb**: full fine-tuning with Adam in mixed precision needs about 16 bytes per parameter, before activations. An 8B model needs about 128 GB. That is why LoRA exists.

## Should you fine-tune at all?

```dia
a 1 0 Output not good enough
b 0 1 Missing facts?
c 1 1 Wrong style or|format?
d 2 1 Too slow or|too expensive?
e 0 2 *RAG
f 1 2 *Better prompt,|then fine-tune
g 2 2 *Distil to a|smaller model
a > b
a > c
a > d
b > e
c > f
d > g
```
caption: Fine-tuning teaches behaviour. Retrieval supplies facts.

Climb this ladder in order and stop when it works: clearer prompt, a few examples, RAG, then fine-tuning. Each step costs more to build and much more to maintain. A fine-tuned model is also frozen in time; when a better base model ships you must do it again.

## LoRA: train a thin patch

The idea: the *change* needed to adapt a model is simple even though the model is not. So freeze the big matrix W and learn a low-rank correction beside it.

$$W′ = W + (α/r) · B A$$

{{code:finetune.py#lora}}

For a 4096 × 4096 matrix with r = 8, you train 65,536 numbers in place of 16.8 million: **0.39%**. The lab also asserts that merging gives the same output, so LoRA adds no latency once merged. If you keep adapters separate, one base model can serve hundreds of customers.

**QLoRA** stores the frozen base in 4 bits and trains LoRA on top. The paper cut fine-tuning a 65B model from over 780 GB of GPU memory to under 48 GB.

| Setting | Start with |
|---|---|
| Rank r | 8 to 16; raise if it underfits |
| Learning rate | 1e-4 to 2e-4 |
| Epochs | 1 to 3; watch validation loss |
| Data | 500 to 5,000 excellent examples beat 50,000 mediocre ones |

These are starting points, not laws. Two bugs cause most failures: using a **different chat template** in training and serving, and computing loss on the **user's** tokens as well as the assistant's.

## Preference tuning: RLHF and DPO

People find it easier to say which of two answers is better than to write a perfect one.

**RLHF**: train a reward model on those choices, then use reinforcement learning (PPO) to raise the reward, with a KL penalty so the model does not drift into nonsense that happens to score well.

**DPO** skips the reward model and the RL. It directly raises the probability of the preferred answer *relative to the original model*:

{{code:finetune.py#dpo}}

When the new model equals the reference, loss is ln 2 = 0.693. As it learns to favour the good answers more than the reference did, loss falls. β controls how closely it stays to the reference.

**GRPO** was used to train DeepSeek-R1. Sample a group of answers to one question, score each with a checker (is the maths right? do the tests pass?), and push towards those above the group's average. The group average replaces PPO's separate critic network.

> [!trap] Reward hacking
> The model optimises what you measure, not what you meant. Reward length and you get waffle. Reward "tests pass" and it may edit the tests. Read samples throughout training, not only the reward curve.

## Distillation

Train a small student to copy a large teacher, using the teacher's outputs or its full probabilities. Probabilities carry more information: "70% cat, 25% lynx" teaches more than "cat". Check the teacher's licence and terms before you use its outputs to train anything.

> [!say] "When would you fine-tune instead of using RAG?"
> They solve different problems. RAG is for facts that change or need citations. Fine-tuning is for behaviour: a format, a tone, a narrow skill, or making a small model do a big model's job cheaply. I'd first show with an eval that prompting falls short, and I'd often combine them, for example a fine-tuned small model reading retrieved documents.
