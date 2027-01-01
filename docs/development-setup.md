# Development Setup Guide

## Prerequisites
- **Python**: 3.13+
- **Node.js**: 20+ (LTS) and npm 10+
- **MongoDB**: Local MongoDB 7+ or Docker Desktop

## 1. Environment Variables
Copy the example templates before running services:
- `.env.example` -> `.env`
- `backend/.env.example` -> `backend/.env`
- `frontend/.env.example` -> `frontend/.env`

## 2. Backend Setup
```bash
cd backend
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python manage.py check
pytest
```

### Backend Linting & Formatting
```bash
cd backend
ruff check .
ruff format --check .
```

## 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Frontend Linting, Formatting & Tests
```bash
cd frontend
npm run lint
npm run format:check
npm test
npm run build
```
