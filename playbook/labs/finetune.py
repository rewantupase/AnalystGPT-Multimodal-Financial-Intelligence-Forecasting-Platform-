"""LoRA and DPO in their smallest honest form."""
import torch, torch.nn as nn, torch.nn.functional as F
from plot import record
torch.manual_seed(0)
# region lora
class LoRA(nn.Module):
    """Freeze a big matrix; learn a thin correction B @ A beside it."""
    def __init__(self, base: nn.Linear, r=8, alpha=16):
        super().__init__()
        self.base = base.requires_grad_(False)
        self.A = nn.Parameter(torch.randn(r, base.in_features) / r ** 0.5)
        self.B = nn.Parameter(torch.zeros(base.out_features, r))  # zero: starts as a no-op
        self.scale = alpha / r

    def forward(self, x):
        return self.base(x) + (x @ self.A.T @ self.B.T) * self.scale

    def merge(self):                       # after training: fold in, zero extra latency
        self.base.weight.data += self.scale * self.B @ self.A
        return self.base
# endregion
# region dpo
def dpo_loss(pi_good, pi_bad, ref_good, ref_bad, beta=0.1):
    """Each input: summed log-prob of a whole answer under the new / frozen model."""
    margin = (pi_good - ref_good) - (pi_bad - ref_bad)
    return -F.logsigmoid(beta * margin).mean()
# endregion
if __name__ == "__main__":
    base = nn.Linear(4096, 4096, bias=False); l = LoRA(base, 8); x = torch.randn(2, 4096)
    assert torch.allclose(l(x), base(x)); l.B.data.normal_(0, .01); y = l(x)
    full = base.weight.numel(); thin = l.A.numel() + l.B.numel(); assert torch.allclose(l.merge()(x), y, atol=1e-3)
    z = torch.zeros(1); record("finetune", full=full, lora=thin, pct=100 * thin / full, dpo_start=dpo_loss(z, z, z, z).item(), dpo_better=dpo_loss(z + 10, z - 10, z, z).item())
