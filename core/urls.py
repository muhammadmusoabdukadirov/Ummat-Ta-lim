from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Asosiy sahifalar
    path('dashboard/', views.home, name='dashboard_home'),
    path('', views.fanlar_list, name='all_fans'),
    path('fan/<int:fan_id>/', views.ustozlar, name='ustozlar'),
    
    # Admin dashboard
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    # Fanlar boshqaruv
    path('admin-dashboard/fanlar/', views.fanlar_boshqaruv, name='fanlar_boshqaruv'),
    path('admin-dashboard/fanlar/delete/<int:fan_id>/', views.fan_ochirish, name='fan_ochirish'),
    path('admin-dashboard/fanlar/edit/<int:fan_id>/', views.fan_ozgartirish, name='fan_ozgartirish'),
    
    # Ustozlar boshqaruv
    path('admin-dashboard/ustozlar/', views.ustozlar_boshqaruv, name='ustozlar_boshqaruv'),
    path('admin-dashboard/ustozlar/delete/<int:ustoz_id>/', views.ustoz_ochirish, name='ustoz_ochirish'),
    path('admin-dashboard/ustozlar/edit/<int:ustoz_id>/', views.ustoz_ozgartirish, name='ustoz_ozgartirish'),  # O'ZGARTIRILDI!
    path('admin-dashboard/ustoz-qoshish/', views.ustoz_qoshish, name='ustoz_qoshish'),

    # Aloqalar
    path('aloqalar/', views.aloqalar, name='aloqalar'),
    path('aloqa-ochirish/<int:aloqa_id>/', views.aloqa_ochirish, name='aloqa_ochirish'),

    # Logout
    path('logout/', views.user_logout, name='logout'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]