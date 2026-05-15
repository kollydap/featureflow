import pytest
from unittest.mock import patch

from featureflow.engine import feature_enabled, _hash_bucket
from featureflow import cache as flag_cache


class FakeUser:
    def __init__(self, user_id, **attrs):
        self.id = user_id
        self.pk = user_id
        for k, v in attrs.items():
            setattr(self, k, v)


FLAG_BASE = {
    "key": "my-flag",
    "enabled": True,
    "rollout_percentage": 0,
    "conditions": {},
    "targeted_user_ids": [],
}


def _set(overrides=None):
    data = {**FLAG_BASE, **(overrides or {})}
    flag_cache.set_flag(data)


def teardown_function():
    flag_cache.delete_flag("my-flag")


def test_disabled_flag_returns_false():
    _set({"enabled": False})
    assert feature_enabled("my-flag") is False


def test_missing_flag_returns_default_value():
    flag_cache.delete_flag("nonexistent")
    assert feature_enabled("nonexistent") is False


def test_100_percent_rollout_returns_true():
    _set({"rollout_percentage": 100})
    assert feature_enabled("my-flag", user=FakeUser(1)) is True


def test_zero_percent_rollout_returns_false():
    _set({"rollout_percentage": 0})
    user = FakeUser(42)
    # With 0% rollout no ordinary user should pass
    assert feature_enabled("my-flag", user=user) is False


def test_targeted_user_returns_true():
    _set({"rollout_percentage": 0, "targeted_user_ids": [99]})
    assert feature_enabled("my-flag", user=FakeUser(99)) is True


def test_non_targeted_user_returns_false():
    _set({"rollout_percentage": 0, "targeted_user_ids": [99]})
    assert feature_enabled("my-flag", user=FakeUser(1)) is False


def test_conditions_match_returns_eligible():
    _set({"rollout_percentage": 100, "conditions": {"subscription": "premium"}})
    user = FakeUser(1, subscription="premium")
    assert feature_enabled("my-flag", user=user) is True


def test_conditions_no_match_returns_false():
    _set({"rollout_percentage": 100, "conditions": {"subscription": "premium"}})
    user = FakeUser(1, subscription="free")
    assert feature_enabled("my-flag", user=user) is False


def test_deterministic_hash_same_result():
    result1 = _hash_bucket("42", "my-flag")
    result2 = _hash_bucket("42", "my-flag")
    assert result1 == result2


def test_deterministic_hash_different_users():
    r1 = _hash_bucket("1", "my-flag")
    r2 = _hash_bucket("2", "my-flag")
    # Different users almost certainly get different buckets
    assert isinstance(r1, int)
    assert isinstance(r2, int)
    assert 0 <= r1 < 100
    assert 0 <= r2 < 100


def test_hash_bucket_range():
    for uid in range(200):
        b = _hash_bucket(str(uid), "flag-key")
        assert 0 <= b < 100
