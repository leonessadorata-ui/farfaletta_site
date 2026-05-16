from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'is_staff')
    list_filter = ('role', 'is_staff')

    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительные поля', {
            'fields': ('role', 'photo', 'date_birth'),
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Дополнительные поля', {
            'fields': ('role', 'photo', 'date_birth'),
        }),
    )


admin.site.register(User, CustomUserAdmin)