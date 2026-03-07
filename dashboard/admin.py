from django.contrib import admin
from .models import Profile, Guruh, GuruhAzosi, UygaVazifa, VazifaBajarish


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone']
    search_fields = ['user__username']

@admin.register(Guruh)
class GuruhAdmin(admin.ModelAdmin):
    list_display = ['nomi', 'fan', 'ustoz', 'aktiv']

@admin.register(GuruhAzosi)
class GuruhAzosiAdmin(admin.ModelAdmin):
    list_display = ['user', 'guruh', 'holat']

@admin.register(UygaVazifa)
class UygaVazifaAdmin(admin.ModelAdmin):
    list_display = ['sarlavha', 'guruh', 'muddat']

@admin.register(VazifaBajarish)
class VazifaBajarishAdmin(admin.ModelAdmin):
    list_display = ['user', 'vazifa', 'holat']