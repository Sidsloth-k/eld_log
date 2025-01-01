"""
Serializers for ELD logs app.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model, authenticate
from trips.models import Trip
from .models import ELDLog, DutyStatusEntry, HoursOfServiceCalculation

User = get_user_model()


class DutyStatusEntrySerializer(serializers.ModelSerializer):
    """Serializer for DutyStatusEntry model."""
    duty_status_display = serializers.CharField(source='get_duty_status_display', read_only=True)
    
    class Meta:
        model = DutyStatusEntry
        fields = [
            'id', 'duty_status', 'duty_status_display', 'start_time', 'end_time',
            'duration_hours', 'location', 'location_description', 'remarks', 'sequence_order'
        ]
        read_only_fields = ['id', 'duration_hours']


class HoursOfServiceCalculationSerializer(serializers.ModelSerializer):
    """Serializer for HoursOfServiceCalculation model."""
    is_compliant = serializers.BooleanField(read_only=True)
    distance_savings_percentage = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    time_savings_percentage = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    
    class Meta:
        model = HoursOfServiceCalculation
        fields = [
            'id', 'total_driving_hours', 'total_on_duty_hours', 'total_off_duty_hours',
            'total_sleeper_berth_hours', 'hours_last_7_days', 'hours_available_tomorrow_70hr',
            'hours_last_5_days', 'hours_available_tomorrow_60hr', 'is_34_hour_rest_taken',
            'has_34_hour_rest_available', 'has_daily_violation', 'has_weekly_violation',
            'violation_description', 'is_compliant', 'distance_savings_percentage', 
            'time_savings_percentage', 'calculated_at'
        ]
        read_only_fields = ['id', 'calculated_at']


class ELDLogListSerializer(serializers.ModelSerializer):
    """Serializer for ELDLog list view."""
    driver_name = serializers.CharField(read_only=True)
    total_driving_hours = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    total_on_duty_hours = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    
    class Meta:
        model = ELDLog
        fields = [
            'id', 'trip', 'driver', 'log_date', 'driver_name', 'carrier_name',
            'total_driving_hours', 'total_on_duty_hours', 'is_certified',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ELDLogDetailSerializer(serializers.ModelSerializer):
    """Serializer for ELDLog detail view."""
    duty_entries = DutyStatusEntrySerializer(many=True, read_only=True)
    hos_calculation = HoursOfServiceCalculationSerializer(read_only=True)
    total_driving_hours = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    total_on_duty_hours = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    
    class Meta:
        model = ELDLog
        fields = [
            'id', 'trip', 'driver', 'log_date', 'driver_name', 'driver_license_number',
            'carrier_name', 'carrier_address', 'home_terminal_address',
            'truck_tractor_number', 'trailer_number', 'license_plate_state',
            'total_miles_driving_today', 'total_mileage_today', 'dvl_manifest_number',
            'shipper_commodity', 'remarks', 'is_certified', 'certified_at',
            'total_driving_hours', 'total_on_duty_hours', 'duty_entries', 'hos_calculation',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ELDLogCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating ELD logs."""
    
    class Meta:
        model = ELDLog
        fields = [
            'trip', 'log_date', 'driver_name', 'driver_license_number',
            'carrier_name', 'carrier_address', 'home_terminal_address',
            'truck_tractor_number', 'trailer_number', 'license_plate_state',
            'total_miles_driving_today', 'total_mileage_today', 'dvl_manifest_number',
            'shipper_commodity', 'remarks'
        ]
    
    def validate_log_date(self, value):
        """Validate log date is not in the future."""
        from django.utils import timezone
        if value > timezone.now().date():
            raise serializers.ValidationError("Log date cannot be in the future.")
        return value


class DutyStatusEntryCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating duty status entries."""
    
    class Meta:
        model = DutyStatusEntry
        fields = [
            'duty_status', 'start_time', 'end_time', 'location',
            'location_description', 'remarks', 'sequence_order'
        ]
    
    def validate(self, data):
        """Validate duty status entry."""
        start_time = data.get('start_time')
        end_time = data.get('end_time')
        
        if start_time and end_time and start_time >= end_time:
            raise serializers.ValidationError("End time must be after start time.")
        
        return data


class ELDLogCertifySerializer(serializers.Serializer):
    """Serializer for certifying ELD logs."""
    is_certified = serializers.BooleanField()
    
    def validate_is_certified(self, value):
        """Validate certification status."""
        if not value:
            raise serializers.ValidationError("Cannot uncertify an ELD log.")
        return value


class HoursOfServiceCalculationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating HOS calculations."""
    
    class Meta:
        model = HoursOfServiceCalculation
        fields = [
            'total_driving_hours', 'total_on_duty_hours', 'total_off_duty_hours',
            'total_sleeper_berth_hours', 'hours_last_7_days', 'hours_available_tomorrow_70hr',
            'hours_last_5_days', 'hours_available_tomorrow_60hr', 'is_34_hour_rest_taken',
            'has_34_hour_rest_available', 'has_daily_violation', 'has_weekly_violation',
            'violation_description'
        ]
    
    def validate_total_driving_hours(self, value):
        """Validate total driving hours."""
        if value < 0:
            raise serializers.ValidationError("Total driving hours cannot be negative.")
        if value > 11:
            raise serializers.ValidationError("Total driving hours cannot exceed 11 per day.")
        return value
    
    def validate_hours_last_7_days(self, value):
        """Validate hours in last 7 days."""
        if value < 0:
            raise serializers.ValidationError("Hours in last 7 days cannot be negative.")
        if value > 70:
            raise serializers.ValidationError("Hours in last 7 days cannot exceed 70.")
        return value


class ELDLogPDFSerializer(serializers.Serializer):
    """Serializer for ELD log PDF generation."""
    include_signature = serializers.BooleanField(default=True)
    include_remarks = serializers.BooleanField(default=True)
    format = serializers.ChoiceField(choices=['pdf', 'html'], default='pdf')
    
    def validate_format(self, value):
        """Validate output format."""
        if value not in ['pdf', 'html']:
            raise serializers.ValidationError("Format must be either 'pdf' or 'html'.")
        return value


# User Management Serializers

class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'password', 'password_confirm', 'first_name', 'last_name',
            'role', 'employee_id', 'phone_number', 'license_number', 'license_state',
            'carrier_name', 'carrier_address', 'home_terminal_address'
        ]
        extra_kwargs = {
            'password': {'write_only': True},
            'password_confirm': {'write_only': True}
        }
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match.")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password, **validated_data)
        return user


class UserLoginSerializer(serializers.Serializer):
    """Serializer for user login."""
    username = serializers.CharField()
    password = serializers.CharField()
    
    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')
        
        if username and password:
            # Try to authenticate with username first
            user = authenticate(username=username, password=password)
            
            # If username authentication fails, try email
            if not user:
                try:
                    user_obj = User.objects.get(email=username)
                    user = authenticate(username=user_obj.username, password=password)
                except User.DoesNotExist:
                    pass
            
            if not user:
                raise serializers.ValidationError('Invalid credentials.')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled.')
            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError('Must include username and password.')


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for user profile."""
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'role', 'role_display',
            'employee_id', 'phone_number', 'license_number', 'license_state',
            'carrier_name', 'carrier_address', 'home_terminal_address', 'date_joined'
        ]
        read_only_fields = ['id', 'username', 'date_joined']


class FleetManagerSerializer(serializers.ModelSerializer):
    """Serializer for fleet manager information."""
    managed_drivers_count = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'first_name', 'last_name', 'email',
            'managed_drivers_count'
        ]
    
    def get_managed_drivers_count(self, obj):
        return obj.managed_drivers.count()


class DriverListSerializer(serializers.ModelSerializer):
    """Serializer for driver list."""
    full_name = serializers.SerializerMethodField()
    recent_logs_count = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'first_name', 'last_name', 'email',
            'employee_id', 'phone_number', 'license_number', 'license_state',
            'full_name', 'recent_logs_count', 'date_joined'
        ]
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    
    def get_recent_logs_count(self, obj):
        return obj.eld_logs.count()
