from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Local demo project only; not meant for deployment.
SECRET_KEY = "demo-only-not-a-secret"
DEBUG = True

INSTALLED_APPS = ["signals_demo"]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
USE_TZ = True

ROOT_URLCONF = "accuknox_project.urls"
