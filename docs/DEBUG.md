# Debug Session

`cosmic-core` ships a `debugpy` attach setup so you can set breakpoints in the FastAPI service from VS Code. For the general debugging workflow - launch configurations, breakpoints, stepping, and the debug console - see the [official VS Code Python debugging guide](https://code.visualstudio.com/docs/python/debugging).

> [!NOTE]
> The launch configuration maps the container's `/app` to this repository, which assumes this repository is opened directly as the VS Code workspace. If your setup differs - a different container mount, a dev container, WSL, or a remote SSH session - you may need to change the path mappings (`remoteRoot`/`localRoot`) in `.vscode/launch.json` so breakpoints bind to the running code.

## Disable before committing

Re-comment the `Debugging` block in `apis/cores/apis.py` before you commit. An enabled block blocks startup for everyone until a debugger attaches, and the 5678 mapping in `compose.yaml` is marked development-only - remove it for production.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| Container stops at `Waiting for debugger attach...` | Expected: start the VS Code attach configuration. |
| `Address already in use` for port 5678 | Only one debug session can run at a time; the same host port is used by every repository. Stop the other debug container. |
| Breakpoint never hits or stays unbound | Check the launch config maps `remoteRoot` to `/app`, and that the file you edited is the one running in the container. |
