from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Task
from projects.models import Project
from .utils import calculate_prime

@login_required
def dashboard(request):
    user = request.user
    tasks = Task.objects.filter(
        Q(assigned_to=user) | Q(project__creator=user)
    ).distinct()

    status_filter = request.GET.get('status')
    project_filter = request.GET.get('project')
    if status_filter:
        tasks = tasks.filter(status=status_filter)
    if project_filter:
        tasks = tasks.filter(project_id=project_filter)

    projects = (Project.objects.filter(creator=user) |
                Project.objects.filter(members=user)).distinct()

    all_tasks = Task.objects.filter(assigned_to=user)
    total = all_tasks.count()
    done_on_time = all_tasks.filter(status='done', completed_on_time=True).count()
    ratio = round((done_on_time / total * 100) if total > 0 else 0, 1)

    stats = {
        'total': total,
        'done_on_time': done_on_time,
        'ratio': ratio,
        'prime': calculate_prime(user)
    }

    context = {
        'tasks': tasks,
        'projects': projects,
        'stats': stats,
        'tasks_in_progress': tasks.filter(status='in_progress').count(),
        'tasks_done': tasks.filter(status='done').count(),
    }
    return render(request, 'tasks/dashboard.html', context)

@login_required
def update_task_status(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.method == 'POST':
        if task.assigned_to == request.user or task.project.creator == request.user:
            task.status = request.POST.get('status')
            task.save()
        else:
            messages.error(request, 'Permission refusée.')
    return redirect(request.META.get('HTTP_REFERER', '/'))