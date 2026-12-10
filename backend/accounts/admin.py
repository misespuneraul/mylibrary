from django.contrib import admin
from accounts.models import User
from django.contrib.auth.admin import UserAdmin

class LibraryUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + \
        (("Library role", {"fields": ("keycloak_sub", "role")}),)
    list_display = ("username", "email", "role", "keycloak_sub", "is_staff", "date_joined")
    list_filter = ("role", "is_staff", "is_active")
    search_fields = ("username", "email", "keycloak_sub")

# Register your models here.
admin.site.register(User, LibraryUserAdmin)