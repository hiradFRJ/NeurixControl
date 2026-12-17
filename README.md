# NeurixControl 1.0.0

NeurixControl is a local-first Windows desktop agent runtime with a native, from-scratch vision-language model architecture. The 1.0.0 release packages the desktop UI, local API engine, and model inference service.

> **Model status:** the application/runtime is implemented, but this repository does not yet include a trained and evaluated model checkpoint. The app launches and clearly disables AI task execution until a valid checkpoint is installed. Version 1.0.0 must not be mistaken for a trained, production-capable computer-use model.

## Project components
- `model/`: native vision-language Transformer, byte tokenizer, dataset validator, trainer, and local inference server. It starts from random weights; no third-party pretrained weights are included.
- `engine/`: local agent runtime, approval queue, and Windows computer-control adapter.
- `apps/dashboard/`: React dashboard.
- `apps/desktop/`: Electron Windows desktop shell and packaging.
- `docs/`: architecture, safety, Windows packaging, and model-training guidance.

## Windows x64 outputs
GitHub Actions workflow **Build Windows App** produces:
- `NeurixControl Setup 1.0.0.exe` — guided installer.
- `NeurixControl 1.0.0.exe` — portable executable.

The package includes the Electron UI and bundled Python engine/model services. When an evaluated checkpoint is present at build time, it is included. Without it, the application opens in model-unavailable mode and computer-use tasks remain disabled.

Download the Windows package from the **NeurixControl-Windows-x64** artifact attached to the latest successful **Build Windows App** workflow run.

## Train and evaluate the native model
A useful vision-language computer-use model cannot be obtained from source code alone. Training requires a reviewed dataset of examples containing instructions, sanitized screenshots, and correct expected responses/actions, plus compute and held-out evaluation.

See [docs/MODEL_TRAINING.md](docs/MODEL_TRAINING.md) for the dataset format and local workflow. The hosted GitHub Actions training runner uses CPU and is intended for small experiments, not large-scale pretraining. Do not collect or commit screenshots containing passwords, authentication codes, payment details, private messages, or personal records.

## Run from source
Requirements: Windows 10/11, Python 3.11+, Node.js 20+.

See [docs/WINDOWS_BUILD.md](docs/WINDOWS_BUILD.md) for the Windows package workflow and [docs/MODEL_TRAINING.md](docs/MODEL_TRAINING.md) for model training.

## Safety
- The local API binds to `127.0.0.1`.
- Computer-changing actions require visible user approval.
- The agent does not expose an arbitrary shell-execution tool.
- Use only on computers and accounts you are authorized to control.
- Review every screen-capture/training dataset locally and remove sensitive information before use.

## Version
Current desktop and dashboard version: **1.0.0**.
