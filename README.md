# NeurixControl

A local-first computer-use AI agent for Windows, with a Python engine, Electron desktop app, and web dashboard.

> Status: MVP foundation. This is a supervised prototype; review each proposed computer action before approving it.

## MVP capabilities
- Natural-language task input.
- OpenAI-compatible vision model + tool calling.
- Desktop screenshots for visual reasoning.
- Approval-gated mouse clicks, text paste, shortcuts, scrolling, app launch, and browser navigation.
- Task status, action history, stop control, and screen preview.

## Safety
- No arbitrary shell/terminal execution tool.
- Every computer-changing action needs user approval.
- Local API binds to 127.0.0.1 and rejects non-loopback clients.
- Optional API bearer token via NEURIX_API_TOKEN.
- Electron renderer is sandboxed with context isolation and no Node integration.
- Never commit provider keys; keep them in engine/.env.
- Use only on computers and accounts you own or have permission to control.

## Layout
- engine/: FastAPI service, agent loop, computer adapter and safety gates.
- apps/dashboard/: React + TypeScript web dashboard.
- apps/desktop/: Electron desktop shell.
- docs/: setup, architecture and security notes.
- .github/workflows/: CI.

## Windows quick start
1. Install Python 3.11+ and Node.js 20+.
2. Install engine dependencies:
   ```powershell
   cd engine
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   Copy-Item .env.example .env
   ```
3. Edit engine/.env with a vision-capable model API key, base URL and model that supports OpenAI-style tool calling.
4. Start the engine from engine/:
   ```powershell
   uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
5. In another terminal:
   ```powershell
   cd apps/dashboard
   npm install
   npm run dev
   ```
6. Open the Vite URL (normally http://127.0.0.1:5173).

## Desktop app
Build the dashboard, then run Electron:
```powershell
cd apps/dashboard
npm install
npm run build
cd ../desktop
npm install
npm start
```

See docs/DEVELOPMENT.md for configuration and troubleshooting.

## MVP limitations
Task state is in-memory and resets on restart. The dashboard and local engine are intended to run on the same computer. Provider must support image input and tool calling. This is not yet a production release; validate on a test environment first.

## License
MIT. See LICENSE.
