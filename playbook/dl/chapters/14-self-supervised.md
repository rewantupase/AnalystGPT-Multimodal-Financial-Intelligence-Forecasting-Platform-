# Learning without labels
part: Beyond images
blurb: Make the data ask its own questions. Measured with 50, 200, 1,000 and 5,000 labels.

Labels are slow and costly. Raw data is free. **Self-supervised learning** hides something and asks the model to find it. To succeed, it must learn structure.

| Puzzle | Example |
|---|---|
| Predict the next piece | GPT |
| Fill in the hidden part | BERT; MAE hides 75% of an image |
| Are these two views the same thing? | SimCLR, DINO |
| Does this caption match this picture? | CLIP, from 400 million pairs |

## Contrastive learning

Take one picture, change it two ways (crop, shift, flip, brightness). Their vectors should be close. Everyone else in the batch should be far.

{{code:represent.py#nce}}

It is ordinary cross-entropy with the question "which of these is my partner?" So **bigger batches help**, as they give harder questions.

**The changes you pick decide what it learns.** If you flip colours, it learns that colour does not matter. Fine for shapes, a disaster for sorting flowers.

## Does it help? An honest test

I trained a small network on garments with **no labels**, then a simple classifier on top with a few labels.

{{fig:fewlabels|Accuracy on 10,000 unseen garments. All three use the same few labels.}}

| Labels | 50 | 200 | 1,000 | 5,000 |
|---|---|---|---|---|
| Raw pixels + logistic | 56% | 73% | 80% | 83% |
| From scratch | **60%** | 73% | 81% | 85% |
| Trained on digits first | 53% | 73% | 81% | 85% |
| Contrastive, no labels | 58% | **74%** | **82%** | **86%** |

Be honest about these. The gain is **about one to two points**, and with 50 labels training from scratch did better. My network is tiny, training took a minute or so, and these images are simple. The published gains come from large models, long training and richer images. In real work, **downloading a strong pretrained model beats doing this yourself**, unless your data is unusual, such as medical scans or machine sensors.

Training on digits first helped garments hardly at all. Transfer works when the source resembles the target.

## Collapse

If you only pull pairs together, the lazy answer is to give everything the same vector. Loss zero, nothing learned. Ways out: push others apart (SimCLR), a slow-moving teacher (BYOL, DINO), or rules that keep the numbers varied (VICReg).

## CLIP, and why it matters

Two encoders, one for images and one for text, trained so that matching pairs agree. Then classify with **no training**: compare a photo with "a photo of a dog", "a photo of a cat", and take the closest. The same space powers image search and guides image generators.

> [!say] "We have a million images and 2,000 labels."
> First, take a strong pretrained model, freeze it, and train a linear layer on the labels. That's an afternoon, and a baseline. Then fine-tune. If our images look nothing like ordinary photos, I'd continue self-supervised training on the million before fine-tuning. I'd also use the model to choose which images to label next, as the most uncertain or unusual are worth more than random ones.
