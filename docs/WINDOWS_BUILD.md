# NeurixControl 1.0.1 — Windows x64 build

The Windows package is built by GitHub Actions on a Windows runner after the native-model training workflow succeeds. The packaging workflow downloads that run's checkpoint before building the app, so the model file is included in the Windows package.

## Outputs
- NSIS installer: `NeurixControl Setup 1.0.1.exe`.
- Portable app: `NeurixControl 1.0.1.exe`.

The package contains the Electron desktop shell, compiled React dashboard, Python FastAPI engine, native Neurix model service, and the training checkpoint.

## Build flow
1. The model workflow generates/validates its dataset and trains the native checkpoint.
2. It verifies that the checkpoint can be loaded and uploads the checkpoint artifact.
3. The Windows build downloads that exact artifact.
4. PyInstaller builds the engine and model services.
5. The dashboard is compiled and electron-builder creates the installer and portable EXE.
6. GitHub Actions publishes the build outputs as a release after all packaging steps succeed.

## Model status and limitations
The checkpoint currently comes from a 12-example synthetic UI bootstrap run. The model has not passed held-out evaluation on real Windows screens, so AI task inference is deliberately disabled in this release. The package can verify that the checkpoint is installed and loaded, but this is not evidence that the model can reliably interpret arbitrary desktop screens.

Do not enable desktop task inference based on training loss alone. Before doing so, train on consented and sanitized examples, evaluate on separate held-out tasks, and review action accuracy and safety behavior.

The application is unsigned; Windows SmartScreen may show an unsigned-app warning.
