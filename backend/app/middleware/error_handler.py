"""Global error handler middleware."""

import structlog
from fastapi import HTTPException as FastAPIHTTPException, Request, Response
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
        except ValueError as exc:
            logger.warning("bad_request_value_error", path=request.url.path, error=str(exc))
            return JSONResponse(
                status_code=400,
                content={"detail": str(exc)},
            )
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