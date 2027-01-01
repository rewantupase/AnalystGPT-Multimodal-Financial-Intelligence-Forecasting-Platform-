"""A small U-Net for 28x28 pictures. Used by the image-generation labs in volumes 3 and 4."""
import torch, torch.nn as nn, torch.nn.functional as F
class UNet(nn.Module):
    """Shrink to understand, grow to draw, with shortcuts for detail. Told the time t and, if given, a label."""
    def __init__(s, w=32, labels=11):
        super().__init__(); block = lambda a, b: nn.Sequential(nn.Conv2d(a, b, 3, padding=1), nn.GroupNorm(8, b), nn.SiLU(), nn.Conv2d(b, b, 3, padding=1), nn.GroupNorm(8, b), nn.SiLU())
        s.down1, s.down2, s.up, s.out = block(4, w), block(w, 3 * w), block(4 * w, w), nn.Conv2d(w, 4, 1)
        s.time = nn.Sequential(nn.Linear(8, 128), nn.SiLU(), nn.Linear(128, 4 * w)); s.label = nn.Embedding(labels, 4 * w); s.look = nn.MultiheadAttention(3 * w, 4, batch_first=True); s.norm = nn.GroupNorm(8, 3 * w); s.mid = block(3 * w, 3 * w); s.w = w
    def forward(s, x, t, label=None):
        m = s.time(torch.cos(t * torch.pi * torch.arange(8))) + (s.label(label) if label is not None else 0); m1, m2 = m[:, :s.w, None, None], m[:, s.w:, None, None]
        a = s.down1(F.pixel_unshuffle(x.view(-1, 1, 28, 28), 2)) + m1                       # 14x14, 4 pixels per cell
        b = s.down2(F.avg_pool2d(a, 2)) + m2; z = s.norm(b).flatten(2).transpose(1, 2)                                            # 7x7 = 49 cells
        b = b + s.look(z, z, z, need_weights=False)[0].transpose(1, 2).view_as(b); b = b + s.mid(b)   # every cell sees every other
        return F.pixel_shuffle(s.out(s.up(torch.cat([F.interpolate(b, scale_factor=2), a], 1))), 2).flatten(1)
