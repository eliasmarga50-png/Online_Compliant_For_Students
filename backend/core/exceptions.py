import logging
from typing import Any

from django.conf import settings
from pymongo.errors import PyMongoError
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.response import Response

logger = logging.getLogger("ocfs.api")


class AppError(Exception):
    """Base application error for clean domain/service error handling."""

    status_code: int = status.HTTP_400_BAD_REQUEST
    error_code: str = "bad_request"
    default_message: str = "An error occurred while processing the request."

    def __init__(
        self,
        message: str | None = None,
        error_code: str | None = None,
        status_code: int | None = None,
        details: Any | None = None,
    ) -> None:
        self.message = message or self.default_message
        if error_code:
            self.error_code = error_code
        if status_code:
            self.status_code = status_code
        self.details = details
        super().__init__(self.message)


class NotFoundError(AppError):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = "not_found"
    default_message = "Requested resource was not found."


class ConflictError(AppError):
    status_code = status.HTTP_409_CONFLICT
    error_code = "conflict"
    default_message = "Resource already exists or conflicts with current state."


class ValidationError(AppError):
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    error_code = "validation_error"
    default_message = "Request validation failed."


class AuthenticationError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "authentication_failed"
    default_message = "Authentication credentials were invalid or expired."


class PermissionDeniedError(AppError):
    status_code = status.HTTP_403_FORBIDDEN
    error_code = "permission_denied"
    default_message = "You do not have permission to perform this action."


class DatabaseUnavailableError(AppError):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    error_code = "database_unavailable"
    default_message = "Database service is temporarily unavailable."


def _build_error_payload(
    message: str,
    code: str,
    details: Any | None = None,
    request_id: str | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "success": False,
        "error": {
            "code": code,
            "message": message,
        },
    }
    if details is not None:
        payload["error"]["details"] = details
    if request_id:
        payload["request_id"] = request_id
    return payload


def custom_exception_handler(exc: Exception, context: dict[str, Any]) -> Response:
    """Centralized DRF exception handler returning consistent, safe error envelopes."""
    from rest_framework.views import exception_handler

    request = context.get("request")
    request_id = getattr(request, "request_id", None) if request else None

    if isinstance(exc, AppError):
        return Response(
            _build_error_payload(exc.message, exc.error_code, exc.details, request_id),
            status=exc.status_code,
        )

    if isinstance(exc, PyMongoError):
        logger.exception("MongoDB operation failed", extra={"request_id": request_id})
        return Response(
            _build_error_payload(
                "Database operation failed.",
                "database_error",
                str(exc) if settings.DEBUG else None,
                request_id,
            ),
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    response = exception_handler(exc, context)
    if response is not None:
        if isinstance(exc, DRFValidationError):
            return Response(
                _build_error_payload(
                    "Invalid request payload.",
                    "validation_error",
                    response.data,
                    request_id,
                ),
                status=response.status_code,
            )
        if isinstance(exc, APIException):
            detail = (
                response.data.get("detail") if isinstance(response.data, dict) else response.data
            )
            return Response(
                _build_error_payload(
                    str(detail or exc.default_detail),
                    getattr(exc, "default_code", "api_error"),
                    None,
                    request_id,
                ),
                status=response.status_code,
            )
        return response

    logger.exception("Unhandled server exception", extra={"request_id": request_id})
    return Response(
        _build_error_payload(
            str(exc) if settings.DEBUG else "An unexpected internal error occurred.",
            "internal_server_error",
            None,
            request_id,
        ),
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
