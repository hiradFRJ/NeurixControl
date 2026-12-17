# Architecture

The Electron shell and browser dashboard use the same React UI and communicate over HTTP with a local FastAPI service at 127.0.0.1:8000.

Task flow:
1. User submits a natural-language request.
2. Agent asks a configured vision-capable model to plan and use the registered tools.
3. Screenshot is a read-only observation and is sent to the model as image input.
4. All computer-changing actions pause in a pending-approval state.
5. The user approves or rejects the proposed action in the UI.
6. On approval, the adapter executes the action and returns its result to the model.
7. Model verifies progress or reports completion.

The model is not trusted to enforce policy. Tool registry, allowlists, parameter validation, loopback restriction and approval checks live in local code.
