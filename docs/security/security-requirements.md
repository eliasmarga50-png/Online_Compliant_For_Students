# Security Requirements & Threat Controls

## 1. Authentication & Token Security
- **Password Hashing**: Django's PBKDF2-SHA256 (`make_password` / `check_password`) with strong minimum length and complexity validation.
- **JWT Authentication**: Short-lived access tokens + rotating refresh tokens with server-side `token_blacklist` revocation on logout, password change, or account suspension.
- **Account Lifecycle**: Explicit `is_active` and `is_suspended` checks enforced on every login and token refresh.

## 2. Authorization & Data Isolation
- **Backend Enforcement**: All permissions enforced in DRF permission classes and service layers; frontend route guards are UX-only.
- **Student Privacy**: Students can only read/update their own complaints and messages. Internal administrative notes (`is_internal=True`) are stripped from all student-facing serializers and queries.
- **Department Scoping**: Department Administrators (`ADMIN`) can only access and mutate complaints assigned to their department(s).
- **Anonymous Complaints**: Submitter identity is hidden from department administrators in standard views, while technical ownership/audit references remain protected at the superadmin/system level without false claims of absolute untraceability.

## 3. Input, File Upload & Transport Security
- **Validation**: Strict Pydantic + DRF serializer validation; MongoDB query inputs sanitized against NoSQL operator injection (`$where`, `$regex` DoS, dict-in-string).
- **File Uploads**: Allowlisted MIME types and extensions (`.pdf`, `.png`, `.jpg`, `.jpeg`, `.docx`, `.txt`), maximum file size limits, randomized storage filenames, and authenticated download endpoints (no public directory listing).
- **HTTP & API Hardening**: Strict CORS allowlist, DRF rate limiting (`AnonRateThrottle`, `UserRateThrottle`), secure headers (`X-Content-Type-Options`, `X-Frame-Options`, HSTS in production), and sanitized error responses (no stack traces in production).

## 4. Secrets & Audit Logging
- **Environment Variables**: All secrets (`SECRET_KEY`, `JWT_SECRET_KEY`, `MONGO_URI`, email credentials) loaded from environment variables; `.env` is gitignored.
- **Audit Logs**: All authentication events, role/account changes, department changes, status transitions, escalations, and report exports are recorded in `audit_logs`.
