# PyTorch in practice
part: Practice
blurb: A training script you can trust, mixed precision, and more than one GPU.

## The skeleton

```python
torch.manual_seed(0)
model = Net().to(device)
optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=0.05)
scheduler = torch.optim.lr_scheduler.OneCycleLR(optimizer, 3e-4, total_steps=steps)

for step, (x, y) in enumerate(loader):
    x, y = x.to(device, non_blocking=True), y.to(device, non_blocking=True)
    with torch.autocast(device, dtype=torch.bfloat16):         # half the memory, faster
        loss = F.cross_entropy(model(x), y)
    optimizer.zero_grad(set_to_none=True)
    loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    optimizer.step(); scheduler.step()
    if step % 500 == 0: evaluate(model); save(model, optimizer, scheduler, step)
```

Save the optimiser and scheduler too. Adam without its memory restarts badly.

## Numbers with fewer bits

| Type | Bits | Range | Note |
|---|---|---|---|
| float32 | 32 | Huge | Safe default |
| float16 | 16 | Up to 65,504 | Small gradients become zero; needs **loss scaling** |
| bfloat16 | 16 | As float32 | Less exact, no scaling needed. Prefer it |

Loss scaling: multiply the loss by a large number so tiny gradients survive, and divide before the step. Keep the master weights in 32 bits, or small updates vanish when added.

## Is the GPU waiting for food?

Watch its use. If it swings between 0 and 100%, the data is slow. Test by training on the *same* batch over and over: if that is much faster, fix loading. Use several workers, pin memory, smaller stored images, and do random crops on the GPU.

After that: `torch.compile`, mixed precision, bigger batches, `channels_last` for CNNs.

## More than one GPU

| Method | Splits | Use when |
|---|---|---|
| **DDP** | The data. Each GPU has a full copy and gradients are averaged | The model fits on one GPU |
| **FSDP, ZeRO** | Also weights, gradients and optimiser state | It does not fit |
| **Tensor parallel** | Each matrix across GPUs | Very large layers, fast links |
| **Pipeline** | Layers across GPUs | Very deep models |

Count memory per parameter with Adam in full precision: 4 bytes weight + 4 gradient + 8 optimiser = **16 bytes**. A 7-billion model needs 112 GB before storing any activations. Hence the splitting.

With DDP: launch with `torchrun`, use a `DistributedSampler` and call `set_epoch` (or every epoch has the same order), save from one process only. The effective batch is per-GPU batch × GPUs, so revisit the learning rate.

## Reproducible enough

Fix seeds, log the config and commit, save the split. Exact bit-for-bit repeats on GPUs cost speed and are seldom needed. Instead run **three seeds** and report the range. If your improvement is smaller than the range, you have not improved anything.

> [!say] "Training is too slow. What do you do?"
> Measure first. I'd profile one step to see whether it's data, compute or communication. If repeating one batch is much faster, the loader is the problem. If it's compute, I'd use mixed precision, compile, and a bigger batch. If several GPUs scale badly, I'd look at gradient traffic and stragglers. And I'd ask if a smaller model or fewer steps would answer the question.
