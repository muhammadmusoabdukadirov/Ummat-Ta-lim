# dashboard/admin.py
from django.contrib import admin
from .models import Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'bio')  # admin panelda qaysi maydonlar ko‘rinadi
    search_fields = ('user__username', 'user__email')  # qidirish