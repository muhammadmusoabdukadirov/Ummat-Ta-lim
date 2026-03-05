from django import forms
from .models import Aloqa, Ustoz
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
import re
from django import forms

class AloqaForm(forms.ModelForm):
    class Meta:
        model = Aloqa
        fields = ['ism', 'telefon']

class UstozForm(forms.ModelForm):
    class Meta:
        model = Ustoz
        fields = ['ism', 'fan', 'tajriba_yil', 'daraja', 'tavsif', 'rasm']
        


class LoginForm(AuthenticationForm):
    username = forms.CharField(label="Foydalanuvchi nomi")
    password = forms.CharField(label="Parol", widget=forms.PasswordInput)



class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Email")
    username = forms.CharField(label="Foydalanuvchi nomi")

    password1 = forms.CharField(
        label="Parol",
        widget=forms.PasswordInput,
        help_text="Parol kamida 8 ta belgi, faqat raqam va '_' belgisidan iborat bo‘lsin"
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    # Qoida: parolni tekshirish
    def clean_password1(self):
        password = self.cleaned_data.get('password1')

        # 1️⃣ Kamida 8 ta belgi
        if len(password) < 8:
            raise ValidationError("Parol kamida 8 ta belgidan iborat bo‘lishi kerak!")

        # 2️⃣ Bosh joy bo‘lmasin
        if " " in password:
            raise ValidationError("Parolda bosh joy (space) bo‘lishi mumkin emas!")

        # 3️⃣ Faqat harf, raqam va '_' bo‘lsin
        if not re.fullmatch(r'[A-Za-z0-9_]+', password):
            raise ValidationError("Parol faqat harf, raqam va '_' belgidan iborat bo‘lishi kerak!")

        return password