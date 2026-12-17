# NeurixControl

NeurixControl is a local-first computer-use AI agent for Windows, with an Electron desktop client and a browser dashboard.

> Early development / MVP scaffold. The first release is intentionally approval-gated and loopback-only.

## Project goals

- Natural-language task input.
- Observe the desktop through screenshots.
- Use explicit computer-control tools (mouse, keyboard, scrolling, app launch).
- Plan tasks in small steps and verify after each action.
- Require confirmation before sensitive actions.
- Keep the local computer-control service bound to localhost by default.
- Offer both a desktop client and a web dashboard.

## Safety model

NeurixControl is designed for transparent, user-supervised operation:
- The agent cannot run arbitrary shell commands.
- Tool calls are validated against a small allowlist.
- Destructive or externally consequential actions must be approved by the user.
- The user can pause or stop an active task.
- The local API is not exposed to the LAN by default.
- Never store provider API keys in the renderer or commit them to Git.

## Repository layout

- `engine/`: Python FastAPI agent service, planning, tool registry and computer adapters.
- `apps/desktop/`: Electron desktop application.
- `apps/dashboard/`: browser dashboard.
- `docs/`: architecture and development guide.
- `.github/workflows/`: CI checks.

## Quick start

See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) for setup instructions.

## Current status

The repository starts with the MVP foundation. Live computer control requires installing the Python dependencies and running the local agent on the Windows machine that should be controlled.
