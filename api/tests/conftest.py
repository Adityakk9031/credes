import pytest
from rest_framework.test import APIClient
from api.models import User

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        email='admin@example.com',
        password='password123',
        full_name='Admin User'
    )

@pytest.fixture
def standard_user(db):
    return User.objects.create_user(
        email='user@example.com',
        password='password123',
        full_name='Standard User'
    )

@pytest.fixture
def auth_client_admin(api_client, admin_user):
    api_client.force_authenticate(user=admin_user)
    return api_client

@pytest.fixture
def auth_client_user(api_client, standard_user):
    api_client.force_authenticate(user=standard_user)
    return api_client
