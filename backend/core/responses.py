from typing import Any, Optional

from rest_framework import status
from rest_framework.response import Response


def success_response(
    data: Any = None,
    message: Optional[str] = None,
    status_code: int = status.HTTP_200_OK,
    meta: Optional[dict[str, Any]] = None,
) -> Response:
    """Return a standardized success JSON envelope."""
    payload: dict[str, Any] = {"success": True}
    if message is not None:
        payload["message"] = message
    if data is not None:
        payload["data"] = data
    if meta is not None:
        payload["meta"] = meta
    return Response(payload, status=status_code)


def created_response(
    data: Any = None,
    message: str = "Resource created successfully.",
    meta: Optional[dict[str, Any]] = None,
) -> Response:
    return success_response(
        data=data,
        message=message,
        status_code=status.HTTP_201_CREATED,
        meta=meta,
    )


def paginated_response(
    items: list[Any],
    page: int,
    page_size: int,
    total: int,
    message: Optional[str] = None,
) -> Response:
    total_pages = max(1, (total + page_size - 1) // page_size) if page_size > 0 else 1
    meta = {
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_previous": page > 1,
    }
    return success_response(data=items, message=message, meta=meta)
