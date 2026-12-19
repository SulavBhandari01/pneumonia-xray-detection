import json
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import redirect, render
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_protect, csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from .forms import RegistrationForm, LoginForm
from .models import User


def register_view(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user: User = form.save(commit=False)
            # New users are pending by default; no role assigned
            user.status = User.Status.PENDING
            user.role = None
            user.save()
            messages.success(request, 'Registration submitted. Await admin approval.')
            return redirect('login')
    else:
        form = RegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.is_superuser or user.is_staff or user.is_approved():
                login(request, user)
                return redirect('home')
            else:
                return redirect('pending_approval')
    else:
        form = LoginForm(request)
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


def pending_view(request):
    return render(request, 'accounts/pending.html')


# --- API for SPA (Next.js) ---

@ensure_csrf_cookie
def csrf_token_view(request):
    # Returns a CSRF token and sets csrftoken cookie
    return JsonResponse({'csrfToken': get_token(request)})


@require_POST
@csrf_exempt  # CSRF exempt for SPA dev simplicity; enable CSRF in production
def api_login(request):
    try:
        data = json.loads(request.body.decode() or '{}')
    except json.JSONDecodeError:
        data = request.POST
    username = data.get('username', '')
    password = data.get('password', '')

    user = authenticate(request, username=username, password=password)
    if user is None:
        return JsonResponse({'ok': False, 'error': 'Invalid credentials'}, status=400)

    # Allow login if admin/staff or approved
    if not (user.is_superuser or user.is_staff or user.is_approved()):
        return JsonResponse({'ok': False, 'error': 'Account pending approval'}, status=403)

    login(request, user)
    return JsonResponse({'ok': True, 'username': user.username, 'role': user.role, 'status': user.status})


@require_POST
@csrf_exempt
def api_logout(request):
    logout(request)
    return JsonResponse({'ok': True})


@require_GET
def api_me(request):
    if request.user.is_authenticated:
        user: User = request.user
        return JsonResponse({'authenticated': True, 'username': user.username, 'role': user.role, 'status': user.status})
    return JsonResponse({'authenticated': False})


@require_POST
@csrf_exempt
def api_register(request):
    try:
        data = json.loads(request.body.decode() or '{}')
    except json.JSONDecodeError:
        data = request.POST

    form = RegistrationForm(data)
    if form.is_valid():
        user: User = form.save(commit=False)
        user.status = User.Status.PENDING
        user.role = None
        user.save()
        return JsonResponse({'ok': True, 'message': 'Registration submitted. Await admin approval.'})

    # Serialize form errors
    errors = {k: [e['message'] for e in v] for k, v in form.errors.get_json_data().items()}
    return JsonResponse({'ok': False, 'errors': errors}, status=400)


# Helpers
def _is_admin(user: User) -> bool:
    return user.is_superuser or user.is_staff


# List approved patients (for dropdown)
@require_GET
def api_patients(request):
    if not request.user.is_authenticated:
        return JsonResponse({'ok': False, 'error': 'Unauthorized'}, status=401)
    if not _is_admin(request.user):
        # doctors can also view patients
        if getattr(request.user, 'role', None) != User.Role.DOCTOR:
            return JsonResponse({'ok': False, 'error': 'Forbidden'}, status=403)
    qs = User.objects.filter(role=User.Role.PATIENT, status=User.Status.APPROVED).order_by('username')
    data = [{'id': u.id, 'username': u.username, 'email': u.email} for u in qs]
    return JsonResponse({'ok': True, 'patients': data})


# Admin: list users
@require_GET
def api_users(request):
    if not (request.user.is_authenticated and _is_admin(request.user)):
        return JsonResponse({'ok': False, 'error': 'Forbidden'}, status=403)
    qs = User.objects.all().order_by('id')
    users = [
        {'id': u.id, 'username': u.username, 'email': u.email, 'role': u.role, 'status': u.status}
        for u in qs
    ]
    return JsonResponse({'ok': True, 'users': users})


# Admin: update user role/status
@require_POST
@csrf_exempt
def api_user_update(request, user_id: int):
    if not (request.user.is_authenticated and _is_admin(request.user)):
        return JsonResponse({'ok': False, 'error': 'Forbidden'}, status=403)
    try:
        data = json.loads(request.body.decode() or '{}')
    except json.JSONDecodeError:
        data = request.POST
    try:
        u = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return JsonResponse({'ok': False, 'error': 'User not found'}, status=404)

    changed = False
    if 'role' in data and data['role'] in [c[0] for c in User.Role.choices]:
        u.role = data['role'] or None
        changed = True
    if 'status' in data and data['status'] in [c[0] for c in User.Status.choices]:
        u.status = data['status']
        changed = True
    if changed:
        u.save()
    return JsonResponse({'ok': True, 'user': {'id': u.id, 'username': u.username, 'role': u.role, 'status': u.status}})
