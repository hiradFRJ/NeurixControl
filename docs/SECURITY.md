# Security notes

NeurixControl is a supervised desktop automation prototype, not a stealth or unattended-control tool.

- API binds to 127.0.0.1 and rejects non-loopback clients.
- Optional bearer token is supported with NEURIX_API_TOKEN.
- Every mutating desktop action requires a visible user approval.
- There is no arbitrary shell, terminal, or arbitrary Python tool.
- App launch uses a fixed allowlist and shell=False.
- Browser URLs must use http/https.
- Keyboard shortcuts are allowlisted; text length and mouse coordinates are bounded.
- Electron renderer has context isolation, sandboxing and no Node integration.

A click or text paste can still have consequences in the focused app. Read the approval summary before accepting it. Do not use the agent for passwords, private messages, purchases, payments, deletion, installations, security settings, or devices/accounts without permission.

Screenshots and task text are sent to the model provider for reasoning. Check the provider's privacy and retention terms first.
