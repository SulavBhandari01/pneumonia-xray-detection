import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

def _resolve_model_path() -> str:
    # Allow override via env
    env_path = os.getenv('MODEL_PATH')
    if env_path:
        return env_path

    # Try common locations both locally and inside the Docker container
    candidates = [
        BASE_DIR.parent / 'model' / 'pneumonia_cnn_model.h5',
        BASE_DIR / 'model' / 'pneumonia_cnn_model.h5',
        BASE_DIR.parent / 'Model' / 'pneumonia_cnn_model.h5',  # repo root /Model
        BASE_DIR / 'Model' / 'pneumonia_cnn_model.h5',         # inside backend directory
        Path('/app/Model/pneumonia_cnn_model.h5'),             # container mount
    ]
    for p in candidates:
        if p.exists():
            return str(p.resolve())

    # Fall back to the repo-root pattern so errors point to an expected location
    return str((BASE_DIR.parent / 'model' / 'pneumonia_cnn_model.h5').resolve())


SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', 'dev-secret-key-change-me')
DEBUG = os.getenv('DJANGO_DEBUG', '1') == '1'
ALLOWED_HOSTS = os.getenv('DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

INSTALLED_APPS = [
    'corsheaders',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'accounts',
    'predictions',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'pneumonia_backend.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'pneumonia_backend.wsgi.application'
ASGI_APPLICATION = 'pneumonia_backend.asgi.application'

def _database_settings():
    engine = os.getenv('DB_ENGINE', 'sqlite').lower()
    if engine == 'mysql':
        return {
            'default': {
                'ENGINE': 'django.db.backends.mysql',
                'NAME': os.getenv('DB_NAME', 'pneumonia'),
                'USER': os.getenv('DB_USER', 'root'),
                'PASSWORD': os.getenv('DB_PASSWORD', ''),
                'HOST': os.getenv('DB_HOST', '127.0.0.1'),
                'PORT': os.getenv('DB_PORT', '3306'),
                'OPTIONS': {
                    'charset': 'utf8mb4',
                },
            }
        }
    # Default to SQLite for local/dev
    return {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }


DATABASES = _database_settings()

AUTH_USER_MODEL = 'accounts.User'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static'] if (BASE_DIR / 'static').exists() else []

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Model file path
MODEL_PATH = _resolve_model_path()

# Optional class labels for multi-class models (comma-separated)
# Default order assumes [Normal, Pneumonia, Tuberculosis]
CLASS_LABELS = [s.strip() for s in os.getenv('CLASS_LABELS', 'Normal,Pneumonia,Tuberculosis').split(',') if s.strip()]

# Branding for PDF reports
CLINIC_NAME = os.getenv('CLINIC_NAME', 'Detection Clinic')
CLINIC_WEBSITE = os.getenv('CLINIC_WEBSITE', 'example.com')
CLINIC_LOGO_PATH = os.getenv('CLINIC_LOGO_PATH', '')
MODEL_VERSION = os.getenv('MODEL_VERSION', '')
# Email backend (console for dev; change in production)
EMAIL_BACKEND = os.getenv('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')

# Default admin credentials (for bootstrapping)
DEFAULT_ADMIN_USERNAME = os.getenv('DEFAULT_ADMIN_USERNAME', 'admin')
DEFAULT_ADMIN_EMAIL = os.getenv('DEFAULT_ADMIN_EMAIL', 'admin@example.com')
DEFAULT_ADMIN_PASSWORD = os.getenv('DEFAULT_ADMIN_PASSWORD', 'admin123')

# CORS/CSRF for frontend dev at :3000
CORS_ALLOWED_ORIGINS = [
    'http://localhost:3000',
    'http://127.0.0.1:3000',
]
CORS_ALLOW_CREDENTIALS = True

CSRF_TRUSTED_ORIGINS = [
    'http://localhost:3000',
    'http://127.0.0.1:3000',
]

# Inference guardrails (tune here if valid X-rays are rejected)
DETECTION_MIN_CONFIDENCE = float(os.getenv('DETECTION_MIN_CONFIDENCE', '0.95'))
# Minimum width/height in pixels
XRAY_MIN_DIM = int(os.getenv('XRAY_MIN_DIM', '320'))
# Accept portrait-ish but more forgiving aspect ratios
XRAY_MIN_ASPECT = float(os.getenv('XRAY_MIN_ASPECT', '0.95'))
XRAY_MAX_ASPECT = float(os.getenv('XRAY_MAX_ASPECT', '1.90'))

# Local X-ray gate model (optional). If path is set and model loads, we gate uploads before the disease CNN.
XRAY_GATE_MODEL_PATH = os.getenv('XRAY_GATE_MODEL_PATH', '')
XRAY_GATE_THRESHOLD = float(os.getenv('XRAY_GATE_THRESHOLD', '0.5'))
XRAY_GATE_ENABLED = os.getenv('XRAY_GATE_ENABLED', '1') == '1'
