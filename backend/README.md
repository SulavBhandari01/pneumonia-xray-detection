# Pneumonia Django Backend

- Custom user with roles (Doctor, Patient) and approval flow.
- Admin (default credentials) can approve/reject and assign roles.
- Admin dashboard page to upload X-ray and run pneumonia detection.
- Patients can view reports and download PDFs.

## Quick start

1. Ensure you have Python 3.10+ and virtualenv.
2. From `backend/`, install requirements and run dev server:

```
./run.sh
```

The script runs migrations, creates a default admin if none exists, and serves at `http://127.0.0.1:8000`.

## Default admin

- Username: `admin`
- Email: `admin@example.com`
- Password: `admin123`

Override via environment variables in `.env` or your shell:

```
DEFAULT_ADMIN_USERNAME=...
DEFAULT_ADMIN_EMAIL=...
DEFAULT_ADMIN_PASSWORD=...
```

## Model file

The Keras `.h5` model path defaults to `../model/pneumonia_cnn_model.h5`. Override via `MODEL_PATH` env var if needed.

## Routes

- `/accounts/register` — user registration (pending approval)
- `/accounts/login` — login (only approved users)
- `/admin/` — Django admin for managing users (approve/reject/assign roles)
- `/admin-dashboard/` — image upload + inference (admin/staff only)
- `/reports/` — list reports (patients see their own; doctors/admin see all)
- `/reports/<id>/` — report detail
- `/reports/<id>/pdf/` — PDF download

## Notes

- PDF generation uses ReportLab.
- Image preprocessing infers input size from the model; default 224x224.
- For Apple Silicon, `tensorflow-macos` is declared in requirements.

## Database

Local and Docker runs use SQLite at `backend/db.sqlite3`. No external database
service is required. Run `python manage.py migrate` before starting the server.
