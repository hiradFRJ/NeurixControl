# NeurixControl 1.0.0 — Windows builds

The Windows x64 package is built in GitHub Actions on a Windows runner.

## Outputs
- NSIS installer: `NeurixControl Setup 1.0.0.exe`.
- Portable app: `NeurixControl 1.0.0.exe`.
- The package contains the Electron desktop shell, compiled React UI, Python FastAPI agent engine, and native Neurix model server.

## Build
1. Build the dashboard.
2. Use PyInstaller to create onedir executables for the engine and model server.
3. Put an evaluated checkpoint at `model/checkpoints/neurixcontrol.pt`.
4. Run electron-builder from `apps/desktop`.

The portable app and installer target Windows x64. Code signing is not configured; Windows SmartScreen may show an unsigned-app warning.

## Important model status
The Neurix model implementation starts from random initialization and does not include third-party pretrained weights. The repository currently does not contain a trained checkpoint or a reviewed desktop-interaction dataset. Without `model/checkpoints/neurixcontrol.pt`, the application opens and its local services can start, but AI task execution stays disabled. A random checkpoint must not be treated as a usable computer-use model.

Before enabling AI tasks, train using consented, sanitized, reviewed examples and evaluate on held-out desktop tasks. Never include passwords, authentication codes, private messages, payment details, or other sensitive screen content in training data.
