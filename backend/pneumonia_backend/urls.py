from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from accounts.views import logout_view

urlpatterns = [
    # Make root route perform logout, instead of the previous home page
    path('', logout_view, name='root_logout'),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('', include('predictions.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
