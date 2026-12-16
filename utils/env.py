### Core modules ###
from pathlib import Path
from dotenv import load_dotenv


### Type hint modules ###


### Internal modules ###
from .log_tool import set_color


# Repository root: utils/env.py -> utils/ -> root.
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent


# Runtime files are created by `bins/setup.*` and are gitignored; the examples
# keep a fresh clone runnable. Secrets belong in the runtime config file.
ENV_FILES: tuple[Path, ...] = (
    PROJECT_ROOT.joinpath("apis", "cores", "cosmic_cfg.env"),
    PROJECT_ROOT.joinpath("src", "cosmic_core.env"),
)
EXAMPLE_ENV_FILES: tuple[Path, ...] = (
    PROJECT_ROOT.joinpath("examples", "cosmic_cfg.example.env"),
    PROJECT_ROOT.joinpath("examples", "cosmic_core.example.env"),
)
MEMORIES_ROOT: Path = Path("/app/data/memories")


def load_env() -> None:
    """
    Load configuration into `os.environ` without overwriting anything already set.

    Precedence: OS environment > runtime env files > examples.
    """
    for env_file, example_file in zip(ENV_FILES, EXAMPLE_ENV_FILES):
        if env_file.is_file():
            load_dotenv(
                dotenv_path=env_file,
                override=False
            )
        elif example_file.is_file():
            print(
                set_color(
                    status="warning",
                    information=(
                        f"Missing runtime config {env_file}; falling back to example "
                        f"{example_file}. Run bins/setup.sh (Linux/macOS) or "
                        "bins/setup.ps1 (Windows) to create it."
                    )
                )
            )

    for example_file in EXAMPLE_ENV_FILES:
        if example_file.is_file():
            load_dotenv(
                dotenv_path=example_file,
                override=False
            )