from django.shortcuts import render, redirect, get_object_or_404, redirect
from .models import Fan, Ustoz, Aloqa
from django.contrib.auth.decorators import login_required
from .forms import AloqaForm, UstozForm
from datetime import date, timedelta
from django.views.decorators.http import require_POST
from .telegram import send_telegram_message
from django.contrib import messages
from django.contrib.auth import logout, login, authenticate
from django import template
from .forms import RegisterForm, LoginForm
from django.contrib.admin.views.decorators import staff_member_required
from core.models import Fan, FanSorov


register = template.Library()

def home(request):
    fanlar = Fan.objects.all()
    return render(request, 'core/fanlar.html', {'fanlar': fanlar})


@staff_member_required
def admin_dashboard(request):
    fanlar_count = Fan.objects.count()
    ustozlar_count = Ustoz.objects.count()
    aloqalar_count = Aloqa.objects.count()
    
    context = {
        'fanlar_count': fanlar_count,
        'ustozlar_count': ustozlar_count,
        'aloqalar_count': aloqalar_count,
    }
    return render(request, 'core/admin_dashboard.html', context)

@login_required
def fanlar_boshqaruv(request):
    fanlar = Fan.objects.all()
    if request.method == "POST":
        nomi = request.POST.get("nomi")
        if nomi:
            Fan.objects.create(nomi=nomi)
            return redirect('fanlar_boshqaruv')
    return render(request, 'core/fanlar_boshqaruv.html', {'fanlar': fanlar})


@login_required
def fan_ochirish(request, fan_id):
    fan = get_object_or_404(Fan, id=fan_id)
    fan.delete()
    return redirect('fanlar_boshqaruv')


@login_required
def fan_ozgartirish(request, fan_id):
    fan = get_object_or_404(Fan, id=fan_id)
    if request.method == 'POST':
        nomi = request.POST.get('nomi')
        if nomi:
            fan.nomi = nomi
            fan.save()
            return redirect('fanlar_boshqaruv')
    return render(request, 'core/fan_ozgartirish.html', {'fan': fan})


def ustoz_qoshish(request):
    if request.method == 'POST':
        # Form ma'lumotlarini olish
        ism = request.POST.get('ism')
        fan_id = request.POST.get('fan')
        tajriba_yil = request.POST.get('tajriba_yil')
        daraja = request.POST.get('daraja')
        tavsif = request.POST.get('tavsif')
        rasm = request.FILES.get('rasm')
        aktiv = request.POST.get('aktiv') == 'on'
        
        # RESUME MA'LUMOTLARI
        resume_link = request.POST.get('resume_link')
        resume_text = request.POST.get('resume_text')
        
        # Validatsiya
        if not all([ism, fan_id, tajriba_yil, daraja, tavsif]):
            messages.error(request, "Barcha maydonlarni to'ldiring!")
            return redirect('ustoz_qoshish')
        
        try:
            fan = Fan.objects.get(id=fan_id)
            
            # Yangi ustoz yaratish
            ustoz = Ustoz(
                ism=ism,
                fan=fan,
                tajriba_yil=int(tajriba_yil),
                daraja=int(daraja),
                tavsif=tavsif,
                rasm=rasm,
                aktiv=aktiv,
                resume_link=resume_link,
                resume_text=resume_text
            )
            
            ustoz.save()
            
            messages.success(request, f"{ism} muvaffaqiyatli qo'shildi!")
            return redirect('ustozlar_boshqaruv')
            
        except Exception as e:
            messages.error(request, f"Xatolik yuz berdi: {str(e)}")
    
    fanlar = Fan.objects.all()
    return render(request, 'core/ustoz_qoshish.html', {'fanlar': fanlar})



@login_required
def ustozlar_boshqaruv(request):
    fanlar = Fan.objects.all()
    ustozlar = Ustoz.objects.all()
    return render(request, 'core/ustozlar_boshqaruv.html', {
        'ustozlar': ustozlar,
        'fanlar': fanlar
    })


