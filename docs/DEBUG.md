# Debug Session

`cosmic-core` ships a `debugpy` attach setup so you can set breakpoints in the FastAPI service from VS Code. For the general debugging workflow - launch configurations, breakpoints, stepping, and the debug console - see the [official VS Code Python debugging guide](https://code.visualstudio.com/docs/python/debugging).

> [!NOTE]
> The launch configuration maps the container's `/app` to this repository, which assumes this repository is opened directly as the VS Code workspace. If your setup differs - a different container mount, a dev container, WSL, or a remote SSH session - you may need to change the path mappings (`remoteRoot`/`localRoot`) in `.vscode/launch.json` so breakpoints bind to the running code.

## Disable before committing

Re-comment the `Debugging` block in `apis/cores/apis.py` before you commit. An enabled block blocks startup for everyone until a debugger attaches, and the debugpy port mapping in `compose.yaml` is marked development-only - remove it for production.

## Running several debug sessions at once

Each repository publishes debugpy on host port 5678 by default. The host port comes from `COSMIC_CORE_DEBUG_PORT`, declared in the repository's `.env` (copy it from `.env.example`); Compose reads `.env` automatically. To keep several debug sessions open at the same time, set a different value there, for example `COSMIC_CORE_DEBUG_PORT=5679`, and start Compose as usual.

For a single start, override it from the shell: `COSMIC_CORE_DEBUG_PORT=5679 docker compose up --build -d` (PowerShell: set `$env:COSMIC_CORE_DEBUG_PORT='5679'` first). When the whole stack is started from `cosmic-docker`, use the shell override there, because only this repository's `.env` is read when you start from its root. Then pick the attach configuration in VS Code and enter that port at the prompt; the default is 5678.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| Container stops at `Waiting for debugger attach...` | Expected: start the VS Code attach configuration. |
| `Address already in use` for the debug port | Another debug session already publishes that host port. Set this repo's `COSMIC_CORE_DEBUG_PORT` to a free port (for example 5679) in `.env` (or export it) before `docker compose up`, then enter the same port in the VS Code attach prompt. |
| Breakpoint never hits or stays unbound | Check the launch config maps `remoteRoot` to `/app`, and that the file you edited is the one running in the container. |
