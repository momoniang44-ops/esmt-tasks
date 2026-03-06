from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model

User = get_user_model()

def login_view(request):
    if request.method == 'POST':
        user = authenticate(request,
            username=request.POST['username'],
            password=request.POST['password'])
        if user:
            login(request, user)
            return redirect('/projects/')
        messages.error(request, 'Identifiants incorrects')
    return render(request, 'users/login.html')

def register_view(request):
    if request.method == 'POST':
        p1 = request.POST['password1']
        p2 = request.POST['password2']
        if p1 != p2:
            messages.error(request, 'Les mots de passe ne correspondent pas')
            return render(request, 'users/register.html')
        if User.objects.filter(username=request.POST['username']).exists():
            messages.error(request, "Ce nom d'utilisateur existe déjà")
            return render(request, 'users/register.html')
        user = User.objects.create_user(
            username=request.POST['username'],
            email=request.POST['email'],
            password=p1,
            role=request.POST.get('role', 'etudiant')
        )
        login(request, user)
        messages.success(request, 'Compte créé avec succès !')
        return redirect('/projects/')
    return render(request, 'users/register.html')

@login_required
def profile_view(request):
    if request.method == 'POST':
        user = request.user
        user.email = request.POST.get('email', user.email)
        user.bio = request.POST.get('bio', user.bio)
        if 'avatar' in request.FILES:
            user.avatar = request.FILES['avatar']
        if request.POST.get('new_password'):
            user.set_password(request.POST['new_password'])
        user.save()
        messages.success(request, 'Profil mis à jour !')
    return render(request, 'users/profile.html')

def logout_view(request):
    logout(request)
    return redirect('/users/login/')