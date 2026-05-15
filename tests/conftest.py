import pytest
from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(username="testuser", password="pass")


@pytest.fixture
def api_client(user):
    token, _ = Token.objects.get_or_create(user=user)
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
    return client


@pytest.fixture
def flag(db, user):
    from featureflow.models import FeatureFlag

    return FeatureFlag.objects.create(
        key="test-flag",
        name="Test Flag",
        enabled=True,
        rollout_percentage=100,
        environment="production",
        created_by=user,
    )
