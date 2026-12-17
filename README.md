# NeurixControl

NeurixControl is a local-first computer-use AI agent for Windows, built around the native Neurix vision-language model. The intended delivery is a Windows installer and a portable executable.

> Research/MVP status: the software and training pipeline are implemented, but a useful model checkpoint still requires reviewed training data and actual training. An untrained build opens but cannot perform AI tasks yet.

## Project components
- model/: Neurix's from-scratch vision-language transformer, byte tokenizer, dataset validator, trainer and local inference server.
- engine/: local agent runtime and Windows computer-control adapter.
- apps/dashboard/: React web UI.
- apps/desktop/: Electron desktop shell and Windows packaging.
- docs/: architecture, setup, safety, and model-training guides.

## Windows app output
GitHub Actions workflow **Build Windows App** creates:
- `NeurixControl Setup 0.1.0.exe`: guided Windows installer.
- `NeurixControl 0.1.0.exe`: portable Windows executable.
- The package contains the Electron UI and bundled Python engine/model servers.
- If `model/checkpoints/neurixcontrol.pt` exists at build time, it is included. Otherwise the app starts with a clear "model not trained/installed" state.

Download build artifacts from the Actions run named **Build Windows App**. For a tagged version, installers are attached to a GitHub Release.

## Run from source
Requirements: Windows 10/11, Python 3.11+, Node.js 20+.

1. Install model dependencies and train:
   ```powershell
   cd model
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python -m neurix_model.prepare_dataset --data data/train.jsonl
   python -m neurix_model.train --data data/train.jsonl --output checkpoints/neurixcontrol.pt
   uvicorn neurix_model.serve:app --host 127.0.0.1 --port 8100
   ```
2. In a separate terminal, install and start the agent:
   ```powershell
   cd engine
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
3. Start the dashboard with `npm install` and `npm run dev` in apps/dashboard.

See [docs/MODEL_TRAINING.md](docs/MODEL_TRAINING.md) and [docs/WINDOWS_BUILD.md](docs/WINDOWS_BUILD.md).

## Safety
Computer-changing actions require a visible approval. The local API binds to 127.0.0.1. The agent has no arbitrary shell-execution tool. Use only on computers and accounts you are authorized to control.
