# dashboard/models.py
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from core.models import Fan  # MUHIM: Fan modelini core app dan import qilamiz

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(max_length=500, blank=True, default='')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, default='')
    address = models.CharField(max_length=200, blank=True, default='')
    telegram = models.URLField(blank=True, default='')
    website = models.URLField(blank=True, default='')
    birth_date = models.DateField(null=True, blank=True)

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