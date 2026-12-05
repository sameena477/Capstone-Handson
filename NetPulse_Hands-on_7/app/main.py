import re
import time
import uuid
from contextlib import asynccontextmanager

import structlog
from structlog import contextvars
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.db.database import engine
from app.db import models as db_models
from app.db.database import Base
from app.logging_config import configure_logging
from app.routes.devices import router
from app.routes.analytics import router as analytics_router
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError

configure_logging()
logger = structlog.get_logger("netpulse")
SAFE_REQUEST_ID = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    lifespan=lifespan,
    title="NetPulse",
    description="A modular SQLite-persistent network device monitoring API",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)
app.include_router(analytics_router)


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    contextvars.clear_contextvars()
    supplied_id = request.headers.get("X-Request-ID")
    request_id = supplied_id if supplied_id and SAFE_REQUEST_ID.fullmatch(supplied_id) else uuid.uuid4().hex
    contextvars.bind_contextvars(request_id=request_id)

    started = time.perf_counter()
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        response.headers["X-Request-ID"] = request_id
        return response
    except Exception:
        logger.exception("unexpected_exception", exception_type="UnexpectedException")
        raise
    finally:
        elapsed_ms = round((time.perf_counter() - started) * 1000, 3)
        route = request.scope.get("route")
        path = getattr(route, "path", request.url.path)
        logger.info(
            "request_completed",
            method=request.method,
            path=path,
            status_code=status_code,
            duration_ms=elapsed_ms,
        )
        contextvars.clear_contextvars()


@app.exception_handler(DeviceAlreadyExistsError)
async def device_already_exists_handler(request, exc: DeviceAlreadyExistsError):
    logger.warning(
        "domain_error",
        error_type="DeviceAlreadyExistsError",
        device_id=str(exc),
    )
    return JSONResponse(status_code=409, content={"detail": "Device already exists"})


@app.exception_handler(DeviceNotFoundError)
async def device_not_found_handler(request, exc: DeviceNotFoundError):
    logger.warning(
        "domain_error",
        error_type="DeviceNotFoundError",
        device_id=str(exc),
    )
    return JSONResponse(status_code=404, content={"detail": "Device not found"})
