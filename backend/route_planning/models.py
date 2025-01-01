"""
Route planning models for ELD Log Project.
"""
from django.db import models
from trips.models import Trip


class RoutePlan(models.Model):
    """
    Model representing a planned route for a trip.
    """
    ROUTE_STATUS_CHOICES = [
        ('planning', 'Planning'),
        ('planned', 'Planned'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    trip = models.OneToOneField(Trip, on_delete=models.CASCADE, related_name='route_plan')
    status = models.CharField(max_length=20, choices=ROUTE_STATUS_CHOICES, default='planning')
    
    # Route information
    total_distance_miles = models.DecimalField(max_digits=8, decimal_places=2)
    total_duration_hours = models.DecimalField(max_digits=5, decimal_places=2)
    total_duration_minutes = models.PositiveIntegerField()
    
    # Route optimization settings
    avoid_tolls = models.BooleanField(default=False)
    avoid_highways = models.BooleanField(default=False)
    optimize_for_time = models.BooleanField(default=True)
    
    # Route data
    route_polyline = models.TextField(blank=True, help_text="Encoded polyline for map display")
    route_summary = models.TextField(blank=True)
    
    # Fuel stops planning
    fuel_stops_planned = models.PositiveIntegerField(default=0)
    fuel_stop_interval_miles = models.PositiveIntegerField(default=1000)
    
    # Rest stops planning
    rest_stops_planned = models.PositiveIntegerField(default=0)
    mandatory_rest_stops = models.PositiveIntegerField(default=0)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    planned_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Route Plan'
        verbose_name_plural = 'Route Plans'
    
    def __str__(self):
        return f"Route Plan - {self.trip}"
    
    @property
    def estimated_fuel_stops(self):
        """Calculate estimated number of fuel stops needed."""
        if self.total_distance_miles and self.fuel_stop_interval_miles:
            return int(self.total_distance_miles / self.fuel_stop_interval_miles)
        return 0


class RestStop(models.Model):
    """
    Model representing planned rest stops along a route.
    """
    REST_TYPE_CHOICES = [
        ('mandatory_10hr', 'Mandatory 10-Hour Rest'),
        ('mandatory_30min', 'Mandatory 30-Minute Break'),
        ('meal_break', 'Meal Break'),
        ('fuel_break', 'Fuel Stop'),
        ('sleeper_berth', 'Sleeper Berth'),
        ('other', 'Other'),
    ]
    
    route_plan = models.ForeignKey(RoutePlan, on_delete=models.CASCADE, related_name='rest_stops')
    rest_type = models.CharField(max_length=20, choices=REST_TYPE_CHOICES)
    
    # Location information
    name = models.CharField(max_length=255)
    address = models.TextField()
    lat = models.DecimalField(max_digits=9, decimal_places=6)
    lng = models.DecimalField(max_digits=9, decimal_places=6)
    
    # Timing information
    planned_arrival_time = models.DateTimeField()
    planned_departure_time = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField()
    
    # Distance from previous stop
    distance_from_previous_miles = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    cumulative_distance_miles = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    
    # Stop details
    amenities = models.TextField(blank=True, help_text="Available amenities at the stop")
    is_mandatory = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    
    # Sequence in the route
    sequence_order = models.PositiveIntegerField(default=1)
    
    class Meta:
        ordering = ['route_plan', 'sequence_order']
        unique_together = ['route_plan', 'sequence_order']
    
    def __str__(self):
        return f"{self.route_plan} - {self.name} ({self.rest_type})"


class FuelStop(models.Model):
    """
    Model representing planned fuel stops along a route.
    """
    route_plan = models.ForeignKey(RoutePlan, on_delete=models.CASCADE, related_name='fuel_stops')
    
    # Location information
    station_name = models.CharField(max_length=255)
    brand = models.CharField(max_length=100, blank=True)
    address = models.TextField()
    lat = models.DecimalField(max_digits=9, decimal_places=6)
    lng = models.DecimalField(max_digits=9, decimal_places=6)
    
    # Timing information
    planned_arrival_time = models.DateTimeField()
    planned_departure_time = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(default=30)
    
    # Distance information
    distance_from_previous_miles = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    cumulative_distance_miles = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    
    # Fuel information
    estimated_fuel_needed_gallons = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    fuel_price_per_gallon = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    # Station details
    has_diesel = models.BooleanField(default=True)
    has_restrooms = models.BooleanField(default=True)
    has_restaurant = models.BooleanField(default=False)
    has_parking = models.BooleanField(default=True)
    
    # Sequence in the route
    sequence_order = models.PositiveIntegerField(default=1)
    
    class Meta:
        ordering = ['route_plan', 'sequence_order']
        unique_together = ['route_plan', 'sequence_order']
    
    def __str__(self):
        return f"{self.route_plan} - {self.station_name}"


class RouteOptimization(models.Model):
    """
    Model for storing route optimization results and settings.
    """
    OPTIMIZATION_TYPE_CHOICES = [
        ('time', 'Time Optimization'),
        ('distance', 'Distance Optimization'),
        ('fuel', 'Fuel Optimization'),
        ('hos_compliant', 'HOS Compliant'),
    ]
    
    route_plan = models.ForeignKey(RoutePlan, on_delete=models.CASCADE, related_name='optimizations')
    optimization_type = models.CharField(max_length=20, choices=OPTIMIZATION_TYPE_CHOICES)
    
    # Optimization results
    original_distance_miles = models.DecimalField(max_digits=8, decimal_places=2)
    optimized_distance_miles = models.DecimalField(max_digits=8, decimal_places=2)
    distance_savings_miles = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    
    original_duration_hours = models.DecimalField(max_digits=5, decimal_places=2)
    optimized_duration_hours = models.DecimalField(max_digits=5, decimal_places=2)
    time_savings_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Optimization settings used
    settings_used = models.JSONField(default=dict)
    
    # Results
    is_hos_compliant = models.BooleanField(default=True)
    violations = models.TextField(blank=True)
    
    # Metadata
    optimized_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-optimized_at']
        verbose_name = 'Route Optimization'
        verbose_name_plural = 'Route Optimizations'
    
    def __str__(self):
        return f"{self.route_plan} - {self.get_optimization_type_display()}"
    
    @property
    def distance_savings_percentage(self):
        """Calculate percentage of distance saved."""
        if self.original_distance_miles > 0:
            return (self.distance_savings_miles / self.original_distance_miles) * 100
        return 0
    
    @property
    def time_savings_percentage(self):
        """Calculate percentage of time saved."""
        if self.original_duration_hours > 0:
            return (self.time_savings_hours / self.original_duration_hours) * 100
        return 0