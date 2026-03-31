# dashboard/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .forms import ProfileForm, UserForm, GuruhForm, UygaVazifaForm, VazifaBajarishForm
from django.db.models import Count, Q
from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone
from core.models import Fan, FanSorov  # MUHIM: core.Fan
from django.contrib.auth.models import User
from django.http import JsonResponse, HttpResponseBadRequest
from django.core.paginator import Paginator
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
import json
from .models import *
from django.http import HttpResponse, HttpRequest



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
    guruh = get_object_or_404(Guruh, id=guruh_id)

    if request.method == 'POST':

        profile, created = Profile.objects.get_or_create(
            user=request.user
        )

        profile.tanlangan_fanlar.add(guruh.fan)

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



# chat uchun views

@login_required
def chat_home(request):
    """Chat bosh sahifasi"""
    # Foydalanuvchini ChatUser modeliga qo'shish (agar mavjud bo'lmasa)
    chat_user, created = ChatUser.objects.get_or_create(user=request.user)
    
    # Foydalanuvchini online qilish
    chat_user.is_online = True
    chat_user.last_seen = timezone.now()
    chat_user.save()
    
    # Foydalanuvchining chat xonalari
    rooms = ChatRoom.objects.filter(participants=chat_user).order_by('-updated_at')
    
    # Oxirgi xabarlar bilan
    rooms_with_last_message = []
    for room in rooms:
        last_message = room.messages.first()
        unread_count = Message.objects.filter(
            room=room, 
            is_read=False
        ).exclude(sender=chat_user).count()
        
        other_user = room.get_other_user(request.user)
        
        rooms_with_last_message.append({
            'room': room,
            'last_message': last_message,
            'unread_count': unread_count,
            'other_user': other_user
        })
    
    context = {
        'rooms': rooms_with_last_message,
        'chat_user': chat_user,
        'online_users': ChatUser.objects.filter(is_online=True).exclude(user=request.user).count()
    }
    return render(request, 'chat/home.html', context)

@login_required
def search_users(request):
    """Foydalanuvchilarni qidirish"""
    query = request.GET.get('q', '')
    page = request.GET.get('page', 1)
    
    if len(query) < 2:
        return JsonResponse({'results': [], 'has_more': False})
    
    # Foydalanuvchilarni qidirish
    users = User.objects.filter(
        Q(username__icontains=query) |
        Q(first_name__icontains=query) |
        Q(last_name__icontains=query) |
        Q(email__icontains=query)
    ).exclude(
        id=request.user.id  # O'zini chiqarib tashlash
    ).select_related('chat_profile')
    
    # Bloklanganlarni chiqarib tashlash
    chat_user = ChatUser.objects.get(user=request.user)
    blocked_users = BlockedUser.objects.filter(blocker=chat_user).values_list('blocked_id', flat=True)
    users = users.exclude(chat_profile__id__in=blocked_users)
    
    # Pagination
    paginator = Paginator(users, 10)
    users_page = paginator.get_page(page)
    
    results = []
    for user in users_page:
        chat_profile = getattr(user, 'chat_profile', None)
        results.append({
            'id': user.id,
            'username': user.username,
            'full_name': user.get_full_name() or user.username,
            'email': user.email,
            'avatar': chat_profile.avatar.url if chat_profile and chat_profile.avatar else None,
            'is_online': chat_profile.is_online if chat_profile else False,
            'last_seen': chat_profile.last_seen.strftime('%d.%m.%Y %H:%M') if chat_profile else None,
        })
    
    return JsonResponse({
        'results': results,
        'has_more': users_page.has_next(),
        'total': paginator.count
    })

