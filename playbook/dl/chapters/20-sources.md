# Sources
part: Get hired
blurb: Papers, free books and the limits of this volume.

## Free books and courses

- **Understanding Deep Learning**, Simon Prince ([udlbook.github.io](https://udlbook.github.io/udlbook/)): my first choice
- **Dive into Deep Learning** ([d2l.ai](https://d2l.ai/)): with code throughout
- **Deep Learning**, Goodfellow, Bengio and Courville ([deeplearningbook.org](https://www.deeplearningbook.org/))
- **Neural Networks: Zero to Hero**, Andrej Karpathy, on YouTube
- Karpathy's essay **A Recipe for Training Neural Networks**: the source of much debugging wisdom
- PyTorch's own tutorials

These are recommendations from general knowledge. The papers below were downloaded, and the figures I quote were checked in them.

## Papers checked

| Chapter | Papers |
|---|---|
| Signals | [He initialisation](https://arxiv.org/abs/1502.01852), [BatchNorm](https://arxiv.org/abs/1502.03167), [LayerNorm](https://arxiv.org/abs/1607.06450), [ResNet](https://arxiv.org/abs/1512.03385) |
| Optimisers | [Adam](https://arxiv.org/abs/1412.6980), [AdamW](https://arxiv.org/abs/1711.05101) |
| Overfitting | [Dropout](https://arxiv.org/abs/1207.0580), [mixup](https://arxiv.org/abs/1710.09412), [Deep double descent](https://arxiv.org/abs/1912.02292) |
| Vision | [YOLO](https://arxiv.org/abs/1506.02640), [U-Net](https://arxiv.org/abs/1505.04597), [EfficientNet](https://arxiv.org/abs/1905.11946), [ViT](https://arxiv.org/abs/2010.11929) |
| Sequences | [Bahdanau attention](https://arxiv.org/abs/1409.0473), [Seq2seq](https://arxiv.org/abs/1409.3215) |
| Generating | [VAE](https://arxiv.org/abs/1312.6114), [GAN](https://arxiv.org/abs/1406.2661), [Wasserstein GAN](https://arxiv.org/abs/1701.07875), [Flow matching](https://arxiv.org/abs/2210.02747) |
| Without labels | [SimCLR](https://arxiv.org/abs/2002.05709), [CLIP](https://arxiv.org/abs/2103.00020), [MAE](https://arxiv.org/abs/2111.06377) |
| Graphs | [GCN](https://arxiv.org/abs/1609.02907) |
| Small and fast | [Distillation](https://arxiv.org/abs/1503.02531), [Lottery tickets](https://arxiv.org/abs/1803.03635), [Mixed precision](https://arxiv.org/abs/1710.03740), [ZeRO](https://arxiv.org/abs/1910.02054) |

Data: MNIST, and [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) (MIT licence). Interview report: [1point3acres](https://www.1point3acres.com/interview/thread/1167208), read as a search summary.

## Limits

- Everything ran on a CPU with tiny networks and small images. The *directions* carry over to large models. The exact numbers do not.
- Most results are from one to three runs.
- Multi-GPU advice is not tested here. It follows the papers and PyTorch's documentation.
- The code sketches marked as such need downloads, and were not run.
