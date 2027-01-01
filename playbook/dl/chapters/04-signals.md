# Keeping signals alive
part: Foundations
blurb: Initialisation, normalisation and skip connections. Why deep networks failed, and what fixed them.

A deep network is a long chain of multiplications. If each link multiplies by 1.3, thirty links give 2,600. If each gives 0.7, you get 0.00002. Signals **explode** or **vanish**, forwards and backwards alike.

## Start with the right size

{{fig:signal|Random data through 30 ReLU layers, before any training. Only the scale of the starting weights differs.}}

{{code:init.py#signal}}

| Starting weights | Spread at layer 1 | Spread at layer 30 |
|---|---|---|
| Too small | 0.58 | **0.00003** |
| He initialisation | 0.83 | 0.70 |
| Too big | 1.05 | **865** |

**Why √(2/n)?** Adding n random terms multiplies the variance by n, so divide the variance by n. ReLU throws away half the signal, so multiply by 2. That is **He initialisation**. For tanh, drop the 2: **Xavier**.

**Never start all weights equal.** Every neuron would compute the same thing, get the same gradient, and stay identical forever.

## Depth breaks things, and two fixes

{{fig:depthnet|Fashion images, 600 training steps. Plain networks collapse with depth. Skip connections with normalisation barely notice.}}

| Hidden layers | 2 | 8 | 20 | 40 |
|---|---|---|---|---|
| Plain | 84% | 79% | 29% | **10%** |
| With LayerNorm | 84% | 84% | 73% | **10%** |
| With skip + LayerNorm | 85% | 85% | 85% | **83%** |

10% is pure guessing. Notice that normalisation *alone* did not save 40 layers. The skip did.

### Skip connections

Instead of output = f(x), use output = **x + f(x)**. If a layer has nothing useful to add, it can do nothing. And the gradient has a direct road: the slope of x + f(x) is 1 + f′(x), and that 1 never vanishes.

The ResNet paper used this to train networks of up to 152 layers, and showed that plain deep networks had *higher training error*. So depth was failing to train, not overfitting.

### Normalisation

Rescale values to mean 0 and spread 1, then let the network learn its own scale and shift.

| | Averages over | Use |
|---|---|---|
| BatchNorm | The batch, per channel | CNNs with decent batch sizes |
| LayerNorm | One example's features | Transformers, RNNs |
| GroupNorm | Groups of channels | CNNs with tiny batches, diffusion |
| RMSNorm | Like LayerNorm, without the mean | Most modern language models |

BatchNorm behaves **differently in training and testing**: batch statistics in training, running averages in testing. Forget `model.eval()` and results depend on whoever else is in the batch. In my test, with batches of 8, accuracy fell from 85% to 77%, though dropout shares that blame.

Put the norm *before* the layer, inside the branch ("pre-norm"), so the main road stays clean. Deep transformers do this.

> [!say] "Your loss is NaN."
> I'd find the first bad value, not the last. Lower the learning rate and turn on gradient clipping to see if it's an explosion. Check inputs for NaN, any log of zero or division by zero, and half precision overflowing. PyTorch's anomaly detection names the operation that first produced it. If it happens at step one it's data or initialisation; if it's later, it's usually the learning rate.

**Gradient clipping** caps the total length of the gradient, usually at 1.0. It is cheap insurance, and standard for transformers and RNNs.
