import pytest
from django.urls import reverse

@pytest.mark.django_db
def test_user_registration(api_client):
    url = reverse('register')
    data = {
        'email': 'new@example.com',
        'password': 'password123',
        'full_name': 'New User'
    }
    response = api_client.post(url, data)
    assert response.status_code == 201
    assert response.data['email'] == 'new@example.com'

@pytest.mark.django_db
def test_user_login(api_client, standard_user):
    url = reverse('token_obtain_pair')
    data = {
        'email': standard_user.email,
        'password': 'password123'
    }
    response = api_client.post(url, data)
    assert response.status_code == 200
    assert 'access' in response.data
    assert 'refresh' in response.data

@pytest.mark.django_db
def test_inactive_user_login(api_client, standard_user):
    standard_user.is_active = False
    standard_user.save()
    
    url = reverse('token_obtain_pair')
    data = {
        'email': standard_user.email,
        'password': 'password123'
    }
    response = api_client.post(url, data)
    # SimpleJWT (BaseAuthentication) should fail if is_active is false
    assert response.status_code == 401
