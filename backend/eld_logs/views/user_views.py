"""
User management views for ELD Log Project.
"""
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework_simplejwt.exceptions import TokenError
from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from django.db.models import Q
from ..models import User
from ..serializers import (
    UserRegistrationSerializer, UserLoginSerializer, UserProfileSerializer,
    FleetManagerSerializer, DriverListSerializer
)
from ..permissions import IsFleetManagerOrAdmin, CanManageDriver


class UserRegistrationView(generics.CreateAPIView):
    """
    User registration endpoint.
    """
    permission_classes = [AllowAny]
    serializer_class = UserRegistrationSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': UserProfileSerializer(user).data,
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'message': 'User registered successfully'
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserLoginView(generics.GenericAPIView):
    """
    User login endpoint.
    """
    permission_classes = [AllowAny]
    serializer_class = UserLoginSerializer
    
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': UserProfileSerializer(user).data,
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'message': 'Login successful'
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    User profile management.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = UserProfileSerializer
    
    def get_object(self):
        return self.request.user


class DriverListView(generics.ListCreateAPIView):
    """
    List all drivers or create a new driver.
    """
    permission_classes = [IsFleetManagerOrAdmin]
    serializer_class = UserRegistrationSerializer
    
    def get_queryset(self):
        """Filter drivers based on user role."""
        user = self.request.user
        if user.is_admin:
            # Admin sees all drivers
            return User.objects.filter(role='driver')
        else:
            # Fleet manager sees only assigned drivers
            return user.managed_drivers.all()
    
    def perform_create(self, serializer):
        """Create a new driver user."""
        user = serializer.save(role='driver')
        # If current user is fleet manager, assign the new driver to them
        if self.request.user.is_fleet_manager:
            self.request.user.managed_drivers.add(user)




class FleetManagerDashboardView(generics.GenericAPIView):
    """
    Fleet manager dashboard with overview statistics.
    """
    permission_classes = [IsFleetManagerOrAdmin]
    
    def get(self, request, *args, **kwargs):
        user = request.user
        
        # Get managed drivers
        if user.is_admin:
            managed_drivers = User.objects.filter(role='driver')
        else:
            managed_drivers = user.managed_drivers.filter(role='driver')
        
        # Get statistics
        total_drivers = managed_drivers.count()
        
        # Get recent ELD logs
        from ..models import ELDLog
        recent_logs = ELDLog.objects.filter(
            driver__in=managed_drivers
        ).order_by('-created_at')[:10]
        
        # Get compliance statistics
        compliant_logs = ELDLog.objects.filter(
            driver__in=managed_drivers,
            hos_calculation__is_compliant=True
        ).count()
        
        total_logs = ELDLog.objects.filter(
            driver__in=managed_drivers
        ).count()
        
        compliance_rate = (compliant_logs / total_logs * 100) if total_logs > 0 else 0
        
        # Get active trips
        from trips.models import Trip
        active_trips = Trip.objects.filter(
            driver__in=managed_drivers,
            status='in_progress'
        ).count()
        
        return Response({
            'total_drivers': total_drivers,
            'active_trips': active_trips,
            'total_logs': total_logs,
            'compliant_logs': compliant_logs,
            'compliance_rate': round(compliance_rate, 2),
            'recent_logs': [
                {
                    'id': log.id,
                    'driver_name': log.driver_name,
                    'log_date': log.log_date,
                    'is_certified': log.is_certified,
                    'total_driving_hours': float(log.total_driving_hours)
                }
                for log in recent_logs
            ]
        })


