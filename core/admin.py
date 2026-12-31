from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class LifeLineUserAdmin(UserAdmin):
    list_display = ("username", "role", "city")
    fieldsets = UserAdmin.fieldsets + (("LifeLine", {"fields": ("role", "blood_group", "city")}),)

from .models import Camp
admin.site.register(Camp)
