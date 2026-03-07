# dashboard/forms.py
from django import forms
from django.contrib.auth.models import User
from .models import Profile, Guruh, GuruhAzosi, UygaVazifa, VazifaBajarish, Fan
from core.models import Fan 
class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ism'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Familiya'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
        }

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['bio', 'phone', 'address', 'telegram', 'website', 'birth_date', 'avatar']
        widgets = {
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'O\'zingiz haqingizda'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+998 XX XXX-XX-XX'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Manzil'}),
            'telegram': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://t.me/username'}),
            'website': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://example.com'}),
            'birth_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'avatar': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }


class GuruhForm(forms.ModelForm):
    class Meta:
        model = Guruh
        fields = ['nomi', 'fan', 'ustoz', 'daraja', 'tavsif', 'rasm', 'max_azalar', 'aktiv']
        widgets = {
            'nomi': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Guruh nomi'}),
            'fan': forms.Select(attrs={'class': 'form-control'}),
            'ustoz': forms.Select(attrs={'class': 'form-control'}),
            'daraja': forms.Select(attrs={'class': 'form-control'}),
            'tavsif': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Guruh haqida'}),
            'rasm': forms.FileInput(attrs={'class': 'form-control'}),
            'max_azalar': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'aktiv': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Fan queryset ni to'g'rilash
        self.fields['fan'].queryset = Fan.objects.all()  # core.Fan ishlatiladi
        # Ustoz queryset (faqat staff)
        self.fields['ustoz'].queryset = User.objects.filter(is_staff=True)
        

class UygaVazifaForm(forms.ModelForm):
    class Meta:
        model = UygaVazifa
        fields = ['sarlavha', 'tavsif', 'fayl', 'rasm', 'link', 'muddat']
        widgets = {
            'sarlavha': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Vazifa sarlavhasi'}),
            'tavsif': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Vazifa tavsifi'}),
            'fayl': forms.FileInput(attrs={'class': 'form-control'}),
            'rasm': forms.FileInput(attrs={'class': 'form-control'}),
            'link': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://...'}),
            'muddat': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

class VazifaBajarishForm(forms.ModelForm):
    class Meta:
        model = VazifaBajarish  # MUHIM: UygaVazifa emas, VazifaBajarish bo'lishi kerak
        fields = ['javob', 'fayl']
        widgets = {
            'javob': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Javobingiz...'}),
            'fayl': forms.FileInput(attrs={'class': 'form-control'}),
        }