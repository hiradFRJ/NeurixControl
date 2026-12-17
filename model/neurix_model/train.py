import argparse, random
from pathlib import Path
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader
from .config import ModelConfig
from .dataset import AgentTraceDataset, collate_examples
from .network import NeurixModel


def main():
    parser = argparse.ArgumentParser(description="Train Neurix from randomly initialized weights.")
    parser.add_argument("--data", required=True)
    parser.add_argument("--output", default="checkpoints/neurixcontrol.pt")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--learning-rate", type=float, default=3e-4)
    parser.add_argument("--device", choices=["auto", "cpu", "cuda", "mps"], default="auto")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--hidden-size", type=int, default=256)
    parser.add_argument("--num-layers", type=int, default=6)
    parser.add_argument("--num-heads", type=int, default=8)
    parser.add_argument("--max-text-length", type=int, default=1024)
    parser.add_argument("--training-stage", default="experimental")
    args = parser.parse_args()

    random.seed(args.seed)
    torch.manual_seed(args.seed)
    device = args.device
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else (
            "mps" if torch.backends.mps.is_available() else "cpu"
        )

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    resume_checkpoint = None
    if args.resume and output.exists():
        resume_checkpoint = torch.load(output, map_location=device, weights_only=False)
        config = ModelConfig.from_dict(resume_checkpoint["config"])
        start_epoch = int(resume_checkpoint.get("epoch", 0))
    else:
        config = ModelConfig(
            hidden_size=args.hidden_size,
            num_layers=args.num_layers,
            num_heads=args.num_heads,
            max_text_length=args.max_text_length,
        )
        start_epoch = 0

    dataset = AgentTraceDataset(args.data, config)
    loader = DataLoader(
        dataset,
        batch_size=max(1, args.batch_size),
        shuffle=True,
        collate_fn=collate_examples,
    )
    model = NeurixModel(config).to(device)
    optimizer = torch.optim.AdamW(
        model.parameters(), lr=args.learning_rate, weight_decay=0.01
    )

    if resume_checkpoint is not None:
        model.load_state_dict(resume_checkpoint["model"])
        if resume_checkpoint.get("optimizer"):
            optimizer.load_state_dict(resume_checkpoint["optimizer"])

    parameter_count = sum(p.numel() for p in model.parameters())
    mode = f"resuming at epoch {start_epoch}" if resume_checkpoint else "from random initialization"
    print(f"Training {mode}: {parameter_count:,} parameters; {len(dataset)} examples; {device}")

    for epoch in range(start_epoch, start_epoch + args.epochs):
        model.train()
        total = 0.0
        for step, batch in enumerate(loader, 1):
            images = batch["images"].to(device)
            ids = batch["input_ids"].to(device)
            mask = batch["attention_mask"].to(device)
            targets = batch["targets"].to(device)

            logits = model(images, ids, mask)
            losses = []
            for i, prompt_len in enumerate(batch["prompt_lengths"]):
                target_len = int((targets[i] != 0).sum())
                predictions = logits[i, prompt_len - 1:prompt_len - 1 + target_len]
                losses.append(F.cross_entropy(predictions, targets[i, :target_len]))
            loss = torch.stack(losses).mean()

            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            total += float(loss.detach())
            if step % 10 == 0:
                print(f"epoch {epoch + 1} step {step}/{len(loader)} loss={total / step:.4f}")

        previous_metadata = (resume_checkpoint or {}).get("metadata") or {}
        checkpoint = {
            "config": config.to_dict(),
            "model": model.state_dict(),
            "optimizer": optimizer.state_dict(),
            "epoch": epoch + 1,
            "examples": len(dataset),
            "seed": args.seed,
            "epoch_loss": total / max(1, len(loader)),
            "metadata": {
                **previous_metadata,
                "training_stage": args.training_stage,
                "ready_for_desktop_control": False,
            },
        }
        temp = output.with_suffix(output.suffix + ".tmp")
        torch.save(checkpoint, temp)
        temp.replace(output)
        print(f"Saved {output}; epoch_loss={total / max(1, len(loader)):.4f}")


if __name__ == "__main__":
    main()
