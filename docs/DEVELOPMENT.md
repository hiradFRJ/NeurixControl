# Development

## Requirements
Windows 10/11, Python 3.11+, Node.js 20+, npm, and a vision-capable model endpoint supporting OpenAI Chat Completions tool calling.

## Engine setup
```powershell
cd engine
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```
Set NEURIX_AI_BASE_URL, NEURIX_AI_API_KEY and NEURIX_AI_MODEL in engine/.env. Use a provider/model that supports both image input and tool calls. Optionally set NEURIX_API_TOKEN to a long random token.

Run from engine/:
```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

## Web dashboard
```powershell
cd apps/dashboard
npm install
npm run dev
```
Open the local Vite URL (normally http://127.0.0.1:5173).

## Desktop
Build the dashboard then start Electron:
```powershell
cd apps/dashboard
npm install
npm run build
cd ../desktop
npm install
npm start
```
For development, set NEURIX_DASHBOARD_URL=http://127.0.0.1:5173 before running Electron.

## Tests
```powershell
cd engine
pytest -q
```

The engine must run on the computer to be controlled. It binds to loopback by default. Task history is in memory for this MVP and is cleared on restart.
