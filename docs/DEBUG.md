# Debug Session

`cosmic-core` ships a `debugpy` attach setup so you can set breakpoints in the FastAPI service from VS Code. For the general debugging workflow - launch configurations, breakpoints, stepping, and the debug console - see the [official VS Code Python debugging guide](https://code.visualstudio.com/docs/python/debugging).

> [!NOTE]
> The launch configuration maps the container's `/app` to this repository, which assumes this repository is opened directly as the VS Code workspace. If your setup differs - a different container mount, a dev container, WSL, or a remote SSH session - you may need to change the path mappings (`remoteRoot`/`localRoot`) in `.vscode/launch.json` so breakpoints bind to the running code.

## Disable before committing

Re-comment the `Debugging` block in `apis/cores/apis.py` before you commit. An enabled block blocks startup for everyone until a debugger attaches, and the debugpy port mapping in `compose.yaml` is marked development-only - remove it for production.

## Running several debug sessions at once

Each repository publishes `debugpy` on its own host port, so all debug sessions can run at the same time with no configuration:

- [`cosmic-db`](https://github.com/TheOpenSI/cosmic-db/blob/main/.vscode/launch.json) uses **5678**
- [`cosmic-core`](https://github.com/TheOpenSI/cosmic-core/blob/production/.vscode/launch.json) uses **5679**
- [`cosmic-auth`](https://github.com/TheOpenSI/cosmic-auth/blob/main/.vscode/launch.json) uses **5680**

Start the dockerised setup as usual and pick the attach configuration in VS Code (the prompt's default is 5679):

```bash
# Linux/MacOS
docker compose up --build -d
```

```ps1
# Windows
docker compose up --build -d
```

The host port comes from `COSMIC_CORE_DEBUG_PORT`, declared in `examples/cosmic_cfg.example.env` and the generated `apis/cores/cosmic_cfg.env`. To use a different port, set it in `apis/cores/cosmic_cfg.env` and start the dockerised setup so it reads that file:

```bash
# Linux/MacOS
docker compose --env-file apis/cores/cosmic_cfg.env up --build -d
```

```ps1
# Windows
docker compose --env-file apis/cores/cosmic_cfg.env up --build -d
```

Or export it for a single start:

```bash
# Linux/MacOS
COSMIC_CORE_DEBUG_PORT=5681 docker compose up --build -d
```

```ps1
# Windows
$env:COSMIC_CORE_DEBUG_PORT='5681'
docker compose up --build -d
```

The shell overrides the file; a whole stack started from `cosmic-docker` needs the shell override because `--env-file` applies to the repository you start from. Enter the same port at the VS Code prompt.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| Container stops at `Waiting for debugger attach...` | Expected: start the VS Code attach configuration. |
| `Address already in use` for the debug port | Another debug session already publishes that host port. Set this repo's `COSMIC_CORE_DEBUG_PORT` to a free port (for example 5681) in `apis/cores/cosmic_cfg.env` (start Compose with `--env-file apis/cores/cosmic_cfg.env`) or export it, then enter the same port in the VS Code attach prompt. |
| Breakpoint never hits or stays unbound | Check the launch config maps `remoteRoot` to `/app`, and that the file you edited is the one running in the container. |