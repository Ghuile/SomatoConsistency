"""Network and loss functions used in the study. No participant inputs or checkpoints."""
import torch
from torch import nn
from torch.nn import functional as F
from torch.nn.functional import smooth_l1_loss


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Regressor(nn.Module):
    def __init__(self, family, multiview, pretrained_directory=None, metadata_dim=0):
        super().__init__()
        self.family, self.multiview = family, multiview
        require(metadata_dim in (0, 1), "Only zero or one metadata scalar supported")
        self.metadata_dim = metadata_dim
        views = 2 if multiview else 1
        if family == "cnn":
            self.encoder = nn.Sequential(
                nn.Conv2d(1, 12, 5, stride=2, padding=2),
                nn.GELU(),
                nn.MaxPool2d(2),
                nn.Conv2d(12, 24, 3, stride=2, padding=1),
                nn.GELU(),
                nn.Conv2d(24, 48, 3, stride=2, padding=1),
                nn.GELU(),
                nn.Flatten(),
                nn.Linear(48 * 14 * 14, 96),
                nn.GELU(),
            )
            dim = 96
        else:
            from transformers import AutoModel

            require(
                pretrained_directory is not None, "Pretrained DeiT weights required"
            )
            self.encoder = AutoModel.from_pretrained(
                str(pretrained_directory),
                local_files_only=True,
                attn_implementation="eager",
                add_pooling_layer=False,
            )
            # The named checkpoint has model_type=vit, hidden_size=192, 12 blocks.
            require(
                self.encoder.config.hidden_size == 192
                and self.encoder.config.num_hidden_layers == 12,
                "Not the requested tiny checkpoint",
            )
            dim = 192
        self.head = nn.Sequential(
            nn.Linear(dim * views + metadata_dim, 64), nn.GELU(), nn.Linear(64, 1)
        )

    def forward(self, x, metadata=None):
        b, v, h, w = x.shape
        x = x.reshape(b * v, 1, h, w).float() / 255
        if self.family == "deit":
            x = x.expand(-1, 3, -1, -1)
            mean = x.new_tensor([0.5, 0.5, 0.5])[None, :, None, None]
            std = x.new_tensor([0.5, 0.5, 0.5])[None, :, None, None]
            # Actual checkpoint preprocessing is verified in the runtime report.
            x = (x - mean) / std
            z = self.encoder(pixel_values=x).last_hidden_state[:, 0]
        else:
            z = self.encoder(x)
        z = z.reshape(b, -1)
        if self.metadata_dim:
            require(
                metadata is not None and metadata.shape == (b, self.metadata_dim),
                "Expected one paired metadata scalar per participant",
            )
            require(bool(torch.isfinite(metadata).all()), "Nonfinite metadata")
            z = torch.cat((z, metadata.to(device=z.device, dtype=z.dtype)), dim=1)
        else:
            require(metadata is None, "Image-only model does not accept metadata")
        return self.head(z).squeeze(-1)


def grouped_losses(prediction, target, membership, qualified, weight):
    supervised, consistency = [], []
    for i in range(len(target)):
        own = membership == i
        if not bool(own.any()):
            raise ValueError("Supervised participant has no representation")
        supervised.append(
            smooth_l1_loss(prediction[own], target[i].expand(int(own.sum())))
        )
        family = prediction[own & qualified]
        if len(family) >= 2:
            consistency.append(((family - family.mean()) ** 2).mean())
    regression = torch.stack(supervised).mean()
    penalty = torch.stack(consistency).mean() if consistency else prediction.sum() * 0
    return regression + weight * penalty, regression, penalty


def eligible_count(q, membership, count):
    return sum(int((q & membership.eq(i)).sum()) >= 2 for i in range(count))


def original_micro_loss(
    p, y, membership, qualified, weight, total_people, total_eligible
):
    """Exact original full-participant-batch denominator under accumulation."""
    _, regression, consistency = grouped_losses(p, y, membership, qualified, weight)
    loss = regression * len(y) / total_people
    if total_eligible:
        loss = (
            loss
            + weight
            * consistency
            * eligible_count(qualified, membership, len(y))
            / total_eligible
        )
    return loss, regression, consistency


def packed_loss(pred, y, spans, weight, people, eligible):
    """Contiguous person blocks. Only a first (original) element can be incompatible."""
    sup, var = [], []
    offset = 0
    for t, (size, skip) in zip(y, spans, strict=True):
        p = pred[offset:offset+size]
        sup.append(F.smooth_l1_loss(p, t.expand(size)))
        q = p[skip:]
        if len(q) >= 2:
            var.append(((q-q.mean())**2).mean())
        offset += size
    check(offset == len(pred), "Ragged batch alignment")
    loss = torch.stack(sup).mean()*len(y)/people
    if eligible and var:
        loss = loss + weight*torch.stack(var).mean()*len(var)/eligible
    return loss