@login_required
def ustoz_ozgartirish(request, ustoz_id):
    ustoz = get_object_or_404(Ustoz, id=ustoz_id)
    fanlar = Fan.objects.all()

    if request.method == 'POST':
        # Asosiy ma'lumotlar
        ustoz.ism = request.POST.get('ism')
        ustoz.tajriba_yil = request.POST.get('tajriba_yil')
        ustoz.daraja = request.POST.get('daraja')
        ustoz.tavsif = request.POST.get('tavsif')
        
        # RESUME MA'LUMOTLARI
        ustoz.resume_link = request.POST.get('resume_link')
        ustoz.resume_text = request.POST.get('resume_text')
        
        fan_id = request.POST.get('fan')
        if fan_id:
            ustoz.fan = Fan.objects.get(id=fan_id)
        if request.FILES.get('rasm'):
            ustoz.rasm = request.FILES.get('rasm')
        ustoz.save()
        
        messages.success(request, f"{ustoz.ism} muvaffaqiyatli yangilandi!")
        return redirect('ustozlar_boshqaruv')

    return render(request, 'core/ustoz_ozgartirish.html', {
        'ustoz': ustoz, 
        'fanlar': fanlar
    })


@login_required
def ustoz_ochirish(request, ustoz_id):
    ustoz = get_object_or_404(Ustoz, id=ustoz_id)
    ustoz.delete()
    return redirect('ustozlar_boshqaruv')


@login_required
def aloqalar(request):
    today = date.today()
    yesterday = today - timedelta(days=1)

    aloqalar = Aloqa.objects.select_related('ustoz__fan').order_by('-sana')

    bugun, kecha, qolgan = [], [], []
    for aloqa in aloqalar:
        aloqa_sana = aloqa.sana.date()
        if aloqa_sana == today:
            bugun.append(aloqa)
        elif aloqa_sana == yesterday:
            kecha.append(aloqa)
        else:
            qolgan.append(aloqa)

    return render(request, 'core/aloqalar.html', {
        'bugun': bugun,
        'kecha': kecha,
        'qolgan': qolgan
    })


@require_POST
@login_required
def aloqa_ochirish(request, aloqa_id):
    aloqa = get_object_or_404(Aloqa, id=aloqa_id)
    aloqa.delete()
    return redirect('aloqalar')


def ustozlar(request, fan_id):
    fan = get_object_or_404(Fan, id=fan_id)
    ustozlar = fan.ustoz_set.all()

    if request.method == 'POST':
        ustoz_id = request.POST.get('ustoz_id')
        ism = request.POST.get('ism')
        telefon = request.POST.get('telefon')

        if ustoz_id and ism and telefon:
            ustoz = Ustoz.objects.get(id=ustoz_id)
            Aloqa.objects.create(
                ustoz=ustoz,
                ism=ism,
                telefon=telefon
            )
            messages.success(request, "Ma’lumot yuborildi!")

    context = {
        'fan': fan,
        'ustozlar': ustozlar
    }
    return render(request, 'core/ustozlar.html', context)


# core/views.py


def custom_logout(request):
    logout(request)
    return redirect('home')   # qaysi sahifaga qaytarishni xoxlasang


def user_logout(request):
    logout(request)
    return redirect('/')  # chiqgandan keyin home sahifaga yuboradi


def ustozlar_list(request):
    ustozlar = Ustoz.objects.all()
    
    # progress_width qo‘shilgan yangi ro'yxat yaratish
    ustozlar_list = []
    for ustoz in ustozlar:
        ustozlar_list.append({
            'id': ustoz.id,
            'ism': ustoz.ism,
            'fan': ustoz.fan,
            'tajriba_yil': ustoz.tajriba_yil,
            'daraja': ustoz.daraja,
            'progress_width': ustoz.tajriba_yil * 10,  # foizga aylantirish
        })
    
    context = {
        'ustozlar': ustozlar_list,
    }
    return render(request, 'core/ustozlar_list.html', context)

def fanlar_list(request):
    fanlar = Fan.objects.all()
    return render(request, 'core/fanlar.html', {'fanlar': fanlar})



@register.filter(name='get_star_rating')
def get_star_rating(value):
    """
    Raqamni yulduzchalar ko'rinishiga o'zgartiradi
    Masalan: 3 -> ★★★☆☆
    """
    try:
        value = int(value)
        if value < 1 or value > 5:
            return "❌"
        
        stars = "★" * value + "☆" * (5 - value)
        return stars
    except (ValueError, TypeError):
        return "❌"
    
    
# Registratsiya
def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()

            login(request, user, backend='django.contrib.auth.backends.ModelBackend')

            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'core/login_registration/registration.html', {'form': form})

# @login_required
# def home(request):
#     return render(request, 'core/fanlar.html')

# Login
def login_view(request):
    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = LoginForm()
    return render(request, 'core/login_registration/login.html', {'form': form})

# Logout
def logout_view(request):
    logout(request)
    return redirect('login')

