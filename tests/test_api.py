import pytest
from django.urls import reverse
from featureflow.models import FeatureFlag, FlagAuditLog


@pytest.mark.django_db
class TestFlagCRUD:
    def test_create_flag(self, api_client):
        url = "/api/flags/"
        payload = {
            "key": "new-flag",
            "name": "New Flag",
            "description": "A test flag",
            "enabled": False,
            "rollout_percentage": 0,
            "conditions": {},
            "targeted_user_ids": [],
            "environment": "development",
        }
        resp = api_client.post(url, payload, format="json")
        assert resp.status_code == 201
        assert resp.data["key"] == "new-flag"

    def test_list_flags(self, api_client, flag):
        resp = api_client.get("/api/flags/")
        assert resp.status_code == 200
        assert any(f["key"] == flag.key for f in resp.data)

    def test_list_flags_filter_by_environment(self, api_client, flag):
        resp = api_client.get("/api/flags/?environment=production")
        assert resp.status_code == 200
        for f in resp.data:
            assert f["environment"] == "production"

    def test_retrieve_flag(self, api_client, flag):
        resp = api_client.get(f"/api/flags/{flag.key}/")
        assert resp.status_code == 200
        assert resp.data["key"] == flag.key

    def test_retrieve_nonexistent_flag_returns_404(self, api_client):
        resp = api_client.get("/api/flags/ghost-flag/")
        assert resp.status_code == 404

    def test_update_flag(self, api_client, flag):
        resp = api_client.patch(
            f"/api/flags/{flag.key}/",
            {"rollout_percentage": 50},
            format="json",
        )
        assert resp.status_code == 200
        assert resp.data["rollout_percentage"] == 50

    def test_delete_flag(self, api_client, flag):
        resp = api_client.delete(f"/api/flags/{flag.key}/")
        assert resp.status_code == 204
        assert not FeatureFlag.objects.filter(key=flag.key).exists()

    def test_enable_action(self, api_client, flag):
        flag.enabled = False
        flag.rollout_percentage = 0
        flag.save()
        resp = api_client.post(f"/api/flags/{flag.key}/enable/")
        assert resp.status_code == 200
        flag.refresh_from_db()
        assert flag.enabled is True
        assert flag.rollout_percentage == 100

    def test_disable_action(self, api_client, flag):
        resp = api_client.post(f"/api/flags/{flag.key}/disable/")
        assert resp.status_code == 200
        flag.refresh_from_db()
        assert flag.enabled is False

    def test_unauthenticated_request_returns_401(self):
        from rest_framework.test import APIClient

        client = APIClient()
        resp = client.get("/api/flags/")
        assert resp.status_code == 401

    def test_audit_log_created_on_update(self, api_client, flag):
        api_client.patch(
            f"/api/flags/{flag.key}/",
            {"rollout_percentage": 25},
            format="json",
        )
        assert FlagAuditLog.objects.filter(flag=flag).exists()

    def test_audit_endpoint(self, api_client, flag):
        # Trigger a change to produce an audit entry.
        api_client.patch(
            f"/api/flags/{flag.key}/",
            {"rollout_percentage": 10},
            format="json",
        )
        resp = api_client.get(f"/api/flags/{flag.key}/audit/")
        assert resp.status_code == 200
        assert len(resp.data) >= 1
