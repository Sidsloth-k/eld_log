"""
Custom permissions for ELD Log application.
"""
from rest_framework import permissions


class IsDriverOrFleetManager(permissions.BasePermission):
    """
    Custom permission to only allow drivers and fleet managers to access ELD logs.
    """
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            (request.user.is_driver or request.user.is_fleet_manager or request.user.is_admin)
        )


class IsFleetManagerOrAdmin(permissions.BasePermission):
    """
    Custom permission to only allow fleet managers and admins to access all driver data.
    """
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            (request.user.is_fleet_manager or request.user.is_admin)
        )


class CanManageDriver(permissions.BasePermission):
    """
    Custom permission to check if user can manage a specific driver.
    """
    
    def has_object_permission(self, request, view, obj):
        # Admin can manage everything
        if request.user.is_admin:
            return True
        
        # Fleet managers can manage their assigned drivers
        if request.user.is_fleet_manager:
            if hasattr(obj, 'driver'):
                return request.user.can_manage_driver(obj.driver)
            elif hasattr(obj, 'user'):
                return request.user.can_manage_driver(obj.user)
            elif obj == request.user:
                return True
        
        # Drivers can only manage their own data
        if request.user.is_driver:
            if hasattr(obj, 'driver'):
                return obj.driver == request.user
            elif hasattr(obj, 'user'):
                return obj.user == request.user
            elif obj == request.user:
                return True
        
        return False


class CanViewAllLogs(permissions.BasePermission):
    """
    Custom permission to check if user can view all driver logs.
    """
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.can_view_all_logs()
        )


class CanEditELDLog(permissions.BasePermission):
    """
    Custom permission to check if user can edit an ELD log based on time and role.
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Admins and fleet managers can always edit
        if request.user.is_admin or request.user.is_fleet_manager:
            return True
        
        # Drivers can only edit their own logs within 24 hours
        if request.user.is_driver:
            if hasattr(obj, 'driver') and obj.driver == request.user:
                from django.utils import timezone
                from datetime import timedelta
                
                # Check if log was created within 24 hours
                time_since_creation = timezone.now() - obj.created_at
                return time_since_creation <= timedelta(hours=24)
        
        return False



