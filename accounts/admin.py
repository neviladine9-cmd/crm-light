from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Role & Access", {"fields": ("role", "shop_zone")}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (None, {"fields": ("role", "shop_zone")}),
    )
    list_display = ("username", "email", "first_name", "last_name", "is_staff", "role", "shop_zone")
    list_filter = ("is_staff", "is_superuser", "is_active", "role", "shop_zone", "groups")
    search_fields = ("username", "email", "first_name", "last_name")

