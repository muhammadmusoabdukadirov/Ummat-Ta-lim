from django.urls import path
from . import views

urlpatterns = [
    # Profile
    path("malumot/", views.malumot, name="malumot"),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    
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

    # Asosiy chat sahifasi
    path('', views.chat_home, name='home'),
    
    # Foydalanuvchi qidirish
    path('search/', views.search_users, name='search_users'),
    
    # Chat xonalari
    path('rooms/', views.my_chat_rooms, name='my_rooms'),
    path('room/<int:room_id>/', views.chat_room, name='room'),
    path('room/create/<int:user_id>/', views.create_or_get_room, name='create_room'),
    
    # Xabarlar
    path('send-message/', views.send_message, name='send_message'),
    path('get-messages/<int:room_id>/', views.get_messages, name='get_messages'),
    path('mark-read/<int:room_id>/', views.mark_messages_read, name='mark_read'),
    
    # Foydalanuvchi profili
    path('user/<int:user_id>/', views.user_profile, name='user_profile'),
    
    # Bloklash
    path('block/<int:user_id>/', views.block_user, name='block_user'),
    path('unblock/<int:user_id>/', views.unblock_user, name='unblock_user'),
    
    path('fan-sorovlari/', views.fan_sorovlari, name='fan_sorov_yuborish'),
    path('fan-sorovlari/<int:fan_id>/', views.fan_sorovlari, name='fan_sorovlari'),
    
    path('tolov-boshlash/', views.tolov_boshlash, name='tolov_boshlash'),
    # foydalanuvchilarni korish
    path('users/', views.users_list, name='users_list'),
    path('users/edit/<int:user_id>/', views.edit_user, name='edit_user'),
    path('users/delete/<int:user_id>/', views.delete_user, name='delete_user'),
]