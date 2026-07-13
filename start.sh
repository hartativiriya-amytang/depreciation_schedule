#!/bin/bash
set -e  # stop kalau ada command yang gagal

echo "== Depreciation App: Starting =="

if [ -d "venv" ]; then
    source venv/bin/activate
fi

echo "-- Installing dependencies --"
pip install -r requirements.txt --quiet

echo "-- Menjalankan migrations --"
python manage.py migrate --noinput

echo "-- Mengumpulkan static files --"
python manage.py collectstatic --noinput

echo "-- Menjalankan server --"
# Development:
# python manage.py runserver 0.0.0.0:8000

# Production:
gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3

echo "== Server berhenti =="
