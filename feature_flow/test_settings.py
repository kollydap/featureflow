from feature_flow.settings import *  # noqa
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Use SQLite for tests so no external services are required.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "test_db.sqlite3",
    }
}

FEATUREFLOW = {
    "REDIS_URL": "redis://localhost:6379",
    "ENV": "test",
    "CACHE_TTL": 300,
    "DEFAULT_VALUE": False,
}

# Suppress the startup cache-load attempt (tables don't exist yet during collection)
FEATUREFLOW_SKIP_STARTUP = True
