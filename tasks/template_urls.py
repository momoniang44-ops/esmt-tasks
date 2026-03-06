from django.urls import path
from . import template_views

urlpatterns = [
    path('', template_views.dashboard, name='dashboard'),
    path('tasks/<int:pk>/update/', template_views.update_task_status, name='update_task'),
]