"""
Structure smoke test for the COSMIC-236 refactor.

Run from the repo root: `python tests/test_structure.py`.

It imports the app, checks the routed endpoints, the model/tokenise/prompt
registries, the prompt assets, the original memory layout and the relocated
path constants. The lifespan is not started, so Qdrant, Ollama and `cosmic-db` are
not required.
"""


### Core modules ###
import contextlib
import io
import os
import re
from pathlib import Path


### Type hint modules ###


### Internal modules ###
from _bootstrap import PROJECT_ROOT
import main as entrypoint
from cosmic_core.prompts import system_prompts, user_prompts
from cosmic_core.src import models, tokenise
from cosmic_core.src.rag.base import RAGBase
from cosmic_core.src.services.chess.chess import StockfishFENNextMove, STOCKFISH_BINARY_PATH
from cosmic_core.utils import env as env_module
from cosmic_core.utils.env import MEMORIES_ROOT
from cosmic_core.utils.env import PROJECT_ROOT as ENV_PROJECT_ROOT


EXPECTED_ROUTES: set[tuple[str, str]] = {
    ("/api/v1/cosmic", "POST"),
    ("/api/v1/cosmic", "PATCH"),
    ("/api/v1/memory/session/delete", "POST"),
    ("/api/v1/memory/upload", "POST"),
    ("/api/v1/models", "GET"),
    ("/api/v1/models/pull", "POST"),
    ("/api/v1/models/pull/{job_id}", "GET"),
    ("/api/v1/models/{model_name}", "DELETE"),
}

SYSTEM_PROMPTS: tuple[str, ...] = (
    "Mistral7bv01",
    "Mistral7bInstructv01",
    "Gemma7b",
    "Gemma7bIt",
    "GPT",
    "Ollama",
    "MistralFinetuned",
    "FENNextMoveAnalyse",
    "FENNextMoveAnalyseMistralFinetuned",
)
USER_PROMPTS: tuple[str, ...] = (
    "GeneralUserPrompt",
    "FENNextMovePredict",
    "FENNextMoveAnalyse",
    "FENNextMoveAnalyseMistralFinetuned",
    "CoTGeneration",
)
MODELS: tuple[str, ...] = (
    "Mistral7bv01",
    "Mistral7bInstructv01",
    "MistralFinetuned",
    "Gemma7b",
    "Gemma7bIt",
    "GPT",
    "Ollama",
)
TOKENISERS: tuple[str, ...] = (
    "TokenizerBase",
    "Mistral7bv01",
    "Mistral7bInstructv01",
    "MistralFinetuned",
    "Gemma7b",
    "Gemma7bIt",
    "GPT",
    "Ollama",
)
IMPORT_GROUPS: tuple[str, ...] = (
    "### Core modules ###",
    "### Type hint modules ###",
    "### Internal modules ###",
)
LEGACY_PATHS: tuple[str, ...] = (
    "backend",
    "modules",
    "pipelines",
    "types",
    "third_party",
    "default",
    "docker/dockerfiles",
    "bins/third_party",
    "apis/cores/dependencies.py",
    "apis/cores/db.py",
    "data/memories/system",
    "data/memories/user",
    "data/memories/session",
    "src/services/qa.py",
    "src/services/memory",
    "src/services/llms",
    "src/services/rag.py",
    "src/services/vector_database.py",
    "src/services/document_index.py",
    "src/services/storage_events.py",
    "src/services/attachment_context.py",
    "src/services/general_qa_answering/qa.py",
    "src/services/general_qa_answering/fallback_service.py",
    "src/services/general_qa_answering/system_information_service.py",
    "src/models/llms.py",
    "src/models/tokenizer.py",
    "src/models/gemma",
    "src/models/chatgpt",
    "src/tokenise/gemma",
    "src/tokenise/chatgpt",
    "src/query_analyser/user_prompt.py",
    "prompts/system_prompts/slms",
    "prompts/user_prompts/slms",
    "prompts/system_prompts/models/gemma",
    "prompts/system_prompts/models/chatgpt",
    "demo.py",
    "test.ipynb",
    "file_list.csv",
    ".env.example",
)
ABSOLUTE_IMPORT_PREFIXES: tuple[str, ...] = (
    "from src.",
    "from apis.",
    "from prompts.",
    "from utils.",
    "import src.",
    "import apis.",
    "import prompts.",
    "import utils.",
)
JOIN_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bPROJECT_ROOT\s*/\s*"),
    re.compile(r"\bMEMORIES_ROOT\s*/\s*"),
    re.compile(r"\bsave_dir\s*/\s*"),
    re.compile(r"\bsession_dir\s*/\s*"),
)


class _Doc:
    def __init__(self, memory_type: str) -> None:
        self.metadata = {"memory_type": memory_type}
        self.page_content = ""


def check_routes() -> None:
    routes = {
        (route.path, method)
        for route in entrypoint.app.routes
        for method in (getattr(route, "methods", None) or ())
    }

    missing = EXPECTED_ROUTES - routes
    assert not missing, f"missing API routes: {sorted(missing)}"


