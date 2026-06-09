from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from .models import InviteCode


def login_view(request):
    if request.user.is_authenticated:
        return redirect('board:home')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect(request.GET.get('next', '/'))
        messages.error(request, '아이디 또는 비밀번호가 올바르지 않습니다.')

    return render(request, 'accounts/login.html', {'active_tab': ''})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
    return redirect('board:home')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('board:home')

    if request.method == 'POST':
        invite_code = request.POST.get('invite_code', '').strip().upper()
        username    = request.POST.get('username', '').strip()
        password1   = request.POST.get('password1', '')
        password2   = request.POST.get('password2', '')

        # 초대 코드 확인
        try:
            code = InviteCode.objects.get(code=invite_code, is_used=False)
        except InviteCode.DoesNotExist:
            messages.error(request, '유효하지 않은 초대 코드입니다.')
            return render(request, 'accounts/register.html', {'active_tab': ''})

        if not username:
            messages.error(request, '아이디를 입력해주세요.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, '이미 사용 중인 아이디입니다.')
        elif password1 != password2:
            messages.error(request, '비밀번호가 일치하지 않습니다.')
        elif len(password1) < 8:
            messages.error(request, '비밀번호는 8자 이상이어야 합니다.')
        else:
            user = User.objects.create_user(username=username, password=password1)
            code.is_used = True
            code.used_by = username
            code.save()
            login(request, user)
            messages.success(request, f'{username} 님, 환영합니다!')
            return redirect('board:home')

    return render(request, 'accounts/register.html', {'active_tab': ''})
