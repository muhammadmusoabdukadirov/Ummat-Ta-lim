from django.db import models
from django.contrib.auth.models import User

class Fan(models.Model):
    nomi = models.CharField(max_length=100)
    
    def __str__(self):
        return self.nomi
    
    class Meta:
        verbose_name = 'Fan'
        verbose_name_plural = 'Fanlar'
        
class FanSorov(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='core_fansorovlari')
    fan = models.ForeignKey(Fan, on_delete=models.CASCADE, related_name='core_fansorovlari')
    message = models.TextField()
    tolov = models.BooleanField(default=False)
    status = models.CharField(max_length=50, blank=True, null=True)
    yaratilgan = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.fan.nomi}"
    

class Ustoz(models.Model):
    ism = models.CharField(max_length=100)
    fan = models.ForeignKey(Fan, on_delete=models.CASCADE)
    tajriba_yil = models.IntegerField()
    daraja = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    tavsif = models.TextField()
    rasm = models.ImageField(upload_to='ustozlar/', null=True, blank=True)
    aktiv = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # RESUME UCHUN (ikkalasidan bittasi to'ldiriladi)
    resume_link = models.URLField(max_length=500, blank=True, null=True, verbose_name="Resume linki")
    resume_text = models.TextField(blank=True, null=True, verbose_name="Resume matni")
    
    def __str__(self):
        return self.ism
    
    class Meta:
        verbose_name = "Ustoz"
        verbose_name_plural = "Ustozlar"

class Aloqa(models.Model):
    ustoz = models.ForeignKey(Ustoz, on_delete=models.CASCADE)
    ism = models.CharField(max_length=100)
    telefon = models.CharField(max_length=20)
    sana = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.ism} - {self.ustoz.ism}"
    
    class Meta:
        verbose_name = "Aloqa"
        verbose_name_plural = "Aloqalar"
        ordering = ['-sana']


# Agar FanSorov yo'q bo'lsa, qo'sh:
