# Modernization Roadmap

## 1. Target Full-Stack Architecture

The modernized Online Complaint and Feedback Management System (OCFS) separates concerns into a decoupled SPA frontend and a modular Django REST Framework (DRF) backend backed by MongoDB:

```text
online-complaint-system/
├── frontend/                  # React 19 + Vite + JavaScript (ES6+) + Tailwind CSS
│   ├── src/
│   │   ├── components/        # Reusable UI primitives (common, layout, forms, charts)
│   │   ├── features/          # Domain modules (auth, students, complaints, departments, notifications, reports, admin)
│   │   ├── hooks/             # Custom React hooks & TanStack Query hooks
│   │   ├── layouts/           # Public, Student, Admin, Superadmin layouts
│   │   ├── pages/             # Route-level pages
│   │   ├── routes/            # React Router + role-based route guards
│   │   ├── services/          # Axios API client & endpoint services
│   │   ├── stores/            # Minimal Zustand stores (auth/UI state)
│   │   ├── utils/             # Formatters, validators, helpers
│   │   └── constants/         # Statuses, roles, API constants
│   └── tests/                 # Vitest + React Testing Library + Playwright
├── backend/                   # Python 3.13 + Django + DRF + PyMongo
│   ├── apps/                  # Domain apps: users, complaints, departments, notifications, reports, audit
│   ├── config/                # Settings, URLs, WSGI/ASGI
│   ├── core/                  # MongoDB client, repositories, exceptions, permissions, logging, pagination
│   └── tests/                 # Unit, API integration, and security tests
├── docs/                      # Architecture, API, database, security, user guides
├── scripts/                   # Utility & seed scripts
└── docker-compose.yml         # Local/production multi-service orchestration
```

## 2. Ten-Stage Delivery Plan

| Stage | Branch | Focus |
| --- | --- | --- |
| 1 | `feature/stage-01-foundation` | Project audit, architecture docs, workspace & tooling setup |
| 2 | `feature/stage-02-mongodb-backend` | MongoDB connection, Pydantic schemas, repositories, indexes, logging |
| 3 | `feature/stage-03-authentication` | Registration, JWT auth & refresh rotation, RBAC, user management |
| 4 | `feature/stage-04-complaint-management` | Categories, tracking numbers, CRUD, attachments, controlled status lifecycle |
| 5 | `feature/stage-05-notifications-communication` | Conversations, internal notes, in-app & email notifications, anonymous/appeals/ratings |
| 6 | `feature/stage-06-react-foundation` | React router, design system, API client, auth UI, protected routes |
| 7 | `feature/stage-07-student-portal` | Public landing, student dashboard, submission wizard, tracking, chat, appeals |
| 8 | `feature/stage-08-administration-analytics` | Admin & Superadmin dashboards, assignment, escalation, analytics, CSV/PDF |
| 9 | `feature/stage-09-security-testing` | Unit/API/E2E tests, security hardening, query optimization, health checks |
| 10 | `feature/stage-10-production-readiness` | Full integration, Docker, MongoDB deployment config, full docs |
