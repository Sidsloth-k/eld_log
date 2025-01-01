"""
Serializers for route planning app.
"""
from rest_framework import serializers
from trips.models import Trip
from .models import RoutePlan, RestStop, FuelStop, RouteOptimization


class RestStopSerializer(serializers.ModelSerializer):
    """Serializer for RestStop model."""
    rest_type_display = serializers.CharField(source='get_rest_type_display', read_only=True)
    
    class Meta:
        model = RestStop
        fields = [
            'id', 'rest_type', 'rest_type_display', 'name', 'address', 'lat', 'lng',
            'planned_arrival_time', 'planned_departure_time', 'duration_minutes',
            'distance_from_previous_miles', 'cumulative_distance_miles', 'amenities',
            'is_mandatory', 'notes', 'sequence_order'
        ]
        read_only_fields = ['id']


class FuelStopSerializer(serializers.ModelSerializer):
    """Serializer for FuelStop model."""
    
    class Meta:
        model = FuelStop
        fields = [
            'id', 'station_name', 'brand', 'address', 'lat', 'lng',
            'planned_arrival_time', 'planned_departure_time', 'duration_minutes',
            'distance_from_previous_miles', 'cumulative_distance_miles',
            'estimated_fuel_needed_gallons', 'fuel_price_per_gallon',
            'has_diesel', 'has_restrooms', 'has_restaurant', 'has_parking',
            'sequence_order'
        ]
        read_only_fields = ['id']


class RouteOptimizationSerializer(serializers.ModelSerializer):
    """Serializer for RouteOptimization model."""
    optimization_type_display = serializers.CharField(source='get_optimization_type_display', read_only=True)
    distance_savings_percentage = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    time_savings_percentage = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    
    class Meta:
        model = RouteOptimization
        fields = [
            'id', 'optimization_type', 'optimization_type_display',
            'original_distance_miles', 'optimized_distance_miles', 'distance_savings_miles',
            'original_duration_hours', 'optimized_duration_hours', 'time_savings_hours',
            'distance_savings_percentage', 'time_savings_percentage', 'settings_used',
            'is_hos_compliant', 'violations', 'optimized_at'
        ]
        read_only_fields = ['id', 'optimized_at']


