# dashboard/models.py
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from core.models import Fan  # MUHIM: Fan modelini core app dan import qilamiz
from django.utils import timezone

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(max_length=500, blank=True, default='')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, default='')
    address = models.CharField(max_length=200, blank=True, default='')
    telegram = models.URLField(blank=True, default='')
    website = models.URLField(blank=True, default='')
    birth_date = models.DateField(null=True, blank=True)

    points = models.IntegerField(default=0, verbose_name="Ballar")
    total_points = models.IntegerField(default=0, verbose_name="Umumiy ballar")
    level = models.IntegerField(default=1, verbose_name="Daraja")
    nickname = models.CharField(max_length=100, blank=True, null=True, verbose_name="Taxallus")
    
    # Foydalanuvchi tanlagan fanlar - MUHIM: Fan modeli core app dan
    tanlangan_fanlar = models.ManyToManyField(
        'core.Fan',  # String formatida yozish ham mumkin
        blank=True, 
        related_name='foydalanuvchilar'
    )

    class Meta:
        verbose_name = 'Profil'
        verbose_name_plural = 'Profillar'

    def __str__(self):
        return f"{self.user.username} profili"


class Guruh(models.Model):
    """O'quv guruhlari"""
    DARAJALAR = [
        ('boshlangich', 'Boshlang\'ich'),
        ('orta', 'O\'rta'),
        ('yuqori', 'Yuqori'),
        ('advanced', 'Advanced'),
    ]
    
    nomi = models.CharField(max_length=200)
    fan = models.ForeignKey(
        'core.Fan',  # MUHIM: core.Fan
        on_delete=models.CASCADE, 
        related_name='guruhlar'
    )
    ustoz = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='ustozlik_guruhlari', 
        limit_choices_to={'is_staff': True}
    )
    daraja = models.CharField(max_length=20, choices=DARAJALAR, default='orta')
    tavsif = models.TextField(blank=True)
    rasm = models.ImageField(upload_to='guruhlar/', blank=True, null=True)
    
    # Guruhga yozilgan o'quvchilar
    aazolari = models.ManyToManyField(
        User, 
        through='GuruhAzosi', 
        related_name='guruhlari'
    )
    
    max_azalar = models.PositiveIntegerField(default=30)
    aktiv = models.BooleanField(default=True)
    yaratilgan_sana = models.DateTimeField(auto_now_add=True)
    yangilangan_sana = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Guruh'
        verbose_name_plural = 'Guruhlar'
        ordering = ['-yaratilgan_sana']
    
    def __str__(self):
        return f"{self.nomi} ({self.fan.nomi})"
    
    def get_azalar_soni(self):
        return self.aazolari.count()
    
    def get_bosh_joylar(self):
        return self.max_azalar - self.get_azalar_soni()


class GuruhAzosi(models.Model):
    """Guruh a'zoligi (many-to-many orqali)"""
    HOLATLAR = [
        ('kutilmoqda', 'Kutilmoqda'),
        ('qabul_qilingan', 'Qabul qilingan'),
        ('rad_etilgan', 'Rad etilgan'),
        ('bloklangan', 'Bloklangan'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='guruh_azoliklari')
    guruh = models.ForeignKey(Guruh, on_delete=models.CASCADE, related_name='azoliklar')
    holat = models.CharField(max_length=20, choices=HOLATLAR, default='kutilmoqda')
    qoshilgan_sana = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'guruh']
        verbose_name = 'Guruh azosi'
        verbose_name_plural = 'Guruh azolari'
    
    def __str__(self):
        return f"{self.user.username} - {self.guruh.nomi}"


class UygaVazifa(models.Model):
    """Ustoz tomonidan beriladigan uyga vazifalar"""
    guruh = models.ForeignKey(Guruh, on_delete=models.CASCADE, related_name='vazifalar')
    sarlavha = models.CharField(max_length=200)
    tavsif = models.TextField()
    fayl = models.FileField(upload_to='vazifalar/', blank=True, null=True)
    rasm = models.ImageField(upload_to='vazifa_rasmlari/', blank=True, null=True)
    link = models.URLField(blank=True)
    
    muddat = models.DateField()
    yaratilgan_sana = models.DateTimeField(auto_now_add=True)
    yangilangan_sana = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Uyga vazifa'
        verbose_name_plural = 'Uyga vazifalar'
        ordering = ['-yaratilgan_sana']
    
    def __str__(self):
        return f"{self.sarlavha} - {self.guruh.nomi}"


