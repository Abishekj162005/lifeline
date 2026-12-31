import os
from pathlib import Path
import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent

# Load local settings from .env (this file is never uploaded to GitHub)
env_file = BASE_DIR / ".env"
if env_file.exists():
    for line in env_file.read_text(encoding="utf-8-sig").splitlines():
        key, sep, value = line.partition("=")
        if sep:
            os.environ.setdefault(key.strip(), value.strip().strip('"'))
DEBUG = os.getenv("DEBUG", "1") == "1"
SECRET_KEY = os.getenv("SECRET_KEY") or ("local-dev-only-key" if DEBUG else None)
ALLOWED_HOSTS = ["localhost", "127.0.0.1", ".vercel.app"]
INSTALLED_APPS = ["django.contrib." + a for a in ("admin", "auth", "contenttypes", "sessions", "messages", "staticfiles")] + ["core"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates", "DIRS": [BASE_DIR / "templates"], "APP_DIRS": True,
    "OPTIONS": {"context_processors": ["django.template.context_processors.request", "django.contrib.auth.context_processors.auth", "django.contrib.messages.context_processors.messages"]}}]
# SQLite locally; set DATABASE_URL to use Supabase
DATABASES = {"default": dj_database_url.config(default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}")}
AUTH_USER_MODEL = "core.User"
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "dashboard"
LOGOUT_REDIRECT_URL = "home"
STATIC_URL = "static/"
TIME_ZONE = "Asia/Kolkata"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"  # map tiles need a referrer

WSGI_APPLICATION = "config.wsgi.application"
STATIC_ROOT = BASE_DIR / "staticfiles"
DEBUG = os.getenv("DEBUG", "0" if os.getenv("VERCEL") else "1") == "1"
SECRET_KEY = os.getenv("SECRET_KEY") or ("local-dev-only-key" if DEBUG else None)
DEMO = os.getenv("DEMO", "1") == "1"  # one-click demo logins
if "postgresql" in DATABASES["default"]["ENGINE"]:  # Supabase transaction pooler
    DATABASES["default"].setdefault("OPTIONS", {})["prepare_threshold"] = None
    DATABASES["default"]["DISABLE_SERVER_SIDE_CURSORS"] = True
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True
STATICFILES_DIRS = [BASE_DIR / "static"]
DATABASES["default"]["CONN_MAX_AGE"] = 60  # reuse connections between requests
DATABASES["default"]["CONN_HEALTH_CHECKS"] = True
