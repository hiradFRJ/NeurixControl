# NeurixControl

NeurixControl is a local-first computer-use AI agent for Windows. It includes a custom model trained from random initialization, a Python agent engine, an Electron desktop app, and a web dashboard.

> Current status: supervised MVP / model research baseline. This repository does not call a hosted AI provider and does not include third-party pretrained model weights.

## Project components

- model/: Neurix's own experimental vision-language transformer, byte tokenizer, training pipeline, dataset validator, and local inference server.
- engine/: FastAPI agent runtime and Windows computer-control adapter.
- apps/dashboard/: React + TypeScript web dashboard.
- apps/desktop/: Electron desktop shell.
- docs/: architecture, setup, safety, and model-training guides.

## What the MVP can do after a useful model checkpoint is trained

- Accept natural-language task requests.
- Observe screenshots and process visual context.
- Propose one computer action at a time.
- Ask for approval before every computer-changing action.
- Perform allowlisted mouse, keyboard, scrolling, app-launch, and browser-navigation operations.
- Display task progress, action history, screen preview, and stop controls.

## Safety

- No arbitrary shell or terminal execution tool.
- Every computer-changing action requires an explicit approval.
- Local services bind to 127.0.0.1 by default.
- Optional bearer-token protection is available for the agent API.
- Electron renderer is sandboxed, has context isolation, and no Node integration.
- Use only on computers and accounts you own or have permission to control.
- Do not train on credentials, private messages, authentication codes, payment data, or personal records.

## Important model note

The included Neurix model is a small randomly initialized research model. Its code is not proof of intelligence: a reviewed dataset, compute, training, and held-out evaluation are required. The initial weights are not expected to perform reliable computer automation. See docs/MODEL_TRAINING.md.

## Windows development setup

Requirements: Windows 10/11, Python 3.11+, Node.js 20+, and npm.

### 1. Prepare model dependencies and data

    cd model
    py -3.11 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt

Create a JSONL file with instruction, response, and optional relative image fields. See model/README.md and model/data/README.md.

### 2. Train Neurix from scratch

    python -m neurix_model.prepare_dataset --data data/train.jsonl
    python -m neurix_model.train --data data/train.jsonl --epochs 3 --batch-size 1 --device auto --output checkpoints/neurixcontrol.pt

### 3. Start the native model server

From the model folder:

    uvicorn neurix_model.serve:app --host 127.0.0.1 --port 8100

The server returns 503 until a trained checkpoint exists.

### 4. Start the computer agent engine

Open a second terminal:

    cd engine
    py -3.11 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    Copy-Item .env.example .env
    uvicorn app.main:app --host 127.0.0.1 --port 8000

The example configuration points to the local Neurix model server at 127.0.0.1:8100/v1.

### 5. Start the web dashboard

Open a third terminal:

    cd apps/dashboard
    npm install
    npm run dev

Open the local Vite URL (normally http://127.0.0.1:5173).

### 6. Start the desktop app

Build the dashboard, then run Electron:

    cd apps/dashboard
    npm run build
    cd ../desktop
    npm install
    npm start

Electron serves the dashboard locally so it can communicate with the loopback agent API.

## Current limitations

The native model is intentionally small and not yet trained on a substantial dataset. OCR-like screen reading, broad language understanding, unfamiliar applications, and long-horizon planning are not solved by this baseline. Task history is in memory and resets when the engine restarts. Validate all changes in a test environment before relying on computer control.

## License

MIT. See LICENSE.
