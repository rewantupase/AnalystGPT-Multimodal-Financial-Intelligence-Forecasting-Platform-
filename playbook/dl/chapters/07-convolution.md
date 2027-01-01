# Convolutions
part: Vision
blurb: One small window, used everywhere. A network four times smaller that survives being moved.

{{img:fashion.jpg|Fashion-MNIST: 70,000 garments in 10 classes, 28×28 pixels. Harder than digits, and small enough for a laptop.}}

A dense layer treats each pixel as unrelated to the next. Move a shoe two pixels and it looks like a completely new input. A **convolution** slides one small window across the picture and looks for the same pattern everywhere.

{{code:cnn.py#conv}}

{{img:filters.jpg|The same window idea with four different weights. From left: original, blur, upright edges, level edges. A CNN learns its own.}}

Two gains: **few weights**, because they are shared, and **position does not matter much**.

## The proof

{{fig:shift|Both networks were trained on centred garments, then shown shifted ones. Nobody taught either about shifting.}}

| | Weights | Accuracy | After a 4-pixel shift |
|---|---|---|---|
| Dense | 101,770 | 88.4% | **17%** |
| CNN | **24,170** | **89.1%** | **66%** |

A quarter of the weights, slightly better when centred, and vastly better when moved. It is not perfectly immune: stepping by 2 and the picture's edges break the symmetry. Training with shifted images closes more of the gap.

## The arithmetic they will ask for

$$output size = (input + 2 × padding − kernel) / stride + 1$$

Input 28, kernel 3, padding 1, stride 1 gives 28. With stride 2, round down: 14.

**Receptive field**: how much of the original picture one output can see. Two 3×3 layers see 5×5, three see 7×7, with fewer weights than one large window and more bends. Pooling or stride doubles how fast it grows.

### Try it

{{widget:conv}}

## The network

{{code:cnn.py#net}}

The pattern to copy: shrink the picture, widen the channels, then **average over positions** and use one small dense layer. Averaging replaces the enormous flatten layer and accepts any image size.

| Piece | Job |
|---|---|
| Pooling or stride | Shrink; see wider |
| 1×1 convolution | Mix channels, change their number |
| Depthwise + 1×1 | Far fewer multiplications; used in MobileNet |
| Dilated convolution | See wider without shrinking |
| Transposed, or resize + convolution | Grow the picture back |

## Read the mistakes

{{fig:confusion|CNN results, per 100 garments of each kind. Blank cells are below 1.}}

Shirts are the hard class: they get taken for T-shirts, pullovers and coats. At 28 pixels, so would you. This picture tells you what to do next (sharper images, not more layers), and accuracy alone never would.

> [!say] "Why convolutions for images, and not dense layers?"
> They build in two true facts about images: nearby pixels belong together, and a pattern means the same thing anywhere. Sharing weights means far fewer parameters, so less data is needed. With enormous data, vision transformers can learn these facts for themselves, so the advantage is strongest when data is limited.
