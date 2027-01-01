# Diffusion and flow matching
part: Generating
blurb: Learn which way to walk from noise to a picture. The engine behind modern image and video models.

Making a picture in one jump is hard. Removing a *little* noise is easy. So do the easy thing many times.

## Flow matching: the simple version

1. Take a real picture and some random noise.
2. Draw a **straight line** between them.
3. Pick a random point on the line. Ask the network: *which way, and how fast?*
4. To generate, start at noise and follow the arrows.

{{code:generate.py#flow}}

The training target is just `picture − noise`. No rival network, no balance to keep. One ordinary squared error, which falls steadily and lets you sleep.

{{img:flow.jpg|My flow model: a small U-Net trained for about six minutes on a CPU, 50 steps per picture. The strokes are crisp, but several are not real digits yet. Longer training would help.}}

**But lines cross!** At a given point, different pictures pull in different directions. The network learns the *average* direction, so the real paths bend. That is why you need several steps.

| Steps | 1 | 2 | 5 | 20 | 50 |
|---|---|---|---|---|---|
| Clear digits | 19% | 11% | 34% | 47% | 50% |

"Clear" means that a separate classifier is over 90% sure. Real digits score 85%. More steps help, and the gain flattens after about 20. (One step gives a soft average, which the classifier sometimes mistakes for a digit. Look at the pictures, not only the score.)

## And diffusion?

The same idea, told differently. Add noise little by little in a fixed schedule, and train a network to predict the noise that was added. Predicting noise, the clean picture, or the direction are three ways to ask the same question, and you can convert between them.

| | Diffusion (DDPM) | Flow matching |
|---|---|---|
| Path | Curved, set by a schedule | Straight line |
| Target | The noise | Picture minus noise |
| Sampling | Random or fixed steps | Follow an equation |
| Typical steps | 20 to 1,000 | 10 to 50 |

Volume 1 has DDPM in two dimensions, where you can watch the points move.

## Making it fast

- **Better solvers**: use the curve of the path, not only its slope.
- **Distillation**: train a student to do in 1 to 4 steps what the teacher did in 50.
- **Work small**: run on a compressed picture from a VAE.

## Making it obey

Feed the label or text in through cross-attention or by adjusting the norms. Then use **guidance**: exaggerate the difference the words make. Volume 4 builds this.

## Which generator?

| | Sharp | Varied | Fast | Stable to train |
|---|---|---|---|---|
| VAE | No | Yes | Yes | Yes |
| GAN | Yes | Risky | **Yes** | No |
| Diffusion, flow | **Yes** | **Yes** | No | **Yes** |
| Autoregressive | Yes | Yes | No | Yes |

> [!say] "Explain diffusion to me simply."
> Take a photo and slowly add static until nothing is left. Train a network to undo one small step of that. Then begin with pure static and apply it again and again, and a new picture appears. It works because each small step is an easy prediction problem, and because the training target is simple and stable.
