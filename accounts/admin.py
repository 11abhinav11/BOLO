from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User, VendorProfile


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("BOLO Information", {
            "fields": ("role", "phone_number"),
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ("BOLO Information", {
            "fields": ("role", "phone_number"),
        }),
    )


admin.site.register(VendorProfile)