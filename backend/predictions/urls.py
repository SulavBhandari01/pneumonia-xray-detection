from django.urls import path
from . import views


urlpatterns = [
    path('', views.home_view, name='home'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('reports/', views.report_list, name='report_list'),
    path('reports/<int:pk>/', views.report_detail, name='report_detail'),
    path('reports/<int:pk>/pdf/', views.report_pdf, name='report_pdf'),
    # API endpoints for SPA
    path('api/upload/', views.api_upload, name='api_upload'),
    path('api/upload', views.api_upload),
    path('api/reports/', views.api_reports, name='api_reports'),
    path('api/reports', views.api_reports),
    path('api/reports/<int:pk>/', views.api_report_detail, name='api_report_detail'),
    path('api/reports/<int:pk>', views.api_report_detail),
    path('api/stats/reports/', views.api_report_stats, name='api_report_stats'),
    path('api/stats/reports', views.api_report_stats),
]