@login_required
def my_chat_rooms(request):
    """Mening chat xonalarim"""
    chat_user = ChatUser.objects.get(user=request.user)
    rooms = ChatRoom.objects.filter(participants=chat_user).order_by('-updated_at')
    
    rooms_data = []
    for room in rooms:
        other_user = room.get_other_user(request.user)
        if other_user:
            last_message = room.messages.first()
            unread_count = Message.objects.filter(
                room=room, 
                is_read=False
            ).exclude(sender=chat_user).count()
            
            rooms_data.append({
                'id': room.id,
                'other_user': {
                    'id': other_user.user.id,
                    'username': other_user.user.username,
                    'full_name': other_user.user.get_full_name(),
                    'avatar': other_user.avatar.url if other_user.avatar else None,
                    'is_online': other_user.is_online,
                },
                'last_message': {
                    'text': last_message.text[:50] if last_message else '',
                    'created_at': last_message.created_at.strftime('%H:%M') if last_message else '',
                    'sender': last_message.sender.user.username if last_message else '',
                } if last_message else None,
                'unread_count': unread_count,
                'updated_at': room.updated_at.strftime('%d.%m.%Y %H:%M'),
            })
    
    return JsonResponse({'rooms': rooms_data})

@login_required
def chat_room(request, room_id):
    """Chat xonasi sahifasi"""
    chat_user = ChatUser.objects.get(user=request.user)
    room = get_object_or_404(ChatRoom, id=room_id, participants=chat_user)
    
    other_user = room.get_other_user(request.user)
    if not other_user:
        return redirect('chat:home')
    
    # Xabarlarni o'qilgan deb belgilash
    Message.objects.filter(room=room, receiver=chat_user, is_read=False).update(is_read=True)
    
    # Xabar statuslarini yangilash
    MessageStatus.objects.filter(
        message__room=room,
        user=chat_user,
        is_read=False
    ).update(is_read=True, read_at=timezone.now())
    
    # Xabarlarni olish
    messages = room.messages.select_related('sender__user').all()[:50]
    
    context = {
        'room': room,
        'other_user': other_user,
        'messages': reversed(messages),  # Eng eski xabarlar yuqorida
        'chat_user': chat_user,
    }
    return render(request, 'chat/room.html', context)

@login_required
def create_or_get_room(request, user_id):
    """Foydalanuvchi bilan chat xonasini yaratish yoki olish"""
    other_user = get_object_or_404(User, id=user_id)
    
    if other_user == request.user:
        return HttpResponseBadRequest("O'zingiz bilan chat yarata olmaysiz")
    
    chat_user = ChatUser.objects.get(user=request.user)
    other_chat_user = ChatUser.objects.get(user=other_user)
    
    # Bloklanganlikni tekshirish
    if BlockedUser.objects.filter(blocker=chat_user, blocked=other_chat_user).exists():
        return JsonResponse({'error': 'Siz bu foydalanuvchini bloklagansiz'}, status=403)
    
    if BlockedUser.objects.filter(blocker=other_chat_user, blocked=chat_user).exists():
        return JsonResponse({'error': 'Bu foydalanuvchi sizni bloklagan'}, status=403)
    
    # Mavjud xonani qidirish
    rooms = ChatRoom.objects.filter(
        room_type='private',
        participants=chat_user
    ).filter(participants=other_chat_user)
    
    if rooms.exists():
        room = rooms.first()
    else:
        # Yangi xona yaratish
        room = ChatRoom.objects.create(room_type='private')
        room.participants.add(chat_user, other_chat_user)
    
    return JsonResponse({
        'room_id': room.id,
        'redirect_url': f'/chat/room/{room.id}/'
    })

