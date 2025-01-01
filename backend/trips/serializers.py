"""
Serializers for trips app.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()
from .models import Trip, TripStop, RouteSegment


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model."""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']
        read_only_fields = ['id']


class TripStopSerializer(serializers.ModelSerializer):
    """Serializer for TripStop model."""
    
    class Meta:
        model = TripStop
        fields = [
            'id', 'stop_type', 'name', 'address', 'lat', 'lng',
            'planned_arrival', 'actual_arrival', 'planned_departure', 
            'actual_departure', 'duration_minutes', 'notes', 'sequence_order'
        ]
        read_only_fields = ['id']


class RouteSegmentSerializer(serializers.ModelSerializer):
    """Serializer for RouteSegment model."""
    
    class Meta:
        model = RouteSegment
        fields = [
            'id', 'from_stop', 'to_stop', 'distance_miles', 
            'estimated_duration_hours', 'route_instructions', 
            'route_polyline', 'sequence_order'
        ]
        read_only_fields = ['id']


class TripListSerializer(serializers.ModelSerializer):
    """Serializer for Trip list view."""
    driver = UserSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Trip
        fields = [
            'id', 'driver', 'status', 'status_display', 'current_location',
            'pickup_location', 'dropoff_location', 'current_cycle_hours',
            'planned_start_time', 'actual_start_time', 'total_distance_miles',
            'estimated_duration_hours', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class TripDetailSerializer(serializers.ModelSerializer):
    """Serializer for Trip detail view."""
    driver = UserSerializer(read_only=True)
    stops = TripStopSerializer(many=True, read_only=True)
    route_segments = RouteSegmentSerializer(many=True, read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_long_trip = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Trip
        fields = [
            'id', 'driver', 'status', 'status_display', 'current_location',
            'pickup_location', 'dropoff_location', 'current_lat', 'current_lng',
            'pickup_lat', 'pickup_lng', 'dropoff_lat', 'dropoff_lng',
            'current_cycle_hours', 'planned_start_time', 'actual_start_time',
            'planned_end_time', 'actual_end_time', 'total_distance_miles',
            'estimated_duration_hours', 'is_long_trip', 'stops', 'route_segments',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TripCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new trips."""
    
    class Meta:
        model = Trip
        fields = [
            'current_location', 'pickup_location', 'dropoff_location',
            'current_cycle_hours', 'planned_start_time'
        ]
    
    def validate_current_cycle_hours(self, value):
        """Validate current cycle hours."""
        if value < 0:
            raise serializers.ValidationError("Current cycle hours cannot be negative.")
        if value > 70:
            raise serializers.ValidationError("Current cycle hours cannot exceed 70.")
        return value


class TripUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating trips."""
    
    class Meta:
        model = Trip
        fields = [
            'status', 'actual_start_time', 'actual_end_time',
            'total_distance_miles', 'estimated_duration_hours'
        ]
    
    def validate_status(self, value):
        """Validate status transitions."""
        if self.instance:
            valid_transitions = {
                'planned': ['in_progress', 'cancelled'],
                'in_progress': ['completed', 'cancelled'],
                'completed': [],
                'cancelled': []
            }
            
            if value not in valid_transitions.get(self.instance.status, []):
                raise serializers.ValidationError(
                    f"Cannot transition from {self.instance.status} to {value}"
                )
        return value


class TripStopCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating trip stops."""
    
    class Meta:
        model = TripStop
        fields = [
            'stop_type', 'name', 'address', 'lat', 'lng',
            'planned_arrival', 'planned_departure', 'duration_minutes',
            'notes', 'sequence_order'
        ]
    
    def validate_lat(self, value):
        """Validate latitude."""
        if not -90 <= value <= 90:
            raise serializers.ValidationError("Latitude must be between -90 and 90.")
        return value
    
    def validate_lng(self, value):
        """Validate longitude."""
        if not -180 <= value <= 180:
            raise serializers.ValidationError("Longitude must be between -180 and 180.")
        return value


class RouteSegmentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating route segments."""
    
    class Meta:
        model = RouteSegment
        fields = [
            'from_stop', 'to_stop', 'distance_miles', 'estimated_duration_hours',
            'route_instructions', 'route_polyline', 'sequence_order'
        ]
    
    def validate_distance_miles(self, value):
        """Validate distance."""
        if value <= 0:
            raise serializers.ValidationError("Distance must be greater than 0.")
        return value
    
    def validate_estimated_duration_hours(self, value):
        """Validate duration."""
        if value <= 0:
            raise serializers.ValidationError("Duration must be greater than 0.")
        return value
