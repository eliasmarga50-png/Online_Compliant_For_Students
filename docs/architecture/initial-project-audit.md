# Initial Project Audit: Online Complaint For Students (OCFS)

## 1. Executive Summary

The existing project is a server-rendered Django monolith (`ocfs_project`) using SQLite (`db.sqlite3`), Django templates, Bootstrap 5 (via CDN), and vanilla JavaScript. It is structured around five Django applications under `apps/`: `users`, `complaints`, `dashboard`, `notifications`, and `reports`.

The repository currently has a single initial commit (`c127036`) on `main` with a clean working tree. While the core domain intent (student complaint submission, admin responses, notifications, dashboards, and CSV/PDF reporting) is present, the codebase contains several incomplete flows, duplicate views, broken references, and architectural inconsistencies that must be addressed during modernization.

---

## 2. Existing Technology Stack

| Layer | Existing Implementation |
| --- | --- |
| Backend Framework | Django (`ocfs_project/settings.py`, `manage.py`) |
| Database | SQLite (`db.sqlite3`) via Django ORM |
| Frontend | Django Templates + Bootstrap 5.3.0 CDN + custom CSS/JS |
| Filtering | `django-filter` (`django_filters` in `INSTALLED_APPS`) |
| Static Files | WhiteNoise (`whitenoise.middleware.WhiteNoiseMiddleware`) |
| Reporting | Python `csv` module + `reportlab` (PDF generation) |
| Email | Django `console.EmailBackend` |

---

## 3. Repository & Application Inventory

### 3.1 Root Directory
- `manage.py` — Django CLI entry point (`DJANGO_SETTINGS_MODULE=ocfs_project.settings`)
- `.gitignore` — Ignores `__pycache__/`, `db.sqlite3`, `staticfiles/`
- `ocfs_project/` — Project configuration (`settings.py`, `urls.py`, `views.py`, `wsgi.py`, `asgi.py`)
- `apps/` — Modular Django applications
- `templates/` — Global templates (`base.html`, `home.html`, `includes/`, `registration/login.html`)
- `static/` — Global CSS and JS (`static/css/main.css`, `static/js/dashboard.js`, `static/js/validation.js`)

### 3.2 Django Applications (`apps/`)

1. **`apps.users`**
   - **Models**: Custom `User(AbstractUser)` with `role` (`STUDENT`, `ADMIN`, `SUPERADMIN`), `student_id`, `department`, `year`.
   - **Forms**: `RegisterForm(UserCreationForm)` exposing `username`, `email`, `password1`, `password2`, `student_id`, `department`, `year`.
   - **Views**: `home`, `register_view`, `login_view`, `logout_view`, `profile_view`, `student_dashboard`, `submit_complaint`, `admin_dashboard`, `update_complaint_status`, `superadmin_dashboard`.
   - **URLs**: Only wires `''` (`home`), `login/` (`auth_views.LoginView`), and `logout/` (`auth_views.LogoutView`).
   - **Access Control**: `decorators.py` (`student_required`, `admin_required`) and `utils.py` (`is_student`, `is_admin`, `is_superadmin`).

2. **`apps.complaints`**
   - **Models**: `Complaint` (`user`, `title`, `description`, `status` [`pending`, `in_review`, `resolved`], `created_at`) and `ComplaintResponse` (`complaint`, `responder`, `message`, `created_at`, `is_read`).
   - **Services**: `ComplaintService.create_complaint` and `ComplaintService.add_response`.
   - **Views**: `complaint_list`, `complaint_detail`, `complaint_create`, `complaint_update`, `complaint_history`, `add_response`.
   - **Filters**: `ComplaintFilter` (`status`, `created_at__date__gte`, `created_at__date__lte`).

3. **`apps.dashboard`**
   - **Views**: `dashboard` (routes by `is_superuser` / `is_staff` / default), `dashboard_home`, `redirect_view`.
   - **Utils**: `in_group`, `is_student`, `is_admin`, `is_superadmin`.

4. **`apps.notifications`**
   - **Models**: `Notification` (`user`, `message`, `is_read`, `created_at`, `complaint_id`).
   - **Services**: `NotificationService.create_notification`, `NotificationService.mark_all_as_read`.
   - **Signals**: `post_save` on `ComplaintResponse` triggers notification creation for `complaint.user`.

5. **`apps.reports`**
   - **Services**: `ReportService.export_complaints_csv`, `ReportService.export_complaints_pdf` (using `reportlab`).
   - **Utils**: `get_complaint_stats`, `get_daily_trends` (using `TruncDate` and `Count`).
   - **Views**: `report_list` (with date range filter), `report_detail`, `export_options`.

---

## 4. Confirmed Working vs. Incomplete Functionality

### Working / Implemented Foundations
- Custom `User` model with `role`, `student_id`, `department`, `year` configured via `AUTH_USER_MODEL = 'users.User'`.
- Basic complaint CRUD views for students (`complaint_list`, `complaint_detail`, `complaint_create`, `complaint_update`, `complaint_history`).
- Notification model, `NotificationService`, and `post_save` signal on `ComplaintResponse`.
- CSV and PDF export service structure using Python `csv` and `reportlab`.
- Daily complaint trend aggregation in `apps/reports/utils.py`.

### Incomplete / Unwired Functionality
- Registration, profile, password reset, and user-app dashboard views exist in `apps/users/views.py` and `apps/users/templates/users/` but are not wired in `apps/users/urls.py`.
- `apps/complaints/views.py` (`add_response`) references `complaints/add_response.html`, which does not exist in `apps/complaints/templates/complaints/`.
- `apps/dashboard/views.py` renders `student_dashboard.html` without passing context variables (`total`, `pending`, `in_review`, `resolved`, `unread_responses`, `complaints`) that the template expects.
- No `requirements.txt` exists in the repository, and `python manage.py check` currently fails with `ModuleNotFoundError: No module named 'reportlab'`.
