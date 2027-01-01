# GANs
part: Generating
blurb: A forger against a detective. Brilliant, unstable, and still useful for speed.

One network forges. Another tries to catch it. Each improves the other, until the detective can only guess.

```dia
a 0 0 Random|noise
b 1 0 *Forger|generator
c 2 0 Fake picture
d 2 1 Real picture
e 3 0 Detective|discriminator
a > b
b > c
c > e
d > e
e >> b
```
caption: The forger never sees a real picture. It learns only from the detective's gradient.

{{code:generate.py#gan}}

**Look at `detach()`.** When training the detective, the forger must not change. And the forger's loss is "make it say real", not "stop it saying fake": the second has almost no gradient at the start, when the detective wins easily.

{{img:gan.jpg|My GAN's digits after 8,000 steps. Strokes are sharper than the VAE's, and some are not digits at all.}}

{{fig:ganloss|These curves do not tell you if the pictures are good. In a GAN, falling loss is not progress.}}

## What goes wrong

| Problem | Sign | Try |
|---|---|---|
| **Mode collapse** | The same few pictures, again and again | Show the detective small groups; Wasserstein loss |
| Detective too strong | Forger stops improving | Slow it, add dropout, add a gradient penalty |
| Endless chasing | Quality goes up and down | Lower rates, average the forger's weights over time |

**Wasserstein GAN** replaces "real or fake?" with "how far apart are the two sets?", which still gives a useful direction when they do not overlap.

## Judging generators

**FID** compares features of many real and generated pictures. Lower is better. It needs thousands of images, and only makes sense when compared under the same setup. Always look at the pictures too, and check for copies of the training set.

I trained a separate classifier and counted how often it was over 90% sure which digit it saw:

| | Clear digits |
|---|---|
| Real test images | 85% |
| VAE | 49% |
| GAN | 54% |
| Flow model (next chapter) | 49% |

All three are far from real, and my GAN scored highest. That says little about the methods: each had a few minutes on a CPU. This score also cannot see blur or variety. With serious training, diffusion and flow models overtook GANs.

## Still used for

Very fast, single-step generation; sharpening and enlarging images; and as an *extra* loss that makes diffusion models and compressors sharp, including when squeezing 50 steps into a few.

> [!say] "What is mode collapse?"
> The generator finds a few outputs that fool the discriminator and stops covering the rest of the data. The loss can look fine, so I'd check by measuring variety, for example how samples spread over classes. Fixes include Wasserstein loss with a gradient penalty, letting the discriminator see groups of samples, or choosing diffusion if coverage matters more than speed.
