# NeurixControl 1.0.1

NeurixControl is a local-first Windows desktop agent runtime with a native, from-scratch vision-language model architecture. Version 1.0.1 updates the desktop runtime, approval handling, URL validation, training resume behavior, and Windows release pipeline.

> **Model status:** the bundled native checkpoint is a synthetic bootstrap trained on 12 fabricated UI examples. It has not passed held-out evaluation on real desktop screens. The app can launch and its local services can report checkpoint status, but AI computer-use task inference remains disabled. This is an experimental research/runtime build, not a general-purpose autonomous desktop agent.

## Components
- `model/`: native vision-language Transformer, byte tokenizer, dataset validator, trainer, and local inference server. The model starts from random weights; no third-party pretrained weights are included.
- `engine/`: local agent runtime, approval queue, and Windows computer-control adapter.
- `apps/dashboard/`: React dashboard.
- `apps/desktop/`: Electron Windows desktop shell and packaging.
- `docs/`: architecture, security, Windows packaging, and model-training guidance.

## Windows x64 downloads
The **Build Windows App** workflow creates:
- `NeurixControl Setup 1.0.1.exe` — guided installer.
- `NeurixControl 1.0.1.exe` — portable executable.

The package includes the Electron UI, local Python engine, native model service, and the checkpoint produced by the successful model-training workflow. The app distinguishes between a checkpoint being installed and the model being evaluated; task execution stays disabled until the evaluation gate is explicitly cleared after held-out testing.

Download the installer or portable executable from the **NeurixControl 1.0.1** GitHub Release.

## Model training and evaluation
A useful vision-language computer-use model cannot be obtained from source code alone. Training requires a reviewed dataset of instructions, sanitized screenshots, correct responses/actions, and held-out examples that are not used during training.

The automatic 400-epoch CPU run is only a pipeline/bootstrap exercise using 12 simulated UI examples. A lower training loss does not prove that the model understands arbitrary screens or generalizes to new tasks. See [docs/MODEL_TRAINING.md](docs/MODEL_TRAINING.md) before providing a reviewed dataset.

Never collect or commit screenshots containing passwords, authentication codes, payment details, private messages, or personal records.

## Run from source
Requirements: Windows 10/11, Python 3.11+, Node.js 20+.

See [docs/WINDOWS_BUILD.md](docs/WINDOWS_BUILD.md) for Windows packaging and [docs/MODEL_TRAINING.md](docs/MODEL_TRAINING.md) for model training.

## Safety
- Local API services bind to `127.0.0.1`.
- Computer-changing actions require a visible, single-use approval.
- The agent does not expose an arbitrary shell-execution tool.
- App launching is allowlisted; website opening is restricted to HTTP(S) URLs without embedded credentials.
- Use only on computers and accounts you are authorized to control.
- Review training data locally and remove sensitive screen content before use.

## Version
Desktop, dashboard, engine, and model service: **1.0.1**.
