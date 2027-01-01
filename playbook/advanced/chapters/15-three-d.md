# 3D and multimodal models
part: Beyond text
blurb: Turn photos into places you can walk through, and words and pictures into one space.

Take 50 photos of a room. Can you see it from a *new* angle? Two ideas made this work.

**NeRF** (2020): a small network answers "what colour and how dense is this point, seen from here?" For each pixel, ask along a ray and add up. Beautiful, and slow.

**Gaussian splatting** (2023): forget the network. Fill space with soft coloured blobs, each with a position, shape, colour and transparency, and adjust them until the photos match. Drawing blobs is what graphics cards do best, so it runs in real time.

## In two dimensions, from scratch

{{code:splat.py#splat}}

{{img:splat.jpg|The photo, then 300 blobs, then 2,500 blobs, all learned by gradient descent.}}

The photo needs 142,500 numbers (47,500 pixels, three colours each). The 2,500 blobs need 20,000, one seventh, and reach 31 dB against 24 dB for 300 blobs. Higher is closer to the photo, and above about 30 looks quite good.

The real thing adds a third dimension, camera positions, view-dependent colour, and steps that split large blobs or remove invisible ones.

**What both have in common**: a *differentiable renderer*. Because the drawing step has gradients, you can work backwards from picture to scene. That idea is used far beyond 3D.

| | NeRF | Splatting |
|---|---|---|
| Stored as | Network weights | Millions of blobs |
| Speed to view | Slow | **Real time** |
| Size | Small | Large |
| Editing | Hard | Easier |

Both struggle with mirrors, glass, moving things and places nobody photographed. For the last, generative models now fill in the gap with a *guess*. Label it as one.

## Multimodal language models

How does a language model see?

```dia
a 0 0 Picture
b 1 0 Cut in patches
c 2 0 Vision encoder
d 3 0 Small adapter|to word space
e 4 0 *Language model|patches + words
a > b
b > c
c > d
d > e
```
caption: To the language model, a picture becomes a few hundred strange "words".

**LLaVA** did this with two stages: train only the adapter on captions, then train on conversations about images. Cheap, and it set the pattern.

Two families: **join** ready-made parts, as above, or **early fusion**, where one model learns pictures, sound and text together from the start. The second can also *produce* images, and costs far more.

## Weak spots to test

- Counting beyond a handful, left and right, reading a clock or chart
- Small details. More patches help, and cost more
- **Trusting words over eyes**: ask "what colour is the dog?" when there is no dog
- Text hidden in images, which can carry an attack

> [!say] "How would you add vision to our text model?"
> I'd start with an existing multimodal model, as it's cheaper. If I had to build it: a strong pretrained vision encoder, a small adapter, our language model frozen at first. Train the adapter on captions, then tune on tasks like ours. I'd test for answers that ignore the image, by asking the same questions with the image removed. If the score hardly falls, it isn't looking.
