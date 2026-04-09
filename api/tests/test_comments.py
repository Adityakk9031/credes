import pytest
from django.urls import reverse
from api.models import Task, Comment

@pytest.mark.django_db
def test_user_can_add_comment_to_own_task(auth_client_user, standard_user):
    task = Task.objects.create(title='Own Task', assigned_to=standard_user)
    url = reverse('task-add-comment', kwargs={'pk': task.id})
    data = {'text': 'Test comment'}
    response = auth_client_user.post(url, data)
    assert response.status_code == 201
    assert Comment.objects.count() == 1

@pytest.mark.django_db
def test_admin_can_view_any_comments(auth_client_admin, standard_user):
    task = Task.objects.create(title='User Task', assigned_to=standard_user)
    Comment.objects.create(task=task, author=standard_user, text='User comment')
    
    url = reverse('task-list-comments', kwargs={'pk': task.id})
    response = auth_client_admin.get(url)
    assert response.status_code == 200
    assert len(response.data) == 1
