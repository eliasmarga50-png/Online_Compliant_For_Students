# Online Complaint and Feedback Management System (OCFS)

A modernized university complaint and feedback management platform built with **React (Vite + Tailwind CSS)**, **Django REST Framework**, and **MongoDB**.

## Project Structure

- `frontend/` — React.js (ES6+), Vite, Tailwind CSS, React Router, TanStack Query, Axios, Recharts
- `backend/` — Python 3.13, Django, Django REST Framework, PyMongo + Pydantic
- `docs/` — Architecture audits, database migration plan, security requirements, and guides
- `scripts/` — Setup and utility scripts

## Quick Start

See [Development Setup Guide](docs/development-setup.md) for full local installation, environment variables, linting, and testing instructions.

### Backend
```bash
cd backend
pip install -r requirements-dev.txt
python manage.py check
python manage.py runserver
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```
