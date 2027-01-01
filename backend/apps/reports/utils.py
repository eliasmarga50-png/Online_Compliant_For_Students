


from django.db.models.functions import TruncDate
from django.db.models import Count


def get_complaint_stats(queryset):
    return {
        "total": queryset.count(),
        "pending": queryset.filter(status="pending").count(),
        "in_review": queryset.filter(status="in_review").count(),
        "resolved": queryset.filter(status="resolved").count(),
    }


def get_daily_trends(queryset):
    return (
        queryset
        .annotate(date=TruncDate("created_at"))
        .values("date")
        .annotate(count=Count("id"))
        .order_by("date")
    )