import pytest
from django.urls import reverse
from api.models import Task, User

@pytest.mark.django_db
def test_admin_can_create_task(auth_client_admin, standard_user):
    url = reverse('task-list')
    data = {
        'title': 'Test Task',
        'description': 'Test Description',
        'assigned_to': standard_user.id
    }
    response = auth_client_admin.post(url, data)
    assert response.status_code == 201
    assert Task.objects.count() == 1

@pytest.mark.django_db
def test_user_cannot_create_task(auth_client_user, standard_user):
    url = reverse('task-list')
    data = {
        'title': 'Test Task',
        'description': 'Test Description',
        'assigned_to': standard_user.id
    }
    response = auth_client_user.post(url, data)
    assert response.status_code == 403

@pytest.mark.django_db
def test_user_can_view_own_task(auth_client_user, standard_user):
    Task.objects.create(title='Own Task', assigned_to=standard_user)
    url = reverse('task-list')
    response = auth_client_user.get(url)
    assert response.status_code == 200
    assert len(response.data['results']) == 1

@pytest.mark.django_db
def test_user_cannot_view_others_task(auth_client_user, standard_user, admin_user):
    other_user = User.objects.create_user(email='other@example.com', password='password', full_name='Other')
    Task.objects.create(title='Other Task', assigned_to=other_user)
    
    url = reverse('task-list')
    response = auth_client_user.get(url)
    assert len(response.data['results']) == 0

@pytest.mark.django_db
def test_user_can_update_status(auth_client_user, standard_user):
    task = Task.objects.create(title='Own Task', assigned_to=standard_user, status='todo')
    url = reverse('task-status', kwargs={'pk': task.id})
    data = {'status': 'in_progress'}
    response = auth_client_user.patch(url, data)
    assert response.status_code == 200
    task.refresh_from_db()
    assert task.status == 'in_progress'
