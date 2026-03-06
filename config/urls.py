from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    # API
    path('api/users/', include('users.urls')),
    path('api/projects/', include('projects.urls')),
    path('api/tasks/', include('tasks.urls')),
    # Templates
    path('users/', include('users.template_urls')),
    path('projects/', include('projects.template_urls')),
    path('', include('tasks.template_urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)