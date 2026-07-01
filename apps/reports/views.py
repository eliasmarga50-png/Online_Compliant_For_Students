


from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from apps.complaints.models import Complaint
from .utils import get_complaint_stats, get_daily_trends
from .services import ReportService
import json


def is_admin(user):
    return user.is_staff or user.is_superuser


@login_required
@user_passes_test(is_admin)
def report_list(request):
    complaints = Complaint.objects.all().order_by("-created_at")

    # ✅ Date filtering
    start_date = request.GET.get("start")
    end_date = request.GET.get("end")

    if start_date:
        complaints = complaints.filter(created_at__date__gte=start_date)
    if end_date:
        complaints = complaints.filter(created_at__date__lte=end_date)

    stats = get_complaint_stats(complaints)

    # ✅ Trend data
    trends = get_daily_trends(complaints)

    context = {
        "complaints": complaints[:20],
        "stats": stats,
        "start": start_date,
        "end": end_date,
        "trend_labels": json.dumps([str(t["date"]) for t in trends]),
        "trend_data": json.dumps([t["count"] for t in trends]),
    }

    return render(request, "reports/report_list.html", context)


@login_required
@user_passes_test(is_admin)
def report_detail(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk)

    return render(request, "reports/report_detail.html", {
        "complaint": complaint
    })


@login_required
@user_passes_test(is_admin)
def export_options(request):
    complaints = Complaint.objects.all()

    format_type = request.GET.get("format")

    if format_type == "csv":
        return ReportService.export_complaints_csv(complaints)

    if format_type == "pdf":
        return ReportService.export_complaints_pdf(complaints)

    return render(request, "reports/export_options.html")