@login_required
@require_POST
def send_message(request):
    """Xabar yuborish"""
    try:
        data = json.loads(request.body)
        room_id = data.get('room_id')
        text = data.get('text', '').strip()
        receiver_id = data.get('receiver_id')
        
        if not text:
            return JsonResponse({'error': 'Xabar matni bo\'sh bo\'lishi mumkin emas'}, status=400)
        
        chat_user = ChatUser.objects.get(user=request.user)
        
        if room_id:
            room = get_object_or_404(ChatRoom, id=room_id, participants=chat_user)
            receiver = room.get_other_user(request.user)
        elif receiver_id:
            receiver = get_object_or_404(ChatUser, user_id=receiver_id)
            # Xonani topish yoki yaratish
            rooms = ChatRoom.objects.filter(
                room_type='private',
                participants=chat_user
            ).filter(participants=receiver)
            
            if rooms.exists():
                room = rooms.first()
            else:
                room = ChatRoom.objects.create(room_type='private')
                room.participants.add(chat_user, receiver)
        else:
            return JsonResponse({'error': 'Xona ID yoki qabul qiluvchi ID kerak'}, status=400)
        
        # Bloklanganlikni tekshirish
        if BlockedUser.objects.filter(blocker=chat_user, blocked=receiver).exists():
            return JsonResponse({'error': 'Siz bu foydalanuvchini bloklagansiz'}, status=403)
        
        if BlockedUser.objects.filter(blocker=receiver, blocked=chat_user).exists():
            return JsonResponse({'error': 'Bu foydalanuvchi sizni bloklagan'}, status=403)
        
        # Xabarni saqlash
        message = Message.objects.create(
            room=room,
            sender=chat_user,
            receiver=receiver,
            text=text
        )
        
        # Xona vaqtini yangilash
        room.updated_at = timezone.now()
        room.save()
        
        # Status yaratish
        MessageStatus.objects.create(
            message=message,
            user=receiver,
            is_delivered=False,
            is_read=False
        )
        
        return JsonResponse({
            'id': message.id,
            'text': message.text,
            'created_at': message.created_at.strftime('%H:%M'),
            'sender': {
                'id': chat_user.user.id,
                'username': chat_user.user.username,
            }
        })
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Noto\'g\'ri ma\'lumot formati'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@login_required
def get_messages(request, room_id):
    """Xonadagi xabarlarni olish"""
    chat_user = ChatUser.objects.get(user=request.user)
    room = get_object_or_404(ChatRoom, id=room_id, participants=chat_user)
    
    last_id = request.GET.get('last_id')
    limit = int(request.GET.get('limit', 20))
    
    messages = room.messages.select_related('sender__user')
    
    if last_id:
        messages = messages.filter(id__lt=last_id)
    
    messages = messages[:limit]
    
    messages_data = []
    for msg in messages:
        messages_data.append({
            'id': msg.id,
            'text': msg.text,
            'created_at': msg.created_at.strftime('%H:%M'),
            'is_mine': msg.sender.user == request.user,
            'sender_username': msg.sender.user.username,
            'is_read': msg.is_read,
        })
    
    return JsonResponse({
        'messages': messages_data,
        'has_more': messages.count() == limit
    })

@login_required
def mark_messages_read(request, room_id):
    """Xabarlarni o'qilgan deb belgilash"""
    chat_user = ChatUser.objects.get(user=request.user)
    room = get_object_or_404(ChatRoom, id=room_id, participants=chat_user)
    
    # Xabarlarni yangilash
    updated = Message.objects.filter(
        room=room,
        receiver=chat_user,
        is_read=False
    ).update(is_read=True)
    
    # Statuslarni yangilash
    MessageStatus.objects.filter(
        message__room=room,
        user=chat_user,
        is_read=False
    ).update(is_read=True, read_at=timezone.now())
    
    return JsonResponse({'updated': updated})

@login_required
def user_profile(request, user_id):
    """Foydalanuvchi profilini ko'rish"""
    user = get_object_or_404(User, id=user_id)
    chat_user = ChatUser.objects.get(user=request.user)
    target_chat_user = get_object_or_404(ChatUser, user=user)
    
    # Bloklanganlikni tekshirish
    is_blocked_by_me = BlockedUser.objects.filter(
        blocker=chat_user, 
        blocked=target_chat_user
    ).exists()
    
    is_blocked_me = BlockedUser.objects.filter(
        blocker=target_chat_user, 
        blocked=chat_user
    ).exists()
    
    # Chat xonasini topish
    room = ChatRoom.objects.filter(
        room_type='private',
        participants=chat_user
    ).filter(participants=target_chat_user).first()
    
    data = {
        'id': user.id,
        'username': user.username,
        'full_name': user.get_full_name(),
        'email': user.email,
        'avatar': target_chat_user.avatar.url if target_chat_user.avatar else None,
        'is_online': target_chat_user.is_online,
        'last_seen': target_chat_user.last_seen.strftime('%d.%m.%Y %H:%M'),
        'date_joined': user.date_joined.strftime('%d.%m.%Y'),
        'is_blocked_by_me': is_blocked_by_me,
        'is_blocked_me': is_blocked_me,
        'room_id': room.id if room else None,
    }
    
    return JsonResponse(data)

