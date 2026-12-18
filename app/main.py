import logging
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from app.api.router import api_router
from app.core.config import settings
from app.core.logging import configure_logging, get_logger

configure_logging(settings.LOG_LEVEL)
logger = get_logger(__name__)

app = FastAPI(
    title="User Management API",
    description="User Management System API",
    version="1.0.0",
)

origins = [
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.middleware("http")
async def log_requests(
    request: Request,
    call_next: RequestResponseEndpoint,
) -> Response:

    start_time = time.perf_counter()
    method = request.method
    path = request.url.path

    try:
        response = await call_next(request)

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000

        logger.exception(
            "Unhandled exception | method=%s | path=%s | "
            "status=500 | duration_ms=%.2f",
            method,
            path,
            duration_ms,
        )

        raise

    duration_ms = (time.perf_counter() - start_time) * 1000

    log_level = (
        logging.ERROR if response.status_code >= 500
        else logging.WARNING if response.status_code >= 400
        else logging.INFO
    )

    logger.log(
        log_level,
        "Request completed | method=%s | path=%s | "
        "status=%d | duration_ms=%.2f",
        method,
        path,
        response.status_code,
        duration_ms,
    )

    return response

app.include_router(
    api_router,
    prefix="/api/v1",
)