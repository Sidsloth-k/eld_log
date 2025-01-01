"""
Admin configuration for trips app.
"""
from django.contrib import admin
from .models import Trip, TripStop, RouteSegment


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'driver', 'status', 'pickup_location', 'dropoff_location',
        'current_cycle_hours', 'total_distance_miles', 'created_at'
    ]
    list_filter = ['status', 'created_at', 'driver']
    search_fields = ['pickup_location', 'dropoff_location', 'driver__username']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']


@admin.register(TripStop)
class TripStopAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'trip', 'stop_type', 'name', 'sequence_order',
        'planned_arrival', 'planned_departure'
    ]
    list_filter = ['stop_type', 'trip__driver']
    search_fields = ['name', 'address', 'trip__pickup_location', 'trip__dropoff_location']
    ordering = ['trip', 'sequence_order']


@admin.register(RouteSegment)
class RouteSegmentAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'trip', 'sequence_order', 'distance_miles',
        'estimated_duration_hours'
    ]
    list_filter = ['trip__driver']
    search_fields = ['trip__pickup_location', 'trip__dropoff_location']
    ordering = ['trip', 'sequence_order']