@login_required
@require_POST
def block_user(request, user_id):
    """Foydalanuvchini bloklash"""
    target_user = get_object_or_404(User, id=user_id)
    
    if target_user == request.user:
        return JsonResponse({'error': 'O\'zingizni bloklay olmaysiz'}, status=400)
    
    chat_user = ChatUser.objects.get(user=request.user)
    target_chat_user = ChatUser.objects.get(user=target_user)
    
    BlockedUser.objects.get_or_create(
        blocker=chat_user,
        blocked=target_chat_user
    )
    
    return JsonResponse({'success': True})

@login_required
@require_POST
def unblock_user(request, user_id):
    """Foydalanuvchini blokdan chiqarish"""
    target_user = get_object_or_404(User, id=user_id)
    
    chat_user = ChatUser.objects.get(user=request.user)
    target_chat_user = ChatUser.objects.get(user=target_user)
    
    BlockedUser.objects.filter(
        blocker=chat_user,
        blocked=target_chat_user
    ).delete()
    
    return JsonResponse({'success': True})

@login_required
def user_status(request):
    """Foydalanuvchi statusini yangilash"""
    chat_user = ChatUser.objects.get(user=request.user)
    chat_user.last_seen = timezone.now()
    chat_user.save()
    
    return JsonResponse({
        'is_online': chat_user.is_online,
        'last_seen': chat_user.last_seen.strftime('%H:%M %d.%m.%Y')
    })
    
# your_app/views.py

@login_required
def fan_sorovlari(request, fan_id):
    fan = get_object_or_404(Fan, id=fan_id)  # bitta fan
    sorovlar = FanSorov.objects.all() if request.user.is_staff else None

    if request.method == 'POST':
        fan_id_post = request.POST.get('fan')
        message = request.POST.get('message')
        tolov = request.POST.get('tolov')
        fan_post = Fan.objects.get(id=fan_id_post)
        
        FanSorov.objects.create(
            user=request.user,
            fan=fan_post,
            message=message,
            tolov=True if tolov == 'ha' else False
        )
        return redirect('fan_sorovlari', fan_id=fan.id)

    return render(request, 'dashboard/fan_sorovlari.html', {
        'fanlar': [fan],    # list qilib yuborish template loop ishlashi uchun
        'sorovlar': sorovlar,
        'fan': fan           # kurs o‘rniga fan
    })
    
    
@login_required
def tolov_boshlash(request):
    if request.method == 'POST':
        kurs_id = request.POST.get('kurs_id')
        # Bu yerda kurs va to'lov logikasi
        return HttpResponse("To'lov boshlangan")  # keyinchalik to'liq ishlash
    return redirect('home')


# foydalanuvchilarni korish

def users_list(request):
    users = User.objects.all().order_by('-profile__total_points', '-profile__points', '-date_joined')
    count = users.count()
    
    # Agar qidiruv bo'lsa
    search = request.GET.get('search', '')
    if search:
        users = users.filter(
            Q(username__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(email__icontains=search) |
            Q(profile__phone__icontains=search)
        )
        count = users.count()
    
    return render(request, 'dashboard/users_list.html', {
        'users': users,
        'count': count,
        'search': search
    })

# o'zgartirish
def is_admin(user):
    return user.is_staff

@user_passes_test(is_admin)
def edit_user(request, user_id):
    user = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        user.username = request.POST.get('username')
        user.email = request.POST.get('email')
        user.save()
        return redirect('users_list')

    return render(request, 'dashboard/edit_user.html', {'user': user})

# o'chirish
@user_passes_test(is_admin)
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user.delete()
    return redirect('users_list')