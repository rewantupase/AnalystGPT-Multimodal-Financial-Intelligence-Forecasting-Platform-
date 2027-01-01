# Images and video
part: Generative media
blurb: How text becomes a picture, what guidance does, and how to control the result.

## From noise to picture

Start with static. A network, shown the static and your words, says which direction looks more like a picture. Move a little. Repeat 20 to 50 times. (Volume 3 builds this from scratch.)

```dia
a 0 0 Your words
b 1 0 Text encoder|meaning as vectors
c 2 0 *Denoiser|repeat 20-50 times
d 3 0 Decoder|small code to pixels
e 2 1 Random noise|the seed
a > b
b > c
e > c
c > d
```
caption: Latent diffusion. The work happens on a small compressed picture, which is what made it affordable.

| Part | Today |
|---|---|
| Compressor (VAE) | Shrinks the picture, often 8 times on each side |
| Denoiser | Was a U-Net, now mostly a **diffusion transformer** |
| Text encoder | CLIP, T5, or a language model. Better encoder, better obedience |

## Guidance: how hard to listen

During training, hide the instruction 15% of the time. Now the network can draw *with* and *without* it. The gap between the two is what your words changed. **Exaggerate that gap.**

{{code:guidance.py#cfg}}

{{img:guidance.jpg|My small digit generator, asked for 0, 1, 4 and 7, three of each. From top: guidance 0, 1, 3 and 8.}}

| Guidance | Drew the digit I asked for | Variety |
|---|---|---|
| 0 (ignore me) | 9%, which is chance | 0.35 |
| 1 (as trained) | 90% | 0.29 |
| 3 | **100%** | 0.25 |
| 8 | 100% | 0.23 |
| *Real digits* | | *0.32* |

Obedience goes up, **variety goes down**. At 8, every 7 begins to look like the same 7. In large models, too much guidance also gives burnt colours and plastic faces. (Variety here is how much pixels differ between pictures of the same digit.)

The cost: two network runs per step. Many recent models learn the guided result directly and skip this.

## Getting what you want

| Need | Use |
|---|---|
| Pose, edges, depth | **ControlNet**: a copy of the network that reads your sketch, joined through connections that start at zero |
| A face or product | Reference images, or a small LoRA from 10 to 30 photos |
| A certain style | A LoRA, or style reference |
| Change one part | Inpainting: redraw inside a mask |
| Change by asking | An instruction-editing model |
| Exact text in the picture | A newer model, or **add the text with code afterwards** |

That last one matters. Prices, logos and legal text should never be drawn by a generator.

## Video

Same idea with time added: patches of space *and* time. What is hard: keeping a face the same, hands and physics, and cost, as a few seconds hold a hundred or more frames. Work in short shots, start from a fixed first image, and edit together. Expect to throw most attempts away, and budget for it.

## Is it good?

| Measure | Tells you | Blind to |
|---|---|---|
| FID | Whether a *set* looks like real pictures | Single images, your prompt |
| CLIP score | Whether it matches the words | Counting, who did what to whom |
| Question checks | "Are there three cups?" asked of a vision model | Beauty |
| People, side by side | What you care about | Slow |

Keep 50 fixed prompts and fixed seeds. Compare versions side by side, every time.

## Before launch

Block illegal and sexual content, and real people without consent. Check model and data licences. Add content credentials (C2PA) that record how it was made, and know that they can be stripped. Label AI content where the law asks.

> [!say] "Generate product photos for 50,000 items."
> The product must be exact, so I wouldn't generate the product. I'd cut out the real photo, generate only the background, match light and shadow, then check automatically that the product pixels are unchanged. A vision model screens for oddities, people review a sample, and the A/B test is on sales *and* returns, because a flattering wrong picture comes back.
