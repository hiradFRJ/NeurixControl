import json
from pathlib import Path
import torch
from PIL import Image
from torch.utils.data import Dataset
from .tokenizer import ByteTokenizer, PAD_ID

class AgentTraceDataset(Dataset):
    """JSONL: instruction, response, and optional relative image path."""
    def __init__(self, file_path, config):
        self.path = Path(file_path).resolve()
        self.rows = []
        self.config = config
        with self.path.open(encoding="utf-8") as stream:
            for number, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                try:
                    row = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Bad JSON at line {number}: {exc}") from exc
                if not isinstance(row, dict) or not isinstance(row.get("instruction"), str) or not isinstance(row.get("response"), str):
                    raise ValueError(f"Line {number} requires instruction and response strings")
                if not row["instruction"].strip() or not row["response"].strip():
                    raise ValueError(f"Line {number} contains empty text")
                if row.get("image") and not (self.path.parent / row["image"]).is_file():
                    raise FileNotFoundError(f"Missing image at line {number}: {row['image']}")
                self.rows.append(row)
        if not self.rows:
            raise ValueError("No training examples found")
        self.tokenizer = ByteTokenizer()

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, index):
        row = self.rows[index]
        prompt = self.tokenizer.encode("USER: " + row["instruction"] + "\nASSISTANT: ", add_bos=True)
        target = self.tokenizer.encode(row["response"], add_eos=True)
        if len(prompt) + len(target) > self.config.max_text_length:
            raise ValueError(f"Example {index} exceeds max_text_length")
        if row.get("image"):
            with Image.open(self.path.parent / row["image"]) as source:
                image = source.convert("RGB").resize((self.config.image_size, self.config.image_size))
                pixels = torch.tensor(list(image.getdata()), dtype=torch.float32)
                pixels = pixels.view(self.config.image_size, self.config.image_size, 3).permute(2, 0, 1)
                pixels = pixels / 127.5 - 1
        else:
            pixels = torch.zeros(3, self.config.image_size, self.config.image_size)
        return {"image": pixels, "input_ids": torch.tensor(prompt + target[:-1]),
                "prompt_length": len(prompt), "targets": torch.tensor(target)}

def collate_examples(rows):
    max_input = max(row["input_ids"].numel() for row in rows)
    max_target = max(row["targets"].numel() for row in rows)
    ids = torch.full((len(rows), max_input), PAD_ID, dtype=torch.long)
    mask = torch.zeros((len(rows), max_input), dtype=torch.bool)
    targets = torch.full((len(rows), max_target), PAD_ID, dtype=torch.long)
    for i, row in enumerate(rows):
        n, m = row["input_ids"].numel(), row["targets"].numel()
        ids[i, :n], mask[i, :n], targets[i, :m] = row["input_ids"], True, row["targets"]
    return {"images": torch.stack([r["image"] for r in rows]), "input_ids": ids,
            "attention_mask": mask, "prompt_lengths": [r["prompt_length"] for r in rows], "targets": targets}
