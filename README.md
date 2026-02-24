# Photo Converter Web Site

This project contains a frontend and backend for photo conversion.

## Features

- Convert `jpg/jpeg` to `.img` by changing only the extension (binary content is preserved).
- Convert `heic/heif` to `.png` using real image conversion.
- File size limit: `20MB`.
- Basic IP-based rate limiting on backend.

## Project Structure

- `frontend/`: Next.js UI
- `backend/`: FastAPI API
- `run-local.ps1`: Starts frontend and backend in one command

## Requirements

- Python 3.12+ (or compatible)
- Node.js 20+ and npm

## Backend Setup

```powershell
cd backend
py -m pip install -r requirements.txt
py -m uvicorn app.main:app --reload --port 8000
```

## Frontend Setup

```powershell
cd frontend
npm install
$env:NEXT_PUBLIC_API_BASE_URL="http://localhost:8000"
npm run dev
```

## One-command local start (PowerShell)

```powershell
.\run-local.ps1
```

## API Endpoints

- `POST /api/convert/jpg-to-img`
  - Form field: `file`
  - Accepts: `.jpg`, `.jpeg`
  - Response: attachment with `.img` filename

- `POST /api/convert/heic-to-png`
  - Form field: `file`
  - Accepts: `.heic`, `.heif`
  - Response: attachment with `.png` filename

## Tests

Backend:

```powershell
cd backend
py -m pytest tests -q
```

Frontend:

```powershell
cd frontend
npm test -- --runInBand
```
