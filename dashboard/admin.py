from django.contrib import admin
from django.utils.html import format_html
from .models import *

admin.site.register(FanSorov)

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
    
    
# chat uchun admin

@admin.register(ChatUser)
class ChatUserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'is_online', 'last_seen', 'get_avatar']
    list_filter = ['is_online', 'last_seen']
    search_fields = ['user__username', 'user__email']
    
    def username(self, obj):
        return obj.user.username
    
    def email(self, obj):
        return obj.user.email
    
    def get_avatar(self, obj):
        if obj.avatar:
            return format_html('<img src="{}" width="50" height="50" style="border-radius:50%"/>', obj.avatar.url)
        return format_html('<div style="width:50px;height:50px;border-radius:50%;background:#18bc9c;display:flex;align-items:center;justify-content:center;color:white;font-weight:bold">{}</div>', obj.user.username[0].upper())
    get_avatar.short_description = 'Rasm'

@admin.register(ChatRoom)
class ChatRoomAdmin(admin.ModelAdmin):
    list_display = ['id', 'room_type', 'get_participants', 'created_at', 'message_count']
    list_filter = ['room_type', 'created_at']
    search_fields = ['name', 'participants__user__username']
    filter_horizontal = ['participants']
    
    def get_participants(self, obj):
        return ", ".join([p.user.username for p in obj.participants.all()[:3]])
    get_participants.short_description = 'Ishtirokchilar'
    
    def message_count(self, obj):
        return obj.messages.count()
    message_count.short_description = 'Xabarlar soni'

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'short_text', 'sender', 'receiver', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['text', 'sender__user__username', 'receiver__user__username']
    date_hierarchy = 'created_at'
    
    def short_text(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    short_text.short_description = 'Xabar'

@admin.register(MessageAttachment)
class MessageAttachmentAdmin(admin.ModelAdmin):
    list_display = ['id', 'message', 'file_name', 'file_size', 'uploaded_at']
    list_filter = ['file_type', 'uploaded_at']

@admin.register(BlockedUser)
class BlockedUserAdmin(admin.ModelAdmin):
    list_display = ['blocker', 'blocked', 'created_at']
    list_filter = ['created_at']
    search_fields = ['blocker__user__username', 'blocked__user__username']

@admin.register(MessageStatus)
class MessageStatusAdmin(admin.ModelAdmin):
    list_display = ['message', 'user', 'is_delivered', 'is_read', 'delivered_at', 'read_at']
    list_filter = ['is_delivered', 'is_read']