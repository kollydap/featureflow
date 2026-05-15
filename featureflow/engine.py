import hmac
import hashlib
import logging

from featureflow import cache as flag_cache
from featureflow.conf import featureflow_settings

logger = logging.getLogger(__name__)


def feature_enabled(key: str, user=None, tenant=None, context: dict = None) -> bool:
    flag = flag_cache.get_flag(key)

    if flag is None or not flag.get("enabled"):
        return featureflow_settings.DEFAULT_VALUE

    rollout = flag.get("rollout_percentage", 0)

    if user is not None:
        user_id = getattr(user, "id", None) or getattr(user, "pk", None)

        # Targeted users always get the feature, bypassing conditions and rollout.
        targeted = flag.get("targeted_user_ids") or []
        if user_id in targeted:
            return True

        # Conditions must match before rollout percentage is applied.
        conditions = flag.get("conditions") or {}
        if conditions and not _matches_conditions(user, conditions, context or {}):
            return False

        if rollout == 100:
            return True

        if user_id is not None:
            return _hash_bucket(str(user_id), key) < rollout

        return False

    # No user context — only a full rollout with no conditions qualifies.
    conditions = flag.get("conditions") or {}
    return rollout == 100 and not conditions


def _matches_conditions(user, conditions: dict, context: dict) -> bool:
    merged = {}
    for attr in dir(user):
        if not attr.startswith("_"):
            try:
                merged[attr] = getattr(user, attr)
            except Exception:
                pass
    merged.update(context)

    for attr, expected in conditions.items():
        actual = merged.get(attr)
        if isinstance(expected, list):
            if actual not in expected:
                return False
        else:
            if actual != expected:
                return False
    return True


def _hash_bucket(user_id: str, flag_key: str) -> int:
    digest = hmac.new(
        key=flag_key.encode(),
        msg=user_id.encode(),
        digestmod=hashlib.sha256,
    ).hexdigest()
    return int(digest, 16) % 100
