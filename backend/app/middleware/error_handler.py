"""Global error handler middleware."""

import structlog
from fastapi import HTTPException as FastAPIHTTPException
from fastapi import Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

logger = structlog.get_logger(__name__)


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        try:
            return await call_next(request) 
        except (StarletteHTTPException, FastAPIHTTPException) as exc:
            return JSONResponse(
                status_code=exc.status_code,
                content={"detail": exc.detail},
                headers=getattr(exc, "headers", None),
            )
        except RequestValidationError as exc:
            logger.warning("request_validation_error", path=request.url.path, errors=exc.errors())
            return JSONResponse(
                status_code=422,
                content={"detail": exc.errors(), "message": "Input validation failed."},
            )
        except KeyError as exc:
            # Handle JobNotFoundError (subclasses KeyError)
            from app.services.candidate_store import JobNotFoundError
            if isinstance(exc, JobNotFoundError):
                logger.info("job_not_found_handled", path=request.url.path, error=str(exc))
                return JSONResponse(
                    status_code=404,
                    content={"detail": str(exc), "error_type": "JobNotFoundError"},
                )
            raise
        except ValueError as exc:
            # Handle DuplicateJobError (subclasses InvalidJobError, ValueError) -> 409
            from app.services.candidate_store import (
                DuplicateJobError,
                InvalidJobError,
                InvalidJobStatusError,
            )
            if isinstance(exc, DuplicateJobError):
                logger.warning("duplicate_job_error_handled", path=request.url.path, error=str(exc))
                return JSONResponse(
                    status_code=409,
                    content={"detail": str(exc), "error_type": "DuplicateJobError"},
                )
            if isinstance(exc, (InvalidJobStatusError, InvalidJobError)):
                logger.warning("invalid_job_error_handled", path=request.url.path, error=str(exc))
                return JSONResponse(
                    status_code=400,
                    content={"detail": str(exc), "error_type": type(exc).__name__},
                )
            logger.warning("bad_request_value_error", path=request.url.path, error=str(exc))
            return JSONResponse(
                status_code=400,
                content={"detail": str(exc)},
            )
        except OSError as exc:
            from app.services.candidate_store import JobPersistenceError, JobStorageError
            if isinstance(exc, JobStorageError):
                logger.error("job_storage_error_handled", path=request.url.path, error=str(exc))
                return JSONResponse(
                    status_code=503,
                    content={
                        "detail": "Storage service temporarily unavailable. Please retry shortly.",
                        "error_type": "JobStorageError",
                    },
                )
            if isinstance(exc, JobPersistenceError):
                logger.error("job_persistence_error_handled", path=request.url.path, error=str(exc))
                return JSONResponse(
                    status_code=500,
                    content={
                        "detail": "Failed to persist job data to disk safely.",
                        "error_type": "JobPersistenceError",
                    },
                )
            raise
        except Exception as exc:
            try:
                safe_err = str(exc).encode("ascii", "replace").decode("ascii")
                logger.error(
                    "unhandled_exception",
                    path=request.url.path,
                    error=safe_err,
                    exc_info=True,
                )
            except Exception:
                pass
            return JSONResponse(
                status_code=500,
                content={
                    "detail": "An internal processing error occurred while handling your request.",
                    "error_type": type(exc).__name__,
                },
            )