import pytest
from django.contrib.auth import get_user_model
from projects.models import Project
from tasks.models import Task
from tasks.utils import calculate_prime
from datetime import date, timedelta

User = get_user_model()

@pytest.fixture
def prof(db):
    return User.objects.create_user(username='prof1', password='test123', role='professeur')

@pytest.fixture
def student(db):
    return User.objects.create_user(username='etu1', password='test123', role='etudiant')

@pytest.fixture
def project(prof):
    p = Project.objects.create(title='Projet Test', creator=prof)
    p.members.add(prof)
    return p

@pytest.mark.django_db
def test_user_roles(prof, student):
    assert prof.role == 'professeur'
    assert student.role == 'etudiant'

@pytest.mark.django_db
def test_prime_100k(prof, project):
    for i in range(10):
        Task.objects.create(
            title=f'Tâche {i}',
            deadline=date.today() + timedelta(days=7),
            status='done', project=project,
            assigned_to=prof, completed_on_time=True
        )
    assert calculate_prime(prof) == 100000

@pytest.mark.django_db
def test_prime_30k(prof, project):
    for i in range(9):
        Task.objects.create(
            title=f'Tâche {i}',
            deadline=date.today() + timedelta(days=7),
            status='done', project=project,
            assigned_to=prof, completed_on_time=True
        )
    Task.objects.create(
        title='Tâche retard',
        deadline=date.today() - timedelta(days=1),
        status='done', project=project,
        assigned_to=prof, completed_on_time=False
    )
    assert calculate_prime(prof) == 30000

@pytest.mark.django_db
def test_no_prime_for_student(student, project):
    for i in range(10):
        Task.objects.create(
            title=f'Tâche {i}',
            deadline=date.today() + timedelta(days=7),
            status='done', project=project,
            assigned_to=student, completed_on_time=True
        )
    assert calculate_prime(student) == 0

@pytest.mark.django_db
def test_no_prime_below_threshold(prof, project):
    for i in range(8):
        Task.objects.create(
            title=f'OK {i}',
            deadline=date.today() + timedelta(days=7),
            status='done', project=project,
            assigned_to=prof, completed_on_time=True
        )
    for i in range(2):
        Task.objects.create(
            title=f'Late {i}',
            deadline=date.today() - timedelta(days=1),
            status='done', project=project,
            assigned_to=prof, completed_on_time=False
        )
    assert calculate_prime(prof) == 0