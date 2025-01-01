"""
Admin configuration for eld_logs app.
"""
from django.contrib import admin
from .models import ELDLog, DutyStatusEntry, HoursOfServiceCalculation


@admin.register(ELDLog)
class ELDLogAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'driver', 'log_date', 'driver_name', 'carrier_name',
        'total_driving_hours', 'total_on_duty_hours', 'is_certified', 'created_at'
    ]
    list_filter = ['log_date', 'is_certified', 'driver', 'created_at']
    search_fields = ['driver_name', 'carrier_name', 'driver__username']
    readonly_fields = ['created_at', 'updated_at', 'total_driving_hours', 'total_on_duty_hours']
    ordering = ['-log_date', 'driver']
    
    def total_driving_hours(self, obj):
        return obj.total_driving_hours
    total_driving_hours.short_description = 'Driving Hours'
    
    def total_on_duty_hours(self, obj):
        return obj.total_on_duty_hours
    total_on_duty_hours.short_description = 'On Duty Hours'


@admin.register(DutyStatusEntry)
class DutyStatusEntryAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'eld_log', 'duty_status', 'start_time', 'end_time',
        'duration_hours', 'location', 'sequence_order'
    ]
    list_filter = ['duty_status', 'eld_log__driver', 'start_time']
    search_fields = ['eld_log__driver_name', 'location', 'remarks']
    ordering = ['eld_log', 'start_time']


@admin.register(HoursOfServiceCalculation)
class HoursOfServiceCalculationAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'eld_log', 'total_driving_hours', 'total_on_duty_hours',
        'hours_last_7_days', 'is_compliant', 'calculated_at'
    ]
    list_filter = ['has_daily_violation', 'has_weekly_violation', 'calculated_at']
    search_fields = ['eld_log__driver_name', 'violation_description']
    readonly_fields = ['calculated_at']
    ordering = ['-calculated_at']
    
    def is_compliant(self, obj):
        return obj.is_compliant
    is_compliant.boolean = True
    is_compliant.short_description = 'Compliant'