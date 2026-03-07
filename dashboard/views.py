# dashboard/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Profile, Guruh, GuruhAzosi, UygaVazifa, VazifaBajarish
from django.contrib import messages
from .forms import ProfileForm, UserForm, GuruhForm, UygaVazifaForm, VazifaBajarishForm
from django.db.models import Count, Q
from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone
from core.models import Fan  # MUHIM: core.Fan
from django.contrib.auth.models import User

@login_required
def malumot(request):
    profile = request.user.profile  # foydalanuvchi profilini olamiz
    return render(request, 'dashboard/malumot.html', {'profile': profile})

@login_required
def profile_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    return render(request, 'dashboard/profile.html', {
        'profile': profile,
        'active_tab': 'profile'
    })

@login_required
def profile_edit(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        profile.bio = request.POST.get('bio', '')
        
        if 'avatar' in request.FILES:
            profile.avatar = request.FILES['avatar']
        
        profile.save()
        return redirect('profile')
    
    return render(request, 'dashboard/profile_edit.html', {'profile': profile})


@login_required
def profile_edit(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        # User ma'lumotlari
        user = request.user
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        user.save()
        
        # Profile ma'lumotlari
        profile.bio = request.POST.get('bio', '')
        profile.phone = request.POST.get('phone', '')
        profile.address = request.POST.get('address', '')
        profile.telegram = request.POST.get('telegram', '')
        profile.website = request.POST.get('website', '')
        profile.birth_date = request.POST.get('birth_date') or None
        
        if 'avatar' in request.FILES:
            # Eski rasmni o'chirish
            if profile.avatar:
                profile.avatar.delete()
            profile.avatar = request.FILES['avatar']
        
        profile.save()
        messages.success(request, 'Profil muvaffaqiyatli yangilandi!')
        return redirect('profile')
    
    return render(request, 'dashboard/profile_edit.html', {
        'profile': profile,
        'user': request.user,
        'active_tab': 'edit'
    })
    


# ============== GURUHLAR VIEWS ==============

@login_required
def guruhlar_list(request):
    """Barcha guruhlar ro'yxati"""
    guruhlar = Guruh.objects.filter(aktiv=True).select_related('fan', 'ustoz')
    
    # Filterlar
    fan_id = request.GET.get('fan')
    if fan_id:
        guruhlar = guruhlar.filter(fan_id=fan_id)
    
    daraja = request.GET.get('daraja')
    if daraja:
        guruhlar = guruhlar.filter(daraja=daraja)
    
    # Foydalanuvchi guruhlari
    user_guruhlari = request.user.guruhlari.all() if request.user.is_authenticated else []
    
    context = {
        'guruhlar': guruhlar,
        'fanlar': Fan.objects.all(),
        'user_guruhlari': user_guruhlari,
    }
    return render(request, 'dashboard/guruhlar_list.html', context)

@login_required
def guruh_detail(request, guruh_id):
    """Guruh sahifasi"""
    guruh = get_object_or_404(Guruh, id=guruh_id)
    
    # Foydalanuvchi a'zoligini tekshirish
    azolik = None
    if request.user.is_authenticated:
        try:
            azolik = GuruhAzosi.objects.get(guruh=guruh, user=request.user)
        except GuruhAzosi.DoesNotExist:
            pass
    
    # Vazifalar
    vazifalar = guruh.vazifalar.all()
    
    # Agar ustoz bo'lsa, a'zolar ro'yxati
    azolar = None
    if request.user == guruh.ustoz or request.user.is_staff:
        azolar = guruh.aazolari.all()
    
    context = {
        'guruh': guruh,
        'azolik': azolik,
        'vazifalar': vazifalar,
        'azolar': azolar,
    }
    return render(request, 'dashboard/guruh_detail.html', context)

@login_required
def guruh_qoshilish(request, guruh_id):
    """Guruhga qo'shilish so'rovi"""
    guruh = get_object_or_404(Guruh, id=guruh_id)
    
    if request.method == 'POST':
        # Avval profilga tanlangan fanlarni qo'shamiz
        profile = request.user.profile
        profile.tanlangan_fanlar.add(guruh.fan)
        
        # Guruhga qo'shilish so'rovi
        azolik, created = GuruhAzosi.objects.get_or_create(
            user=request.user,
            guruh=guruh,
            defaults={'holat': 'kutilmoqda'}
        )
        
        if created:
            messages.success(request, f"{guruh.nomi} guruhiga qo'shilish so'rovi yuborildi!")
        else:
            messages.info(request, "Siz allaqachon bu guruhga qo'shilgansiz yoki so'rov yuborgansiz.")
        
        return redirect('guruh_detail', guruh_id=guruh.id)
    
    return redirect('guruh_detail', guruh_id=guruh.id)

# dashboard/views.py

@staff_member_required
def guruh_yaratish(request):
    if request.method == 'POST':
        form = GuruhForm(request.POST, request.FILES)
        if form.is_valid():
            guruh = form.save()
            messages.success(request, f"{guruh.nomi} guruhi muvaffaqiyatli yaratildi!")
            return redirect('guruh_detail', guruh_id=guruh.id)
        else:
            # Form xatoliklarini ko'rsatish
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = GuruhForm()
    
    # Fanlarni qo'shimcha contextda berish (agar kerak bo'lsa)
    fanlar = Fan.objects.all()
    ustozlar = User.objects.filter(is_staff=True)
    
    return render(request, 'dashboard/guruh_form.html', {
        'form': form,
        'title': 'Yangi guruh yaratish',
        'fanlar': fanlar,
        'ustozlar': ustozlar,
    })
    
@staff_member_required
def guruh_tahrirlash(request, guruh_id):
    """Guruh ma'lumotlarini tahrirlash"""
    guruh = get_object_or_404(Guruh, id=guruh_id)
    
    if request.method == 'POST':
        form = GuruhForm(request.POST, request.FILES, instance=guruh)
        if form.is_valid():
            form.save()
            messages.success(request, "Guruh ma'lumotlari yangilandi!")
            return redirect('guruh_detail', guruh_id=guruh.id)
    else:
        form = GuruhForm(instance=guruh)
    
    return render(request, 'dashboard/guruh_form.html', {
        'form': form,
        'guruh': guruh,
        'title': 'Guruhni tahrirlash'
    })

@staff_member_required
def guruh_azolarni_boshqarish(request, guruh_id):
    """Guruh a'zolarini boshqarish (admin/ustoz)"""
    guruh = get_object_or_404(Guruh, id=guruh_id)
    
    # Faqat ustoz yoki admin boshqara oladi
    if request.user != guruh.ustoz and not request.user.is_staff:
        messages.error(request, "Bu amalni bajarish uchun ruxsat yo'q!")
        return redirect('guruh_detail', guruh_id=guruh.id)
    
    azoliklar = GuruhAzosi.objects.filter(guruh=guruh).select_related('user')
    
    if request.method == 'POST':
        azolik_id = request.POST.get('azolik_id')
        holat = request.POST.get('holat')
        
        azolik = get_object_or_404(GuruhAzosi, id=azolik_id, guruh=guruh)
        azolik.holat = holat
        azolik.save()
        
        messages.success(request, f"A'zolik holati yangilandi!")
        return redirect('guruh_azolarni_boshqarish', guruh_id=guruh.id)
    
    context = {
        'guruh': guruh,
        'azoliklar': azoliklar,
    }
    return render(request, 'dashboard/guruh_azolar.html', context)

# ============== UYGA VAZIFA VIEWS ==============

@login_required
def vazifa_yaratish(request, guruh_id):
    """Yangi uyga vazifa yaratish (faqat ustoz)"""
    guruh = get_object_or_404(Guruh, id=guruh_id)
    
    # Faqat ustoz yaratishi mumkin
    if request.user != guruh.ustoz and not request.user.is_staff:
        messages.error(request, "Faqat guruh ustozi vazifa yarata oladi!")
        return redirect('guruh_detail', guruh_id=guruh.id)
    
    if request.method == 'POST':
        form = UygaVazifaForm(request.POST, request.FILES)
        if form.is_valid():
            vazifa = form.save(commit=False)
            vazifa.guruh = guruh
            vazifa.save()
            messages.success(request, "Vazifa muvaffaqiyatli yaratildi!")
            return redirect('guruh_detail', guruh_id=guruh.id)
    else:
        form = UygaVazifaForm()
    
    return render(request, 'dashboard/vazifa_form.html', {
        'form': form,
        'guruh': guruh,
        'title': 'Yangi vazifa'
    })

@login_required
def vazifa_detail(request, vazifa_id):
    """Vazifa sahifasi"""
    vazifa = get_object_or_404(UygaVazifa, id=vazifa_id)
    guruh = vazifa.guruh
    
    # Foydalanuvchi a'zoligini tekshirish
    if request.user not in guruh.aazolari.all() and request.user != guruh.ustoz and not request.user.is_staff:
        messages.error(request, "Bu vazifani ko'rish uchun guruh a'zosi bo'lishingiz kerak!")
        return redirect('guruh_detail', guruh_id=guruh.id)
    
    # Foydalanuvchining vazifa bajarishi
    bajarish = None
    try:
        bajarish = VazifaBajarish.objects.get(vazifa=vazifa, user=request.user)
    except VazifaBajarish.DoesNotExist:
        pass
    
    # Agar ustoz bo'lsa, barcha bajarishlarni ko'rish
    bajarishlar = None
    if request.user == guruh.ustoz or request.user.is_staff:
        bajarishlar = VazifaBajarish.objects.filter(vazifa=vazifa).select_related('user')
    
    context = {
        'vazifa': vazifa,
        'guruh': guruh,
        'bajarish': bajarish,
        'bajarishlar': bajarishlar,
    }
    return render(request, 'dashboard/vazifa_detail.html', context)

@login_required
def vazifa_topshirish(request, vazifa_id):
    """Vazifani topshirish"""
    vazifa = get_object_or_404(UygaVazifa, id=vazifa_id)
    guruh = vazifa.guruh
    
    # Faqat guruh a'zolari topshirishi mumkin
    if request.user not in guruh.aazolari.all():
        messages.error(request, "Faqat guruh a'zolari vazifa topshirishi mumkin!")
        return redirect('guruh_detail', guruh_id=guruh.id)
    
    # Muddat o'tganmi?
    muddat_otgan = vazifa.muddat < timezone.now().date()
    
    bajarish, created = VazifaBajarish.objects.get_or_create(
        vazifa=vazifa,
        user=request.user,
        defaults={'holat': 'tekshirilmoqda'}
    )
    
    if request.method == 'POST':
        form = VazifaBajarishForm(request.POST, request.FILES, instance=bajarish)
        if form.is_valid():
            bajarish = form.save(commit=False)
            bajarish.holat = 'tekshirilmoqda'
            bajarish.topshirilgan_sana = timezone.now()
            bajarish.save()
            messages.success(request, "Vazifa muvaffaqiyatli topshirildi!")
            return redirect('vazifa_detail', vazifa_id=vazifa.id)
    else:
        form = VazifaBajarishForm(instance=bajarish)
    
    return render(request, 'dashboard/vazifa_topshirish.html', {
        'form': form,
        'vazifa': vazifa,
        'guruh': guruh,
        'muddat_otgan': muddat_otgan
    })

@login_required
def vazifa_baholash(request, bajarish_id):
    """Vazifani baholash (faqat ustoz)"""
    bajarish = get_object_or_404(VazifaBajarish, id=bajarish_id)
    vazifa = bajarish.vazifa
    guruh = vazifa.guruh
    
    if request.user != guruh.ustoz and not request.user.is_staff:
        messages.error(request, "Faqat ustoz vazifani baholay oladi!")
        return redirect('vazifa_detail', vazifa_id=vazifa.id)
    
    if request.method == 'POST':
        baho = request.POST.get('baho')
        izoh = request.POST.get('izoh')
        holat = request.POST.get('holat')
        
        bajarish.baho = baho
        bajarish.izoh = izoh
        bajarish.holat = holat
        bajarish.tekshirilgan_sana = timezone.now()
        bajarish.save()
        
        messages.success(request, "Vazifa baholandi!")
        return redirect('vazifa_detail', vazifa_id=vazifa.id)
    
    return render(request, 'dashboard/vazifa_baholash.html', {
        'bajarish': bajarish,
        'vazifa': vazifa,
        'guruh': guruh
    })

# ============== PROFILGA TANLANGAN FANLAR ==============

@login_required
def tanlangan_fanlar(request):
    """Foydalanuvchi tanlagan fanlarni boshqarish"""
    profile = request.user.profile
    
    if request.method == 'POST':
        fan_ids = request.POST.getlist('fanlar')
        profile.tanlangan_fanlar.set(fan_ids)
        messages.success(request, "Tanlangan fanlar saqlandi!")
        return redirect('profile')
    
    fanlar = Fan.objects.all()
    tanlangan = profile.tanlangan_fanlar.all()
    
    context = {
        'fanlar': fanlar,
        'tanlangan': tanlangan,
    }
    return render(request, 'dashboard/tanlangan_fanlar.html', context)