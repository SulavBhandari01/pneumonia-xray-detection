#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

# Create media/static dirs if missing
mkdir -p media static

export DJANGO_SETTINGS_MODULE=pneumonia_backend.settings

python3 -m pip install -r requirements.txt

python3 manage.py migrate --noinput
python3 manage.py init_admin || true

echo "Starting Django dev server on http://127.0.0.1:8000" 
python3 manage.py runserver 0.0.0.0:8000

