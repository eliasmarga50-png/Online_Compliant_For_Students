# Functional Migration Requirements

## 1. Preserved Existing Capabilities
- User registration, authentication, and role-based access (`STUDENT`, `ADMIN`, `SUPERADMIN`).
- Student and administrative dashboards with summary statistics.
- Complaint submission, listing, detail view, history, and administrative responses.
- In-app notifications triggered on complaint updates/responses.
- Reporting, daily trend analytics, and CSV/PDF exports.

## 2. New & Modernized Functional Requirements

### 2.1 Student Portal
- University registration (student ID, department, academic year, email) and password recovery.
- Complaint submission with category, department (auto-routed or selected), priority, description, optional anonymity flag, and supporting evidence uploads.
- Unique tracking numbers (e.g., `OCFS-YYYY-XXXXXX`).
- Real-time status tracking, conversation thread with administrators, notifications, reopening of eligible complaints, appeals, and post-resolution satisfaction ratings.

### 2.2 Department Administrator Portal
- Department-scoped complaint queue with search, filtering, priority management, and SLA deadline monitoring.
- Staff assignment, controlled status transitions with required audit reasons, escalation, information requests, and **private internal notes** (strictly hidden from students).
- Departmental analytics and CSV/PDF export.

### 2.3 Superadministrator Portal
- Full user, department, role, and complaint category management.
- Account activation/suspension and administrative account provisioning.
- System-wide SLA & notification settings, university-wide analytics, and immutable audit log viewer.

### 2.4 Controlled Complaint Status Lifecycle
Valid states:
`SUBMITTED` -> `UNDER_REVIEW` -> `ASSIGNED` -> `IN_PROGRESS` -> `AWAITING_STUDENT` -> `RESOLVED` -> `CLOSED`
Additional controlled transitions: `REJECTED`, `ESCALATED`, `REOPENED`.
Every status transition records the actor, timestamp, previous state, new state, and reason.
