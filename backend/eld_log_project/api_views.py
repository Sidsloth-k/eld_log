"""
API root views for ELD Log Project.
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.http import JsonResponse


@api_view(['GET'])
@permission_classes([AllowAny])
def api_root(request):
    """
    API root endpoint with available endpoints.
    """
    return Response({
        'message': 'ELD Log Project API',
        'version': '1.0.0',
        'status': 'active',
        'endpoints': {
            'trips': {
                'list': '/api/trips/',
                'detail': '/api/trips/{id}/',
                'stops': '/api/trips/{id}/stops/',
                'segments': '/api/trips/{id}/segments/',
                'calculations': '/api/trips/{id}/calculations/',
                'search': '/api/trips/search/',
                'statistics': '/api/trips/statistics/',
            },
            'eld_logs': {
                'list': '/api/eld-logs/',
                'detail': '/api/eld-logs/{id}/',
                'entries': '/api/eld-logs/{id}/entries/',
                'pdf': '/api/eld-logs/{id}/pdf/',
            },
            'route_planning': {
                'list': '/api/route-plans/',
                'detail': '/api/route-plans/{id}/',
                'optimize': '/api/route-plans/{id}/optimize/',
            },
            'authentication': {
                'login': '/api/auth/login/',
                'logout': '/api/auth/logout/',
                'register': '/api/auth/register/',
            }
        },
        'documentation': '/api/docs/',
        'admin': '/admin/',
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def homepage(request):
    """
    Homepage with project information and quick links.
    """
    from django.template.response import TemplateResponse
    
    context = {
        'title': 'ELD Log Project',
        'version': '1.0.0',
        'description': 'Electronic Logging Device (ELD) Management System',
        'features': [
            'Trip Planning and Management',
            'ELD Log Generation and Compliance',
            'Route Optimization',
            'Hours of Service (HOS) Calculations',
            'Real-time Status Tracking',
            'PDF Report Generation'
        ],
        'api_endpoints': {
            'api_root': '/api/',
            'health_check': '/api/health/',
            'server_info': '/api/info/',
            'trips': '/api/trips/',
            'eld_logs': '/api/eld-logs/',
            'route_planning': '/api/route-planning/',
            'admin': '/admin/',
        }
    }
    
    return TemplateResponse(request, 'homepage.html', context)


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """
    Health check endpoint.
    """
    return Response({
        'status': 'healthy',
        'message': 'ELD Log Project API is running',
        'database': 'connected',
        'version': '1.0.0'
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def server_info(request):
    """
    Server information endpoint.
    """
    from django.conf import settings
    from django.db import connection
    import django
    import sys
    import platform
    
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT version()")
            db_version = cursor.fetchone()[0]
    except Exception as e:
        db_version = f"Error: {str(e)}"
    
    return Response({
        'server': {
            'django_version': django.get_version(),
            'python_version': sys.version,
            'platform': platform.platform(),
            'debug': settings.DEBUG,
            'database': {
                'engine': settings.DATABASES['default']['ENGINE'],
                'name': settings.DATABASES['default']['NAME'],
                'version': db_version,
            }
        },
        'environment': {
            'host': request.get_host(),
            'method': request.method,
            'user_agent': request.META.get('HTTP_USER_AGENT', 'Unknown'),
        }
    })
