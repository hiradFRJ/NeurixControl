from dataclasses import asdict, dataclass

@dataclass
class ModelConfig:
    vocab_size: int = 259
    image_size: int = 224
    patch_size: int = 16
    hidden_size: int = 256
    num_layers: int = 6
    num_heads: int = 8
    mlp_ratio: int = 4
    max_text_length: int = 1024
    dropout: float = 0.05

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
