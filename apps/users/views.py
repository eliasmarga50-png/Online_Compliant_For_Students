

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .forms import RegisterForm
from .models import User
from apps.complaints.models import Complaint


# ================= HOME =================
def home(request):
    return render(request, 'home.html')


# ================= REGISTER =================
def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save(commit=False)

            # FORCE STUDENT ROLE
            user.role = "STUDENT"
            user.save()

            messages.success(request, 'Account created successfully!')
            return redirect('login')

    else:
        form = RegisterForm()

    return render(request, 'users/register.html', {'form': form})


# ================= LOGIN =================
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)

            # SIMPLE SAFE REDIRECT (FIXED)
            return redirect('home')

        messages.error(request, 'Invalid credentials')

    return render(request, 'users/login.html')


# ================= LOGOUT =================
def logout_view(request):
    logout(request)
    return redirect('home')


# ================= PROFILE =================
@login_required
def profile_view(request):
    return render(request, 'users/profile.html')


# ================= STUDENT DASHBOARD =================
@login_required
def student_dashboard(request):
    if request.user.role != "STUDENT":
        return redirect('home')

    complaints = Complaint.objects.filter(user=request.user)

    return render(request, 'dashboard/student_dashboard.html', {
        'complaints': complaints
    })


# ================= SUBMIT COMPLAINT =================
@login_required
def submit_complaint(request):
    if request.user.role != "STUDENT":
        return redirect('home')

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')

        Complaint.objects.create(
            user=request.user,
            title=title,
            description=description
        )

        messages.success(request, 'Complaint submitted successfully!')
        return redirect('student_dashboard')

    return render(request, 'users/submit_complaint.html')


# ================= ADMIN DASHBOARD =================
@login_required
def admin_dashboard(request):
    if request.user.role not in ["ADMIN", "SUPERADMIN"]:
        return redirect('home')

    complaints = Complaint.objects.all()

    return render(request, 'dashboard/admin_dashboard.html', {
        'complaints': complaints
    })


# ================= UPDATE COMPLAINT =================
@login_required
def update_complaint_status(request, complaint_id):
    if request.user.role not in ["ADMIN", "SUPERADMIN"]:
        return redirect('home')

    complaint = get_object_or_404(Complaint, id=complaint_id)

    if request.method == 'POST':
        complaint.status = request.POST.get('status')
        complaint.save()

        messages.success(request, 'Complaint updated successfully!')
        return redirect('admin_dashboard')

    return redirect('admin_dashboard')


# ================= SUPER ADMIN =================
@login_required
def superadmin_dashboard(request):
    if request.user.role != "SUPERADMIN":
        return redirect('home')

    users = User.objects.all()

    return render(request, 'dashboard/superadmin_dashboard.html', {
        'users': users
    })