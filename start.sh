#!/bin/bash
set -e

# Start FastAPI (serves both API and static frontend from frontend/)
cd backend
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