class RoutePlanListSerializer(serializers.ModelSerializer):
    """Serializer for RoutePlan list view."""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    estimated_fuel_stops = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = RoutePlan
        fields = [
            'id', 'trip', 'status', 'status_display', 'total_distance_miles',
            'total_duration_hours', 'fuel_stops_planned', 'rest_stops_planned',
            'estimated_fuel_stops', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class RoutePlanDetailSerializer(serializers.ModelSerializer):
    """Serializer for RoutePlan detail view."""
    rest_stops = RestStopSerializer(many=True, read_only=True)
    fuel_stops = FuelStopSerializer(many=True, read_only=True)
    optimizations = RouteOptimizationSerializer(many=True, read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    estimated_fuel_stops = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = RoutePlan
        fields = [
            'id', 'trip', 'status', 'status_display', 'total_distance_miles',
            'total_duration_hours', 'total_duration_minutes', 'route_polyline',
            'route_summary', 'avoid_tolls', 'avoid_highways', 'optimize_for_time',
            'fuel_stops_planned', 'fuel_stop_interval_miles', 'rest_stops_planned',
            'mandatory_rest_stops', 'estimated_fuel_stops', 'rest_stops', 'fuel_stops',
            'optimizations', 'created_at', 'updated_at', 'planned_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class RoutePlanCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating route plans."""
    
    class Meta:
        model = RoutePlan
        fields = [
            'trip', 'avoid_tolls', 'avoid_highways', 'optimize_for_time',
            'fuel_stop_interval_miles'
        ]
    
    def validate_fuel_stop_interval_miles(self, value):
        """Validate fuel stop interval."""
        if value <= 0:
            raise serializers.ValidationError("Fuel stop interval must be greater than 0.")
        if value > 2000:
            raise serializers.ValidationError("Fuel stop interval cannot exceed 2000 miles.")
        return value


class RestStopCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating rest stops."""
    
    class Meta:
        model = RestStop
        fields = [
            'rest_type', 'name', 'address', 'lat', 'lng', 'planned_arrival_time',
            'planned_departure_time', 'duration_minutes', 'amenities', 'is_mandatory',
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
    
    def validate(self, data):
        """Validate rest stop timing."""
        arrival_time = data.get('planned_arrival_time')
        departure_time = data.get('planned_departure_time')
        duration = data.get('duration_minutes', 0)
        
        if arrival_time and departure_time and arrival_time >= departure_time:
            raise serializers.ValidationError("Departure time must be after arrival time.")
        
        if arrival_time and departure_time and duration:
            calculated_duration = (departure_time - arrival_time).total_seconds() / 60
            if abs(calculated_duration - duration) > 5:  # Allow 5 minute tolerance
                raise serializers.ValidationError(
                    "Duration does not match arrival and departure times."
                )
        
        return data


class FuelStopCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating fuel stops."""
    
    class Meta:
        model = FuelStop
        fields = [
            'station_name', 'brand', 'address', 'lat', 'lng', 'planned_arrival_time',
            'planned_departure_time', 'duration_minutes', 'estimated_fuel_needed_gallons',
            'fuel_price_per_gallon', 'has_diesel', 'has_restrooms', 'has_restaurant',
            'has_parking', 'sequence_order'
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
    
    def validate_estimated_fuel_needed_gallons(self, value):
        """Validate fuel amount."""
        if value is not None and value <= 0:
            raise serializers.ValidationError("Fuel amount must be greater than 0.")
        return value
    
    def validate_fuel_price_per_gallon(self, value):
        """Validate fuel price."""
        if value is not None and value <= 0:
            raise serializers.ValidationError("Fuel price must be greater than 0.")
        return value


class RouteOptimizationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating route optimizations."""
    
    class Meta:
        model = RouteOptimization
        fields = [
            'route_plan', 'optimization_type', 'original_distance_miles',
            'optimized_distance_miles', 'original_duration_hours',
            'optimized_duration_hours', 'settings_used', 'is_hos_compliant',
            'violations'
        ]
    
    def validate_original_distance_miles(self, value):
        """Validate original distance."""
        if value <= 0:
            raise serializers.ValidationError("Original distance must be greater than 0.")
        return value
    
    def validate_optimized_distance_miles(self, value):
        """Validate optimized distance."""
        if value <= 0:
            raise serializers.ValidationError("Optimized distance must be greater than 0.")
        return value
    
    def validate(self, data):
        """Validate optimization data."""
        original_distance = data.get('original_distance_miles')
        optimized_distance = data.get('optimized_distance_miles')
        original_duration = data.get('original_duration_hours')
        optimized_duration = data.get('optimized_duration_hours')
        
        if original_distance and optimized_distance and optimized_distance > original_distance * 1.5:
            raise serializers.ValidationError(
                "Optimized distance seems unreasonably longer than original."
            )
        
        if original_duration and optimized_duration and optimized_duration > original_duration * 1.5:
            raise serializers.ValidationError(
                "Optimized duration seems unreasonably longer than original."
            )
        
        return data


class RoutePlanOptimizeSerializer(serializers.Serializer):
    """Serializer for route optimization requests."""
    optimization_type = serializers.ChoiceField(choices=[
        ('time', 'Time Optimization'),
        ('distance', 'Distance Optimization'),
        ('fuel', 'Fuel Optimization'),
        ('hos_compliant', 'HOS Compliant'),
    ])
    avoid_tolls = serializers.BooleanField(default=False)
    avoid_highways = serializers.BooleanField(default=False)
    max_daily_hours = serializers.DecimalField(max_digits=5, decimal_places=2, default=11)
    fuel_stop_interval = serializers.IntegerField(default=1000)
    
    def validate_max_daily_hours(self, value):
        """Validate maximum daily hours."""
        if value <= 0:
            raise serializers.ValidationError("Maximum daily hours must be greater than 0.")
        if value > 11:
            raise serializers.ValidationError("Maximum daily hours cannot exceed 11.")
        return value
    
    def validate_fuel_stop_interval(self, value):
        """Validate fuel stop interval."""
        if value <= 0:
            raise serializers.ValidationError("Fuel stop interval must be greater than 0.")
        if value > 2000:
            raise serializers.ValidationError("Fuel stop interval cannot exceed 2000 miles.")
        return value
