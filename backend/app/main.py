from fastapi import FastAPI
from fastapi import HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.ai import router as ai_router
from app.api.cad import router as cad_router
from app.api.cad_editing import router as cad_editing_router
from app.api.cad_generation import router as cad_generation_router
from app.api.backups import router as backups_router
from app.api.design_options import router as design_options_router
from app.api.diagnostics import router as diagnostics_router
from app.api.dfm import router as dfm_router
from app.api.exports import router as exports_router
from app.api.freecad import router as freecad_router
from app.api.health import router as health_router
from app.api.learning import router as learning_router
from app.api.memory import router as memory_router
from app.api.logs import router as logs_router
from app.api.project_health import router as project_health_router
from app.api.prompt_sessions import router as prompt_sessions_router
from app.api.projects import router as projects_router
from app.api.revisions import router as revisions_router
from app.api.settings import router as settings_router
from app.api.sketch import router as sketch_router
from app.api.templates import router as templates_router
from app.core.config import settings
from app.core.errors import ApiError, api_error_handler, http_exception_handler


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "tauri://localhost",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_exception_handler(ApiError, api_error_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.include_router(health_router)
    app.include_router(auth_router)
    app.include_router(settings_router)
    app.include_router(projects_router)
    app.include_router(diagnostics_router)
    app.include_router(project_health_router)
    app.include_router(logs_router)
    app.include_router(backups_router)
    app.include_router(templates_router)
    app.include_router(prompt_sessions_router)
    app.include_router(cad_router)
    app.include_router(cad_editing_router)
    app.include_router(cad_generation_router)
    app.include_router(revisions_router)
    app.include_router(dfm_router)
    app.include_router(exports_router)
    app.include_router(ai_router)
    app.include_router(design_options_router)
    app.include_router(freecad_router)
    app.include_router(sketch_router)
    app.include_router(learning_router)
    app.include_router(memory_router)
    return app


app = create_app()
