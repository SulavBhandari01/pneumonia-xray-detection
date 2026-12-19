from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ('username', 'email', 'role', 'status', 'is_staff', 'is_superuser')
    list_filter = ('role', 'status', 'is_staff', 'is_superuser')
    fieldsets = DjangoUserAdmin.fieldsets + (
        ('Role and Approval', {'fields': ('role', 'status')}),
    )
    actions = ['mark_approved', 'mark_rejected']

    @admin.action(description='Mark selected users as APPROVED')
    def mark_approved(self, request, queryset):
        queryset.update(status=User.Status.APPROVED)

    @admin.action(description='Mark selected users as REJECTED')
    def mark_rejected(self, request, queryset):
        queryset.update(status=User.Status.REJECTED)

