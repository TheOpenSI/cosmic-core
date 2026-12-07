### Core modules ###
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


### Type hint modules ###
from typing import Any


### Internal modules ###
from .configs import get_cors_allow_origins
from ..routers.apis import memories, models
from ..routers.regulars import cosmic
from ...src.opensi_cosmic import OpenSICoSMIC
from ...src.rag.document_index import DocumentIndex
from ...src.rag.storage_events import StorageEventWatcher
from ...utils.env import MEMORIES_ROOT


# =====================Debugging========================
# Uncomment the following lines to enable debugging:
#
# import debugpy
# print("Waiting for debugger attach...")
# debugpy.listen(("0.0.0.0", 5678))
# debugpy.wait_for_client()
# print("Debugger attached!")
# =======================================================



@asynccontextmanager
async def lifespan(app: FastAPI):
    # Equivalent to the explicit 'startup' event
    opensi_cosmic_instance: OpenSICoSMIC = OpenSICoSMIC()
    opensi_cosmic_default_configs: list[dict[str, dict[str, Any]]] = opensi_cosmic_instance.get_configs()

    # INFO:
    # ======================================================================== #
    # Let's say that during development, we did some changes to any file that
    # is/are Python file(s). Because hot-reload flag is enabled for FastAPI so
    # that we can see the changes immidiately, it'll always backtrack changes
    # starting from this file, then files that use `APIRouter()` class for
    # endpoints creation in `/docs` page, then finally file with changes.
    # Because of this, everytime `OpenSICoSMIC()` class get called/imported in
    # the first 2 checks, FastAPI will then have to re-initialise it twice so
    # that all other files can technically use methods defined in that class
    # without issues. However, this's the main issue that 'cause the double
    # initialisation issue, which could slow down development workflow depends
    # on your machine and installed model.
    #
    # By putting the core class into FastAPI's `State()`, it'll know that these
    # vars here needs to be loaded first before the API platform (or `/docs`
    # page) get started up. How does FastAPI know about this? That's just how it
    # works under the hood:
    #               [loaded any data into state during execution]
    #                                    |
    #                                    |
    #                                    v
    #                        [loaded API platform page]
    #                                    |
    #                                    |
    #                                    v
    #                            [finish execution]
    #
    # References:
    # [FastAPI docs](https://fastapi.tiangolo.com/reference/fastapi/#fastapi.FastAPI.state)
    # ======================================================================== #
    app.state.opensi_cosmic = opensi_cosmic_instance
    app.state.default_configs = (
        # Similar trick to prevent having to perform expensive for-loop. Take a
        # look at `src/opensi_cosmic.py` [Line 85]
        list((opensi_cosmic_default_configs[0]).values())[0]
        if   (opensi_cosmic_default_configs)
        else ({})
    )

    # Initialize document indexes for global and user memory management.
    global_document_index: DocumentIndex = DocumentIndex(
        persist_path=str(MEMORIES_ROOT.joinpath("global", "global_document_index.json"))
    )
    user_document_index: DocumentIndex = DocumentIndex(
        persist_path=str(MEMORIES_ROOT.joinpath("users", "user_document_index.json"))
    )

    app.state.global_document_index = global_document_index
    app.state.user_document_index = user_document_index

    memories.set_document_indexes(
        global_index=global_document_index,
        user_index=user_document_index
    )

    # Shared vector database (created during OpenSICoSMIC.__init__ via set_up_qa).
    # Used both by the autonomous folder watcher (global memory) and the API
    # upload path (user/session memory) so every tier embeds with metadata.
    vector_database = opensi_cosmic_instance.rag.vector_database
    memories.set_vector_database(vector_database=vector_database)

    # Initialize storage event watcher for autonomous file monitoring (uses global index)
    # All service info derives from the get_services(raw=True)
    inst = opensi_cosmic_instance
    storage_watcher: StorageEventWatcher = StorageEventWatcher(
        watched_path=str(MEMORIES_ROOT.joinpath("global")),
        document_index=global_document_index,
        get_rag_required_services=lambda: [
            s["id"] for s in inst.get_services(raw=True)
            if s.get("memory_capability") is True
        ],
        get_service_id_by_name=lambda n: next(
            (s["id"] for s in inst.get_services(raw=True)
             if (s.get("name") or "").lower() == n.lower()),
            None,
        ),
        get_raw_services=lambda: inst.get_services(raw=True),
        vector_database=vector_database,
    )
    app.state.storage_watcher = storage_watcher

    # Start file system watcher and sync with current filesystem state
    storage_watcher.start()
    storage_watcher.sync_with_filesystem()

    # Server is running
    yield


    # Equivalent to the explicit 'shutdown' event
    app.state.opensi_cosmic.quit()
    storage_watcher.stop()


app: FastAPI = FastAPI(
    lifespan=lifespan,
    title="CoSMIC Internal API"
)


CORS_ALLOW_ORIGIN: list[str] = get_cors_allow_origins()

app.add_middleware(
    middleware_class=CORSMiddleware,
    allow_origins=CORS_ALLOW_ORIGIN,  # or ["*"] to allow all
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(router=models.router)
app.include_router(router=cosmic.router)
app.include_router(router=memories.router)