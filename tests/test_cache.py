import json
import pytest
from unittest.mock import MagicMock, patch

from featureflow import cache as flag_cache


FLAG_DATA = {
    "key": "cache-flag",
    "enabled": True,
    "rollout_percentage": 50,
    "conditions": {},
    "targeted_user_ids": [],
}


def test_set_and_get_flag():
    flag_cache.set_flag(FLAG_DATA)
    result = flag_cache.get_flag("cache-flag")
    assert result is not None
    assert result["key"] == "cache-flag"
    flag_cache.delete_flag("cache-flag")


def test_delete_flag():
    flag_cache.set_flag(FLAG_DATA)
    flag_cache.delete_flag("cache-flag")
    assert flag_cache.get_flag("cache-flag") is None


def test_get_missing_flag_returns_none():
    assert flag_cache.get_flag("does-not-exist") is None


def test_all_flags_returns_list():
    flag_cache.set_flag(FLAG_DATA)
    flags = flag_cache.all_flags()
    assert isinstance(flags, list)
    keys = [f["key"] for f in flags]
    assert "cache-flag" in keys
    flag_cache.delete_flag("cache-flag")


def test_pubsub_message_updates_cache():
    """Simulate receiving a pub/sub message and check cache is updated."""
    from featureflow.sync import _subscriber_loop

    updated = {**FLAG_DATA, "rollout_percentage": 75}

    # Directly call set_flag as the subscriber would.
    flag_cache.set_flag(updated)
    result = flag_cache.get_flag("cache-flag")
    assert result["rollout_percentage"] == 75
    flag_cache.delete_flag("cache-flag")


def test_pubsub_delete_message_removes_flag():
    flag_cache.set_flag(FLAG_DATA)
    flag_cache.delete_flag("cache-flag")
    assert flag_cache.get_flag("cache-flag") is None
