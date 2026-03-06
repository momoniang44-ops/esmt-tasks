from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from .models import Project
from tasks.models import Task

User = get_user_model()

@login_required
def project_list(request):
    projects = (Project.objects.filter(creator=request.user) |
                Project.objects.filter(members=request.user)).distinct()
    return render(request, 'projects/list.html', {'projects': projects})

@login_required
def project_create(request):
    if request.method == 'POST':
        project = Project.objects.create(
            title=request.POST['title'],
            description=request.POST.get('description', ''),
            creator=request.user
        )
        project.members.add(request.user)
        messages.success(request, 'Projet créé !')
        return redirect(f'/projects/{project.id}/')
    return render(request, 'projects/create.html')

@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    tasks = Task.objects.filter(project=project)
    return render(request, 'projects/detail.html', {'project': project, 'tasks': tasks})

@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk, creator=request.user)
    project.delete()
    messages.success(request, 'Projet supprimé.')
    return redirect('/projects/')

@login_required
def add_task(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.creator != request.user:
        messages.error(request, 'Permission refusée.')
        return redirect(f'/projects/{pk}/')
    if request.method == 'POST':
        assigned_id = request.POST.get('assigned_to')
        assigned = None
        if assigned_id:
            assigned = get_object_or_404(User, id=assigned_id)
            if request.user.role == 'etudiant' and assigned.role == 'professeur':
                messages.error(request, 'Un étudiant ne peut pas assigner un professeur.')
                return redirect(f'/projects/{pk}/')
        Task.objects.create(
            title=request.POST['title'],
            description=request.POST.get('description', ''),
            deadline=request.POST['deadline'],
            project=project,
            assigned_to=assigned
        )
        messages.success(request, 'Tâche ajoutée !')
    return redirect(f'/projects/{pk}/')