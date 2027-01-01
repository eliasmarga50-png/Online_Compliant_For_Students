


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Complaint
from .forms import ComplaintForm, ComplaintResponseForm
from .services import ComplaintService


@login_required
def complaint_list(request):
    complaints = Complaint.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "complaints/complaint_list.html", {"complaints": complaints})


@login_required
def complaint_detail(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk, user=request.user)
    return render(request, "complaints/complaint_detail.html", {"complaint": complaint})


@login_required
def complaint_create(request):
    if request.method == "POST":
        form = ComplaintForm(request.POST)
        if form.is_valid():
            ComplaintService.create_complaint(request.user, form.cleaned_data)
            return redirect("complaints:list")
    else:
        form = ComplaintForm()

    return render(request, "complaints/complaint_form.html", {"form": form})


@login_required
def complaint_update(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk, user=request.user)

    form = ComplaintForm(request.POST or None, instance=complaint)

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("complaints:detail", pk=pk)

    return render(request, "complaints/complaint_update.html", {
        "form": form,
        "complaint": complaint
    })


@login_required
def complaint_history(request):
    complaints = Complaint.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "complaints/complaint_history.html", {"complaints": complaints})


# Admin-only response
def is_admin(user):
    return user.is_staff


@user_passes_test(is_admin)
def add_response(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk)

    if request.method == "POST":
        form = ComplaintResponseForm(request.POST)
        if form.is_valid():
            ComplaintService.add_response(
                complaint,
                request.user,
                form.cleaned_data["message"]
            )
            return redirect("complaints:detail", pk=pk)
    else:
        form = ComplaintResponseForm()

    return render(request, "complaints/add_response.html", {
        "form": form,
        "complaint": complaint
    })