from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class FarmConnectUserAdmin(UserAdmin):
    list_display = ["username", "role", "location", "is_verified"]
    list_filter = ["role", "is_verified"]
    fieldsets = UserAdmin.fieldsets + (
        ("FarmConnect", {"fields": ["role", "phone", "location", "is_verified"]}),
    )