def check_prompts() -> None:
    for name in SYSTEM_PROMPTS:
        assert hasattr(system_prompts, name), f"system prompt registry misses {name}"

    for name in USER_PROMPTS:
        assert hasattr(user_prompts, name), f"user prompt registry misses {name}"

    prompter = system_prompts.GPT()

    for persona in ("academic_governance", "document_qa", "system_information"):
        assert prompter._load_service_prompt(persona).strip(), f"missing prompt asset {persona}"


def check_registries() -> None:
    for name in MODELS:
        assert hasattr(models, name), f"model registry misses {name}"

    for name in TOKENISERS:
        assert hasattr(tokenise, name), f"tokenise registry misses {name}"


def check_paths() -> None:
    assert ENV_PROJECT_ROOT == PROJECT_ROOT
    assert MEMORIES_ROOT == Path("/app/data/memories")
    assert STOCKFISH_BINARY_PATH == PROJECT_ROOT.joinpath(
        "bins",
        "Stockfish",
        "src",
        "stockfish"
    )

    for key in ("OLLAMA_SERVICE_NAME", "QDRANT_URL", "RAG_EMBEDDING_MODEL", "RAG_TOPK"):
        assert os.environ.get(key), f"missing env {key}"

    for legacy in LEGACY_PATHS:
        assert not PROJECT_ROOT.joinpath(legacy).exists(), f"legacy path still exists: {legacy}"

    for tier in ("global", "users"):
        assert PROJECT_ROOT.joinpath("data", "memories", tier).exists(), f"missing memory path: {tier}"


def check_memory_priority() -> None:
    assert RAGBase._scope_rank(_Doc("session")) == 0
    assert RAGBase._scope_rank(_Doc("user")) == 1
    assert RAGBase._scope_rank(_Doc("global_memory")) == 2


def check_debug_config() -> None:
    example = PROJECT_ROOT.joinpath("examples", "cosmic_cfg.example.env").read_text(encoding="utf-8")
    compose = PROJECT_ROOT.joinpath("compose.yaml").read_text(encoding="utf-8")

    assert "COSMIC_CORE_DEBUG_PORT=5679" in example, "missing debug port in cfg example"
    assert "${COSMIC_CORE_DEBUG_PORT:-5679}" in compose, "missing debug port default in compose"


def check_env_fallback() -> None:
    original_env_files = env_module.ENV_FILES
    original_example_files = env_module.EXAMPLE_ENV_FILES

    try:
        env_module.ENV_FILES = (PROJECT_ROOT.joinpath("missing-runtime.env"),)
        env_module.EXAMPLE_ENV_FILES = (
            PROJECT_ROOT.joinpath("examples", "cosmic_cfg.example.env"),
        )
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            env_module.load_env()

        warning = output.getvalue()
        assert "Warning" in warning and "setup.sh" in warning, "missing env fallback warning"
    finally:
        env_module.ENV_FILES = original_env_files
        env_module.EXAMPLE_ENV_FILES = original_example_files


def check_chess_engine() -> None:
    if not STOCKFISH_BINARY_PATH.is_file():
        return

    engine = StockfishFENNextMove()
    assert engine.stockfish.get_best_move() is not None


def check_relative_imports() -> None:
    skip_parts = {
        "Fen-To-Board-Image",
        "Stockfish",
        ".venv",
        "__pycache__",
    }

    for path in PROJECT_ROOT.rglob("*.py"):
        if skip_parts & set(path.parts):
            continue

        relative = path.relative_to(PROJECT_ROOT).as_posix()

        if not relative.startswith(("apis/", "src/", "prompts/", "utils/")):
            continue

        for line in path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()

            if stripped.startswith(ABSOLUTE_IMPORT_PREFIXES):
                raise AssertionError(f"absolute internal import in {relative}: {stripped}")


def check_import_groups() -> None:
    skip_parts = {
        "Fen-To-Board-Image",
        "Stockfish",
        ".venv",
        "__pycache__",
    }

    for path in PROJECT_ROOT.rglob("*.py"):
        if skip_parts & set(path.parts):
            continue

        text = path.read_text(encoding="utf-8")
        positions = [text.find(header) for header in IMPORT_GROUPS]

        assert all(position >= 0 for position in positions), (
            f"missing import group in {path.relative_to(PROJECT_ROOT)}"
        )
        assert positions == sorted(positions), (
            f"import groups out of order in {path.relative_to(PROJECT_ROOT)}"
        )


def check_joinpath() -> None:
    skip_parts = {
        "Fen-To-Board-Image",
        "Stockfish",
        ".venv",
        "__pycache__",
    }

    for path in PROJECT_ROOT.rglob("*.py"):
        if skip_parts & set(path.parts):
            continue

        for line in path.read_text(encoding="utf-8").splitlines():
            for pattern in JOIN_PATTERNS:
                if pattern.search(line):
                    raise AssertionError(
                        f"path joined with / in {path.relative_to(PROJECT_ROOT)}: {line.strip()}"
                    )


def run() -> None:
    check_routes()
    check_prompts()
    check_registries()
    check_paths()
    check_memory_priority()
    check_debug_config()
    check_env_fallback()
    check_chess_engine()
    check_relative_imports()
    check_import_groups()
    check_joinpath()
    print("OK: routes, registries, prompts, memory layout, imports and paths")


if __name__ == "__main__":
    run()