"""
Admin configuration for route_planning app.
"""
from django.contrib import admin
from .models import RoutePlan, RestStop, FuelStop, RouteOptimization


@admin.register(RoutePlan)
class RoutePlanAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'trip', 'status', 'total_distance_miles', 'total_duration_hours',
        'fuel_stops_planned', 'rest_stops_planned', 'created_at'
    ]
    list_filter = ['status', 'trip__driver', 'created_at']
    search_fields = ['trip__pickup_location', 'trip__dropoff_location']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']


@admin.register(RestStop)
class RestStopAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'route_plan', 'rest_type', 'name', 'sequence_order',
        'planned_arrival_time', 'is_mandatory'
    ]
    list_filter = ['rest_type', 'is_mandatory', 'route_plan__trip__driver']
    search_fields = ['name', 'address', 'route_plan__trip__pickup_location']
    ordering = ['route_plan', 'sequence_order']


@admin.register(FuelStop)
class FuelStopAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'route_plan', 'station_name', 'brand', 'sequence_order',
        'planned_arrival_time', 'has_diesel'
    ]
    list_filter = ['has_diesel', 'has_restrooms', 'has_restaurant', 'route_plan__trip__driver']
    search_fields = ['station_name', 'address', 'route_plan__trip__pickup_location']
    ordering = ['route_plan', 'sequence_order']


@admin.register(RouteOptimization)
class RouteOptimizationAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'route_plan', 'optimization_type', 'distance_savings_miles',
        'time_savings_hours', 'is_hos_compliant', 'optimized_at'
    ]
    list_filter = ['optimization_type', 'is_hos_compliant', 'optimized_at']
    search_fields = ['route_plan__trip__pickup_location', 'violations']
    readonly_fields = ['optimized_at']
    ordering = ['-optimized_at']
    
    def is_hos_compliant(self, obj):
        return obj.is_hos_compliant
    is_hos_compliant.boolean = True
    is_hos_compliant.short_description = 'HOS Compliant'