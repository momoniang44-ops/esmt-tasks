from django.urls import path
from . import template_views

urlpatterns = [
    path('', template_views.project_list, name='project_list'),
    path('create/', template_views.project_create, name='project_create'),
    path('<int:pk>/', template_views.project_detail, name='project_detail'),
    path('<int:pk>/delete/', template_views.project_delete, name='project_delete'),
    path('<int:pk>/add_task/', template_views.add_task, name='add_task'),
]