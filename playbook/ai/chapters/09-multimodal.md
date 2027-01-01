# Diffusion and multimodal
part: Language models
blurb: How image generators remove noise, and how models learn to see.

## Diffusion: learn to clean, then start from static

Take a photo and add a little noise. Repeat until nothing is left but static. That direction is easy. Train a network to undo one step, and you can start from pure static and walk back to a picture that never existed.

{{img:noise.jpg|A real photograph with 0%, 30%, 75% and 98% of its signal power replaced by noise. The model is trained to answer one question: what noise was added?}}

The maths has a pleasant shortcut: you can jump to any noise level in one go, so training needs no loop.

$$x<sub>t</sub> = √ᾱ<sub>t</sub> · x<sub>0</sub> + √(1 − ᾱ<sub>t</sub>) · ε$$

{{code:diffusion.py#ddpm}}

{{fig:ddpm|This code generating points, trained on a two-crescent shape. It begins as a random cloud. Nobody told it about crescents.}}

The original DDPM used 1,000 steps. Better samplers and distilled models cut that to a few dozen, or even one to four.

**What production image models add:**

| Part | Job |
|---|---|
| **Autoencoder (VAE)** | Work in a small compressed space, not on pixels. This is "latent" diffusion |
| **Text encoder** | Turn the prompt into vectors the model attends to |
| **Classifier-free guidance** | Predict with and without the prompt, then exaggerate the difference. Higher follows the prompt more but looks less natural |
| **DiT** | A transformer as the denoiser, replacing the older U-Net |
| **Flow matching** | Learn a straighter path from noise to image, so fewer steps |
| **ControlNet, LoRA** | Add control by pose or edges, or a new style |

| Family | Strength | Weakness |
|---|---|---|
| GAN | One fast step | Unstable; may produce little variety |
| VAE | Smooth, usable latent space | Blurry |
| Diffusion | Quality and variety | Many steps |
| Autoregressive | Shares the LLM stack | Slow for large images |

## Seeing: cut the picture into tokens

A **Vision Transformer** slices an image into patches, turns each into a vector, and runs a normal transformer.

{{img:patches.jpg|A 400-pixel square cut into 64 patches. To the model, this is a 64-token sentence.}}

A 1024 × 1024 image in 16-pixel patches is 4,096 tokens, so resolution costs real money. Models usually merge or pool patches. If small print is unreadable to your model, crop and zoom before you blame the prompt.

## CLIP: pictures and words in one space

Show a model a batch of images and captions. Pull each true pair together and push all other combinations apart. Now "a photo of a dog" sits near photos of dogs, and you can search images with text or classify without training.

```dia
a 0 0 Image
b 1 0 Image encoder
c 0 1 Caption
d 1 1 Text encoder
e 2 0 *Shared space|true pairs close,|others far
a > b
c > d
b > e
d > e
```
caption: Contrastive learning. The other captions in the batch serve as the wrong answers.

**Vision-language models** go further. A vision encoder makes patch vectors, a small projector maps them into the LLM's space, and the LLM reads them as if they were words.

**Speech**: audio becomes a spectrogram (a picture of sound), then a transformer. For a voice assistant, the total delay budget is what matters: detect end of speech, transcribe, first LLM token, first audio. Stream every stage, and let the user interrupt.

> [!real] Documents are the multimodal job you will actually get
> Invoices, filings and scans break text-only pipelines, because tables lose their structure. A solid approach: use the PDF's text layer when there is one, use a vision model for tables and scans, extract into a strict schema, then check with arithmetic (do the line items add up to the total?). Send failures to a person.
