# Vision in practice
part: Vision
blurb: ResNet to ViT, transfer learning, detection and segmentation.

## Architectures in one table

| Model | Its one idea |
|---|---|
| LeNet, AlexNet | Convolutions work; then GPUs made them big |
| VGG | Only 3×3 windows, stacked |
| **ResNet** | Skip connections. Still the baseline to beat |
| MobileNet, EfficientNet | Cheap convolutions; scale depth, width and resolution together |
| **ViT** | Cut the picture into patches, treat them as words |
| ConvNeXt | A CNN with modern training does as well as a ViT |
| CLIP, DINO | Pretrained features that work for nearly anything |

{{code:practice.py#vit}}

On Fashion-MNIST this tiny ViT got **87.7%** with 155,000 weights. The CNN got **89.1%** with 24,000. That is exactly what the ViT paper warns of: without the built-in assumptions of convolution, transformers need large-scale training to shine. With a pretrained ViT the result would flip.

## Transfer learning: do this first

Nobody trains vision models from nothing at work. Take one trained on millions of images, and change the end.

```python
import timm, torch
model = timm.create_model("resnet50", pretrained=True, num_classes=5)
head = set(model.get_classifier().parameters())
optimizer = torch.optim.AdamW([
    {"params": [p for p in model.parameters() if p not in head], "lr": 1e-5},
    {"params": list(head), "lr": 1e-3}])             # new part learns fast, old part gently
```

(This sketch needs a download, so it is not one of the tested labs.)

| You have | Do |
|---|---|
| Under 1,000 images | Freeze the body, train only the last layer |
| A few thousand | Fine-tune everything with a low rate |
| Images unlike photos (X-rays, satellite) | Fine-tune more layers; look for a model trained on that kind |

Use **the same normalisation the model was trained with**. In my bug test, forgetting this at test time took accuracy from 85% to 12%.

## Detection: what, and where

{{img:nms.jpg|A detector fires many times at one object. Suppression keeps the best. Boxes are simulated; photo by vultilion, CC BY 2.0.}}

{{code:detect.py#nms}}

**IoU** (intersection over union) scores a box: overlap ÷ total area. Two 2×2 squares offset by 1 overlap by 1 and cover 7, so 1/7 = 0.14. A common bar for "correct" is 0.5.

| Family | How | Note |
|---|---|---|
| Two-stage (Faster R-CNN) | Propose regions, then classify | Accurate, slower |
| One-stage (YOLO) | Predict all boxes in one pass | Real time: 45 frames a second in the 2016 paper |
| Set-based (DETR) | Predict a set, match to truth | No suppression needed |

**mAP**: for each class, sort by confidence, draw precision against recall, take the area. Average over classes, and usually over several IoU bars.

Most boxes in any picture are background. **Focal loss** turns down the volume on easy examples so the rare hard ones are heard.

## Segmentation: every pixel

A **U-Net** shrinks the picture to understand it, grows it back to draw, and uses skip connections to carry fine detail across.

```dia
a 0 0 Full picture
b 0 1 Half size
c 0 2 Quarter size
f 2 2 *Small, deep|what is it?
d 2 1 Half size
e 2 0 Full mask
a > b
b > c
c > f
f > d
d > e
b > d : detail
a > e : detail
```
caption: The same shape sits inside many image generators.

Score it with IoU or **Dice** = 2 × overlap / (size A + size B). Dice as a *loss* helps when the object is tiny: with 1% tumour pixels, plain cross-entropy is happy to predict "nothing".

Segment Anything and similar models now give good masks with no training. Try one before you label a thousand images.

> [!say] "Detect defects on a production line with 200 defect images."
> I'd start by asking what a miss costs against a false stop. Then a pretrained backbone, heavy but *realistic* augmentation, and a split by production batch so near-identical images don't sit on both sides. Since normal images are plentiful, I'd also try anomaly detection on features, which only needs good parts. Then set the threshold by cost, and send uncertain ones to a person, whose answers become new labels.
