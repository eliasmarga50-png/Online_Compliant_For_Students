from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from core.db.repository import BaseRepository

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


@dataclass
class PaginationParams:
    page: int
    page_size: int

    @property
    def skip(self) -> int:
        return (self.page - 1) * self.page_size


def parse_pagination_params(query_params: dict[str, Any]) -> PaginationParams:
    """Parse and clamp page and page_size from request query parameters."""
    try:
        page = max(1, int(query_params.get("page", 1)))
    except (TypeError, ValueError):
        page = 1

    try:
        page_size = int(query_params.get("page_size", DEFAULT_PAGE_SIZE))
    except (TypeError, ValueError):
        page_size = DEFAULT_PAGE_SIZE

    page_size = max(1, min(page_size, MAX_PAGE_SIZE))
    return PaginationParams(page=page, page_size=page_size)


def paginate_repository(
    repository: BaseRepository,
    filter_query: dict[str, Any] | None = None,
    sort: list[tuple[str, int]] | None = None,
    page: int = 1,
    page_size: int = DEFAULT_PAGE_SIZE,
    serializer_fn: Callable[[dict[str, Any]], Any] | None = None,
) -> dict[str, Any]:
    """Execute a paginated query against a MongoDB repository."""
    params = PaginationParams(page=max(1, page), page_size=max(1, min(page_size, MAX_PAGE_SIZE)))
    total = repository.count(filter_query)
    docs = repository.find_many(
        filter_query=filter_query,
        sort=sort,
        skip=params.skip,
        limit=params.page_size,
    )
    items = [serializer_fn(doc) for doc in docs] if serializer_fn else docs
    return {
        "items": items,
        "page": params.page,
        "page_size": params.page_size,
        "total": total,
    }
