import time

from django.shortcuts import render
from pymongo.errors import PyMongoError
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

from core.db import get_database
from core.exceptions import DatabaseUnavailableError
from core.responses import success_response


def home(request):
    return render(request, "home.html")


@api_view(["GET"])
@permission_classes([AllowAny])
def api_health(request):
    """Basic API liveness probe."""
    return success_response(data={"status": "ok", "service": "ocfs-backend"})


@api_view(["GET"])
@permission_classes([AllowAny])
def db_health(request):
    """MongoDB readiness probe measuring database connectivity and ping latency."""
    start = time.perf_counter()
    try:
        db = get_database()
        db.command("ping")
        latency_ms = round((time.perf_counter() - start) * 1000, 2)
    except PyMongoError as exc:
        raise DatabaseUnavailableError(
            message="MongoDB health check failed.",
            details=str(exc),
        ) from exc

    return success_response(
        data={
            "status": "ok",
            "database": db.name,
            "latency_ms": latency_ms,
        }
    )
