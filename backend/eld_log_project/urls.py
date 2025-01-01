"""
URL configuration for ELD Log Project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from .api_views import api_root, health_check, server_info, homepage

urlpatterns = [
    # Homepage
    path('', homepage, name='homepage'),
    
    # Admin
    path('admin/', admin.site.urls),
    
    # API Root
    path('api/', api_root, name='api-root'),
    path('api/health/', health_check, name='health-check'),
    path('api/info/', server_info, name='server-info'),
    
    # App URLs
    path('api/trips/', include('trips.urls')),
    path('api/eld-logs/', include('eld_logs.urls')),
    path('api/route-planning/', include('route_planning.urls')),
    
    # API Documentation (placeholder)
    path('api/docs/', api_root, name='api-docs'),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)