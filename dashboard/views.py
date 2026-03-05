# dashboard/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Profile
from django.contrib import messages
from .forms import ProfileForm, UserForm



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