import torch
from torch import nn
from .config import ModelConfig

class RMSNorm(nn.Module):
    def __init__(self, width: int, eps: float = 1e-6):
        super().__init__()
        self.weight = nn.Parameter(torch.ones(width))
        self.eps = eps

    def forward(self, x):
        norm = torch.rsqrt(x.float().pow(2).mean(-1, keepdim=True) + self.eps).to(x.dtype)
        return x * norm * self.weight

class Block(nn.Module):
    def __init__(self, config: ModelConfig):
        super().__init__()
        width = config.hidden_size
        inner = width * config.mlp_ratio
        self.norm1 = RMSNorm(width)
        self.attn = nn.MultiheadAttention(width, config.num_heads, dropout=config.dropout, batch_first=True)
        self.norm2 = RMSNorm(width)
        self.mlp = nn.Sequential(nn.Linear(width, inner * 2), nn.GLU(-1),
                                  nn.Linear(inner, width), nn.Dropout(config.dropout))

    def forward(self, x, causal_mask, padding_mask):
        h = self.norm1(x)
        attended, _ = self.attn(h, h, h, attn_mask=causal_mask,
                                key_padding_mask=padding_mask, need_weights=False)
        x = x + attended
        return x + self.mlp(self.norm2(x))

class NeurixModel(nn.Module):
    """From-random-init vision-language causal transformer; not pretrained."""
    def __init__(self, config: ModelConfig | None = None):
        super().__init__()
        self.config = config or ModelConfig()
        c = self.config
        if c.image_size % c.patch_size or c.hidden_size % c.num_heads:
            raise ValueError("Invalid image/patch or hidden/head dimensions")
        patches = (c.image_size // c.patch_size) ** 2
        self.patch = nn.Conv2d(3, c.hidden_size, c.patch_size, stride=c.patch_size)
        self.vision_pos = nn.Parameter(torch.randn(1, patches, c.hidden_size) * 0.02)
        self.token = nn.Embedding(c.vocab_size, c.hidden_size, padding_idx=0)
        nn.init.normal_(self.token.weight, mean=0.0, std=0.02)
        with torch.no_grad():
            self.token.weight[0].zero_()
        self.text_pos = nn.Parameter(torch.randn(1, c.max_text_length, c.hidden_size) * 0.02)
        self.blocks = nn.ModuleList([Block(c) for _ in range(c.num_layers)])
        self.norm = RMSNorm(c.hidden_size)
        self.head = nn.Linear(c.hidden_size, c.vocab_size, bias=False)
        self.head.weight = self.token.weight

    def forward(self, images, input_ids, attention_mask=None):
        if input_ids.ndim != 2 or input_ids.shape[1] > self.config.max_text_length:
            raise ValueError("Invalid or overlong text input")
        vision = self.patch(images).flatten(2).transpose(1, 2)
        vision = vision + self.vision_pos[:, :vision.shape[1]]
        text = self.token(input_ids) + self.text_pos[:, :input_ids.shape[1]]
        x = torch.cat((vision, text), dim=1)
        n = x.shape[1]
        causal = torch.triu(torch.ones(n, n, dtype=torch.bool, device=x.device), diagonal=1)
        padding = None
        if attention_mask is not None:
            visual = torch.zeros(input_ids.shape[0], vision.shape[1], dtype=torch.bool, device=x.device)
            padding = torch.cat((visual, ~attention_mask.to(device=x.device, dtype=torch.bool)), dim=1)
        for block in self.blocks:
            x = block(x, causal, padding)
        return self.head(self.norm(x[:, vision.shape[1]:]))

    @torch.inference_mode()
    def generate(self, images, input_ids, max_new_tokens=160):
        self.eval()
        sequence = input_ids
        for _ in range(max_new_tokens):
            window = sequence[:, -self.config.max_text_length:]
            logits = self(images, window)[:, -1]
            next_id = logits.argmax(dim=-1, keepdim=True)
            sequence = torch.cat((sequence, next_id), dim=1)
            if torch.all(next_id == 2):
                break
        return sequence
