from django.urls import path
from . import views

urlpatterns = [
    # Profile
    path("malumot/", views.malumot, name="malumot"),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('profile/fanlar/', views.tanlangan_fanlar, name='tanlangan_fanlar'),
    
    # Guruhlar
    path('guruhlar/', views.guruhlar_list, name='guruhlar_list'),
    path('guruh/<int:guruh_id>/', views.guruh_detail, name='guruh_detail'),
    path('guruh/<int:guruh_id>/qoshilish/', views.guruh_qoshilish, name='guruh_qoshilish'),
    
    # Admin/Ustoz guruh boshqaruvi
    path('guruh/yaratish/', views.guruh_yaratish, name='guruh_yaratish'),
    path('guruh/<int:guruh_id>/tahrirlash/', views.guruh_tahrirlash, name='guruh_tahrirlash'),
    path('guruh/<int:guruh_id>/azolar/', views.guruh_azolarni_boshqarish, name='guruh_azolar'),
    
    # Vazifalar
    path('guruh/<int:guruh_id>/vazifa/yaratish/', views.vazifa_yaratish, name='vazifa_yaratish'),
    path('vazifa/<int:vazifa_id>/', views.vazifa_detail, name='vazifa_detail'),
    path('vazifa/<int:vazifa_id>/topshirish/', views.vazifa_topshirish, name='vazifa_topshirish'),
    path('vazifa/bajarish/<int:bajarish_id>/baholash/', views.vazifa_baholash, name='vazifa_baholash'),
]