@api_view(['POST'])
@permission_classes([IsFleetManagerOrAdmin])
def assign_driver_to_fleet_manager(request, driver_id):
    """
    Assign a driver to a fleet manager.
    """
    driver = get_object_or_404(User, id=driver_id, role='driver')
    fleet_manager = request.user
    
    if not fleet_manager.is_fleet_manager and not fleet_manager.is_admin:
        return Response(
            {'error': 'Only fleet managers can assign drivers'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    fleet_manager.managed_drivers.add(driver)
    
    return Response({
        'message': f'Driver {driver.get_full_name()} assigned to fleet manager {fleet_manager.get_full_name()}'
    })


@api_view(['DELETE'])
@permission_classes([IsFleetManagerOrAdmin])
def unassign_driver_from_fleet_manager(request, driver_id):
    """
    Unassign a driver from a fleet manager.
    """
    driver = get_object_or_404(User, id=driver_id, role='driver')
    fleet_manager = request.user
    
    if not fleet_manager.is_fleet_manager and not fleet_manager.is_admin:
        return Response(
            {'error': 'Only fleet managers can unassign drivers'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    fleet_manager.managed_drivers.remove(driver)
    
    return Response({
        'message': f'Driver {driver.get_full_name()} unassigned from fleet manager {fleet_manager.get_full_name()}'
    })


@api_view(['GET'])
@permission_classes([IsFleetManagerOrAdmin])
def driver_eld_logs(request, driver_id):
    """
    Get all ELD logs for a specific driver.
    """
    driver = get_object_or_404(User, id=driver_id, role='driver')
    fleet_manager = request.user
    
    # Check if fleet manager can manage this driver
    if not fleet_manager.can_manage_driver(driver) and not fleet_manager.is_admin:
        return Response(
            {'error': 'You cannot view logs for this driver'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    from ..models import ELDLog
    eld_logs = ELDLog.objects.filter(driver=driver).order_by('-log_date')
    
    # Apply filters
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    
    if start_date:
        eld_logs = eld_logs.filter(log_date__gte=start_date)
    if end_date:
        eld_logs = eld_logs.filter(log_date__lte=end_date)
    
    # Serialize logs
    from ..serializers import ELDLogListSerializer
    serializer = ELDLogListSerializer(eld_logs, many=True)
    
    return Response({
        'driver': {
            'id': driver.id,
            'name': driver.get_full_name(),
            'employee_id': driver.employee_id
        },
        'logs': serializer.data,
        'total_logs': eld_logs.count()
    })


@api_view(['GET'])
@permission_classes([IsFleetManagerOrAdmin])
def driver_statistics(request, driver_id):
    """
    Get statistics for a specific driver.
    """
    driver = get_object_or_404(User, id=driver_id, role='driver')
    fleet_manager = request.user
    
    # Check if fleet manager can manage this driver
    if not fleet_manager.can_manage_driver(driver) and not fleet_manager.is_admin:
        return Response(
            {'error': 'You cannot view statistics for this driver'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    from ..models import ELDLog
    eld_logs = ELDLog.objects.filter(driver=driver)
    
    # Calculate statistics
    total_logs = eld_logs.count()
    certified_logs = eld_logs.filter(is_certified=True).count()
    
    # Calculate total hours
    total_driving_hours = sum(log.total_driving_hours for log in eld_logs)
    total_on_duty_hours = sum(log.total_on_duty_hours for log in eld_logs)
    
    # Calculate compliance
    compliant_logs = eld_logs.filter(hos_calculation__is_compliant=True).count()
    compliance_rate = (compliant_logs / total_logs * 100) if total_logs > 0 else 0
    
    # Get recent activity
    recent_logs = eld_logs.order_by('-log_date')[:5]
    
    return Response({
        'driver': {
            'id': driver.id,
            'name': driver.get_full_name(),
            'employee_id': driver.employee_id
        },
        'statistics': {
            'total_logs': total_logs,
            'certified_logs': certified_logs,
            'total_driving_hours': float(total_driving_hours),
            'total_on_duty_hours': float(total_on_duty_hours),
            'compliant_logs': compliant_logs,
            'compliance_rate': round(compliance_rate, 2),
            'certification_rate': round((certified_logs / total_logs * 100) if total_logs > 0 else 0, 2)
        },
        'recent_logs': [
            {
                'id': log.id,
                'log_date': log.log_date,
                'is_certified': log.is_certified,
                'total_driving_hours': float(log.total_driving_hours)
            }
            for log in recent_logs
        ]
    })


class TokenRefreshView(generics.GenericAPIView):
    """
    JWT Token refresh endpoint.
    """
    permission_classes = [AllowAny]
    
    def post(self, request, *args, **kwargs):
        refresh_token = request.data.get('refresh')
        if not refresh_token:
            return Response({'error': 'Refresh token is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            refresh = RefreshToken(refresh_token)
            access_token = refresh.access_token
            return Response({
                'access': str(access_token),
                'message': 'Token refreshed successfully'
            })
        except TokenError:
            return Response({'error': 'Invalid refresh token'}, status=status.HTTP_401_UNAUTHORIZED)


class LogoutView(generics.GenericAPIView):
    """
    JWT Token logout endpoint.
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request, *args, **kwargs):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                # Blacklist the token
                token.blacklist()
            return Response({'message': 'Logout successful'})
        except TokenError:
            return Response({'error': 'Invalid refresh token'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            # If blacklist fails, just return success (token will expire anyway)
            return Response({'message': 'Logout successful'})