class VazifaBajarish(models.Model):
    """O'quvchining vazifani bajarishi"""
    HOLATLAR = [
        ('topshirilmagan', 'Topshirilmagan'),
        ('tekshirilmoqda', 'Tekshirilmoqda'),
        ('qabul_qilingan', 'Qabul qilingan'),
        ('qayta_topshirish', 'Qayta topshirish kerak'),
    ]
    
    vazifa = models.ForeignKey(UygaVazifa, on_delete=models.CASCADE, related_name='bajarishlar')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='vazifa_bajarishlari')
    javob = models.TextField()
    fayl = models.FileField(upload_to='bajarilgan_vazifalar/', blank=True, null=True)
    
    holat = models.CharField(max_length=20, choices=HOLATLAR, default='topshirilmagan')
    baho = models.PositiveIntegerField(null=True, blank=True)
    izoh = models.TextField(blank=True)
    
    topshirilgan_sana = models.DateTimeField(auto_now_add=True)
    tekshirilgan_sana = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['vazifa', 'user']
        verbose_name = 'Vazifa bajarish'
        verbose_name_plural = 'Vazifa bajarishlar'
    
    def __str__(self):
        return f"{self.user.username} - {self.vazifa.sarlavha}"


# ============== SIGNALLAR ==============

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.get_or_create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()
        
        

# chat uchun modellar



class ChatUser(models.Model):
    """Chat uchun foydalanuvchi modeli"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='chat_profile')
    is_online = models.BooleanField(default=False)
    last_seen = models.DateTimeField(default=timezone.now)
    avatar = models.ImageField(upload_to='chat_avatars/', null=True, blank=True)
    
    class Meta:
        verbose_name = "Chat foydalanuvchisi"
        verbose_name_plural = "Chat foydalanuvchilari"
    
    def __str__(self):
        return self.user.username

class ChatRoom(models.Model):
    """Chat xonasi (2 foydalanuvchi orasidagi)"""
    ROOM_TYPES = (
        ('private', 'Shaxsiy'),
        ('group', 'Guruh'),
    )
    
    name = models.CharField(max_length=255, blank=True, null=True)
    room_type = models.CharField(max_length=10, choices=ROOM_TYPES, default='private')
    participants = models.ManyToManyField(ChatUser, related_name='chat_rooms')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Chat xonasi"
        verbose_name_plural = "Chat xonalari"
    
    def __str__(self):
        if self.room_type == 'private':
            participants = list(self.participants.all())
            if len(participants) == 2:
                return f"{participants[0].user.username} - {participants[1].user.username}"
        return self.name or f"Xona #{self.id}"
    
    def get_other_user(self, current_user):
        """Xonadagi boshqa foydalanuvchini qaytaradi"""
        if self.room_type == 'private':
            participants = self.participants.exclude(user=current_user)
            if participants.exists():
                return participants.first()
        return None

class Message(models.Model):
    """Xabar modeli"""
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(ChatUser, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(ChatUser, on_delete=models.CASCADE, related_name='received_messages', null=True, blank=True)
    text = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Xabar"
        verbose_name_plural = "Xabarlar"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.sender.user.username}: {self.text[:50]}"

class MessageAttachment(models.Model):
    """Xabar ilovalari (rasmlar, fayllar)"""
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='chat_attachments/')
    file_name = models.CharField(max_length=255)
    file_size = models.IntegerField()
    file_type = models.CharField(max_length=50)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Fayl ilovasi"
        verbose_name_plural = "Fayl ilovalari"

class BlockedUser(models.Model):
    """Bloklangan foydalanuvchilar"""
    blocker = models.ForeignKey(ChatUser, on_delete=models.CASCADE, related_name='blocked_users')
    blocked = models.ForeignKey(ChatUser, on_delete=models.CASCADE, related_name='blocked_by')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Bloklangan foydalanuvchi"
        verbose_name_plural = "Bloklangan foydalanuvchilar"
        unique_together = ['blocker', 'blocked']
    
    def __str__(self):
        return f"{self.blocker.user.username} blokladi {self.blocked.user.username}"

class MessageStatus(models.Model):
    """Xabar statusi (o'qilgan, yetkazilgan)"""
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='statuses')
    user = models.ForeignKey(ChatUser, on_delete=models.CASCADE)
    is_delivered = models.BooleanField(default=False)
    is_read = models.BooleanField(default=False)
    delivered_at = models.DateTimeField(null=True, blank=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Xabar statusi"
        verbose_name_plural = "Xabar statuslari"
        unique_together = ['message', 'user']
        
class FanSorov(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    fan = models.ForeignKey(Fan, on_delete=models.CASCADE)
    message = models.TextField()
    tolov = models.BooleanField(default=False)
    status = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.fan.nomi}"