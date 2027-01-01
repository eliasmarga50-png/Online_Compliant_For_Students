from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


def home(request):
    return render(request, "home.html")


@api_view(["GET"])
@permission_classes([AllowAny])
def api_health(request):
    """Basic API readiness probe."""
    return Response({"status": "ok", "service": "ocfs-backend"})
