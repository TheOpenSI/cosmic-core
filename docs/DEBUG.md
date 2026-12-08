# Debug Session

`cosmic-core` ships a `debugpy` attach setup so you can set breakpoints in the FastAPI service and step through a request without leaving VS Code.

> [!NOTE]
> The support lives on `cosmic-core`'s `Development` branch: the `debugpy` dev dependency, the 5678 port mapping in `compose.yaml`, and `.vscode/launch.json`. If your branch predates it, pull `Development` first.

## Prerequisites

- Docker and Docker Compose, with this repository set up for Docker as the [Quick Start](../README.md#quick-start) describes - config files generated and containers running.
- VS Code with the Python extension, which provides the attach debugger.

## 1. Enable the debug listener

Open `api.py` and uncomment the `Debugging` block near the imports:

```python
# =====================Debugging========================
# Uncomment the following lines to enable debugging:
#
# import debugpy
# print("Waiting for debugger attach...")
# debugpy.listen(("0.0.0.0", 5678))
# debugpy.wait_for_client()
# print("Debugger attached!")
# =======================================================
```

`debugpy.listen(("0.0.0.0", 5678))` opens the listener inside the container, and `wait_for_client()` pauses startup until a debugger attaches. While the block is enabled, the service answers no requests until you attach.

## 2. Start the service

From the repository root:

```bash
docker compose up --build -d
docker compose logs -f cosmic
```

The log shows `Waiting for debugger attach...` and stops there until step 3.

## 3. Attach from VS Code

1. Open this repository as the VS Code workspace folder.
2. Open **Run and Debug** (`Ctrl+Shift+D`).
3. Pick **Attach `debugpy` to CoSMIC Docker container** from `.vscode/launch.json`, then start it (`F5`).

It connects to `127.0.0.1:5678` and maps the container's `/app` to this repository. The container log then prints `Debugger attached!` and the service starts.

> [!NOTE]
> The launch configuration maps the container's `/app` to this repository, which assumes this repository is opened directly as the VS Code workspace. If your setup differs - a different container mount, a dev container, WSL, or a remote SSH session - you may need to change the path mappings (`remoteRoot`/`localRoot`) in `.vscode/launch.json` so breakpoints bind to the running code.

## 4. Verify with a breakpoint

Set a breakpoint in a module you want to inspect (for example a route handler in `backend/routers/cosmic.py`), then open the service's `/docs` URL from the README's **Verifying Docker Services** step and send a request. Execution pauses at the breakpoint, with the call stack and variables available in VS Code.

## 5. Disable before committing

Re-comment the block before you commit. An enabled block blocks startup for everyone until a debugger attaches, and the 5678 mapping in `compose.yaml` is marked development-only - remove it for production.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| Container stops at `Waiting for debugger attach...` | Expected: start the VS Code attach configuration (step 3). |
| `Address already in use` for port 5678 | Only one debug session can run at a time; the same host port is used by every repository. Stop the other debug container. |
| Breakpoint never hits or stays unbound | Check the launch config maps `remoteRoot` to `/app`, and that the file you edited is the one running in the container. |
| Changes to the entry module are ignored | Restart the service: `docker compose up -d --force-recreate cosmic`. Use `--build` after dependency changes. |
