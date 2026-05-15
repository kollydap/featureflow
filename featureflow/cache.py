import logging
import threading
from typing import Optional

logger = logging.getLogger(__name__)

_lock = threading.RLock()
_cache: dict = {}


def load_all_flags():
    """Populate the local cache from the database. Called on app startup."""
    from featureflow.models import FeatureFlag

    try:
        flags = {f.key: f.to_dict() for f in FeatureFlag.objects.all()}
        with _lock:
            _cache.clear()
            _cache.update(flags)
        logger.info("FeatureFlow: loaded %d flags into local cache.", len(flags))
    except Exception:
        logger.exception("FeatureFlow: failed to load flags from DB.")


def get_flag(key: str) -> Optional[dict]:
    with _lock:
        return _cache.get(key)


def set_flag(data: dict):
    key = data.get("key")
    if not key:
        return
    with _lock:
        _cache[key] = data


def delete_flag(key: str):
    with _lock:
        _cache.pop(key, None)


def all_flags() -> list:
    with _lock:
        return list(_cache.values())
