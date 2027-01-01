# Overfitting
part: Foundations
blurb: Dropout, mixup, augmentation and more, tested fairly. The result may surprise you.

A network with 200,000 weights can memorise 1,000 images easily. Training accuracy says 100%. New images say something else. That gap is **overfitting**.

## The tools

| Tool | Idea |
|---|---|
| **Weight decay** | Keep weights small |
| **Dropout** | Switch off random neurons, so none becomes indispensable |
| **Augmentation** | Shift, flip, crop: new pictures, same label |
| **Mixup** | Blend two pictures and their labels |
| **Label smoothing** | Aim for 90% sure, not 100% |
| **Early stopping** | Stop when validation stops improving |
| **More data** | The real answer |

{{code:regular.py#dropout}}

Dividing by 1 − p keeps the average the same, so at test time you simply switch it off.

{{code:regular.py#aug}}

## The 1,000-image challenge

Same small CNN, 1,000 garments, three runs each:

{{fig:regular|Every trick helped by less than half a point. Four times more data gave three.}}

| | Training | Unseen |
|---|---|---|
| Nothing | 100% | 83.4% |
| Dropout | 99.7% | 83.7% |
| Augmentation | 95.1% | 83.8% |
| **All of them together** | 91.6% | **83.2%** |
| 4× more data | 95.4% | **86.3%** |

Differences between runs were up to 0.7 points, so **I cannot honestly say any of these tricks beat another**. And piling them all on made things slightly *worse*: with a short training budget, the network no longer had time to learn.

Why so little, when papers show large gains? The garments are already centred and the right way up, so shifting them teaches little. The network is small and training is short. On large photos with a large model and long training, augmentation and mixup matter a great deal.

**The lesson is the habit**: change one thing, run several seeds, and compare with getting more data.

## Choosing augmentations

Ask: *would this still be correct, and could it happen in real life?*

- Mirror a cat: fine. Mirror a **6 or a road sign**: wrong.
- Brightness for outdoor photos: yes. For medical scans, where brightness has meaning: careful.
- Never augment the validation or test set (unless averaging several views on purpose).

## Bigger can be better: double descent

The old rule says test error falls and then rises as models grow. Modern networks are far beyond the point of memorising everything, and still work well.

{{fig:double|Random features and least squares, on 400 images with 20% wrong labels. Worst exactly where the model can only just fit the data.}}

With about as many features as examples, there is one way to fit everything, including the wrong labels, and it is a wild one. With many more, there are countless ways, and the solution chosen is the smoothest. Error peaks at 88%, then falls to **32%**, lower than the best small model at 34% to 35%.

> [!say] "Your model overfits. What do you do?"
> Get more data, or use a pretrained model, since those give the most. Then augmentation that matches real variation. Then weight decay and dropout, tuned with a few seeds, as their effects are often small. Early stopping always. I'd also check that it's truly overfitting and not a validation set that differs from training, because the cure is different.
