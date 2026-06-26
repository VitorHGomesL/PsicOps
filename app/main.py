from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.database.base import Base
from app.database.connection import engine, secure_sqlite_database_file
from app.modules.tasks.router import router as tasks_router
from app.shared.exceptions import (
    BusinessRuleViolationError,
    ResourceNotFoundError,
)


def create_app(init_database: bool = True) -> FastAPI:
    settings = get_settings()

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        if init_database:
            Base.metadata.create_all(bind=engine)
            secure_sqlite_database_file(settings.database_url)
        yield

    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="API para gerenciamento de tarefas do PsicOps.",
        lifespan=lifespan,
    )

    @application.exception_handler(ResourceNotFoundError)
    async def resource_not_found_handler(
        _request: Request,
        exc: ResourceNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": str(exc)},
        )

    @application.exception_handler(BusinessRuleViolationError)
    async def business_rule_handler(
        _request: Request,
        exc: BusinessRuleViolationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail": str(exc)},
        )

    @application.exception_handler(RequestValidationError)
    async def request_validation_handler(
        _request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        sanitized_errors = [
            {
                key: value
                for key, value in error.items()
                if key not in {"input", "ctx"}
            }
            for error in exc.errors()
        ]
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail": sanitized_errors},
        )

    application.include_router(tasks_router)

    @application.get("/", tags=["Health"])
    def root() -> dict[str, str]:
        return {
            "message": "PsicOps API está online.",
            "docs": "/docs",
        }

    return application


app = create_app()
