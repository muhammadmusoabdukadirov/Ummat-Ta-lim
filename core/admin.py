# core/admin.py
from django.contrib import admin
from .models import Fan, Ustoz, Aloqa, FanSorov

@admin.register(FanSorov)
class FanSorovAdmin(admin.ModelAdmin):
    list_display = ('user', 'fan', 'tolov', 'status', 'yaratilgan')  # <--- shu yerda 'yaratilgan'
    list_filter = ('status', 'fan', 'tolov')
    search_fields = ('user__username', 'fan__nomi', 'message')

@admin.register(Fan)
class FanAdmin(admin.ModelAdmin):
    list_display = ['id', 'nomi']
    search_fields = ['nomi']

@admin.register(Ustoz)
class UstozAdmin(admin.ModelAdmin):
    list_display = ['ism', 'fan', 'daraja', 'tajriba_yil', 'aktiv']
    list_filter = ['fan', 'daraja', 'aktiv']
    search_fields = ['ism', 'tavsif']

@admin.register(Aloqa)
class AloqaAdmin(admin.ModelAdmin):
    list_display = ['ism', 'ustoz', 'telefon', 'sana']
    list_filter = ['sana']
    search_fields = ['ism', 'telefon']
    
