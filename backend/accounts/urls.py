from django.urls import path
from django.contrib.auth import views as auth_views
from . import views


urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('pending/', views.pending_view, name='pending_approval'),
    # API endpoints for SPA
    path('api/csrf/', views.csrf_token_view, name='csrf_token'),
    path('api/login/', views.api_login, name='api_login'),
    path('api/login', views.api_login),  # accept without trailing slash
    path('api/logout/', views.api_logout, name='api_logout'),
    path('api/logout', views.api_logout),
    path('api/me/', views.api_me, name='api_me'),
    path('api/me', views.api_me),
    path('api/register/', views.api_register, name='api_register'),
    path('api/register', views.api_register),
    path('api/patients/', views.api_patients, name='api_patients'),
    path('api/patients', views.api_patients),
    path('api/users/', views.api_users, name='api_users'),
    path('api/users', views.api_users),
    path('api/users/<int:user_id>/update/', views.api_user_update, name='api_user_update'),
    path('api/users/<int:user_id>/update', views.api_user_update),
    # Password reset (Django auth views)
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='accounts/password_reset_form.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='accounts/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='accounts/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='accounts/password_reset_complete.html'), name='password_reset_complete'),
]
