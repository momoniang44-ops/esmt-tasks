from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'role', 'is_staff']
    fieldsets = UserAdmin.fieldsets + (
        ('Profil ESMT', {'fields': ('role', 'avatar', 'bio')}),
    )

admin.site.register(CustomUser, CustomUserAdmin)