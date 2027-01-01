# Autoencoders and VAEs
part: Generating
blurb: Squeeze a picture into 16 numbers, then draw new ones. Hidden inside most image generators.

An **autoencoder** squeezes input through a narrow middle and tries to rebuild it. To succeed, the middle must hold what matters.

Uses: compress, remove noise, and find odd things (poor rebuild means unusual).

But pick a random point in the middle and you get rubbish, since nothing says the space between examples must make sense.

## VAE: make the middle smooth

A **variational** autoencoder adds two ideas. Encode each picture as a small *cloud*, not a point. And push all clouds towards one standard bell curve. Clouds overlap, gaps vanish, and random points decode to something.

{{code:generate.py#vae}}

$$loss = how badly was it rebuilt + how far is the cloud from standard$$

**The trick in the middle.** You cannot send a gradient through "pick a random number". So write the pick as `mean + spread × noise`. The noise comes from outside, and the gradient flows through mean and spread. This is the **reparameterisation trick**, and it is asked constantly.

{{img:vae.jpg|My VAE with 16 numbers in the middle. Top two rows: invented digits. Bottom row: walking in a straight line from one digit to another.}}

The bottom row shows what the smooth middle buys. But notice the soft, blurry look. The model is unsure, so it averages, and an average of sharp pictures is blurred.

## Two failures to know

- **Posterior collapse**: a strong decoder ignores the middle completely. Warm up the second loss term slowly, or weaken the decoder.
- **Too much pressure** (β too high): smooth and blurry. Too little: sharp rebuilds, poor samples.

**VQ-VAE** uses a fixed codebook in place of a cloud, so an image becomes a grid of *tokens*. A transformer can then write images the way it writes text.

## Where it lives today

Nearly every latent diffusion model starts with a VAE-like compressor. It shrinks the picture, the diffusion model works in the small space, and the decoder draws the pixels. When small text or faces come out broken, the compressor is sometimes to blame.

> [!say] "Explain the two VAE loss terms."
> The first rewards rebuilding the input, so the code keeps information. The second, a KL divergence, pulls each code's distribution to a standard normal, so the space has no gaps and I can sample from it. They pull against each other: one wants detail, the other simplicity. Together they're a lower bound on the data's likelihood.
