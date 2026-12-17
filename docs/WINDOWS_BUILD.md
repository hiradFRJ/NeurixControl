# Windows EXE packaging

The Windows package is built in GitHub Actions on a Windows runner.

## Outputs
- NSIS installer: `NeurixControl Setup 0.1.0.exe`.
- Portable app: `NeurixControl 0.1.0.exe`.
- Electron includes the compiled React UI, Python FastAPI computer agent, and native Neurix model server.

## Build
1. Build the dashboard.
2. Use PyInstaller to create onedir executables for the engine and model server.
3. Put any trained checkpoint at `model/checkpoints/neurixcontrol.pt`.
4. Run electron-builder from `apps/desktop`.

The portable app and installer are x64 Windows targets. Code signing is not configured in this MVP; Windows SmartScreen may show an unsigned-app warning.

## Model checkpoint
The build includes `model/checkpoints/neurixcontrol.pt` only when present. Without a checkpoint, the application and engine can launch, but AI task inference is unavailable. Training weights must be generated and evaluated before calling the app ready for desktop automation.
