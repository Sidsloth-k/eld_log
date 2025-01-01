"""
Trip models for ELD Log Project.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator

User = get_user_model()


class Trip(models.Model):
    """
    Model representing a truck trip with pickup and dropoff locations.
    """
    TRIP_STATUS_CHOICES = [
        ('planned', 'Planned'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    # Basic trip information
    driver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='trips')
    status = models.CharField(max_length=20, choices=TRIP_STATUS_CHOICES, default='planned')
    
    # Location information
    current_location = models.CharField(max_length=255, help_text="Driver's current location")
    pickup_location = models.CharField(max_length=255, help_text="Cargo pickup location")
    dropoff_location = models.CharField(max_length=255, help_text="Final destination")
    
    # Coordinates for mapping
    current_lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    current_lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    pickup_lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    pickup_lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    dropoff_lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    dropoff_lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    # Hours of service information
    current_cycle_hours = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        validators=[MinValueValidator(0), MaxValueValidator(70)],
        help_text="Hours already used in current 70-hour cycle"
    )
    
    # Trip timing
    planned_start_time = models.DateTimeField(null=True, blank=True)
    actual_start_time = models.DateTimeField(null=True, blank=True)
    planned_end_time = models.DateTimeField(null=True, blank=True)
    actual_end_time = models.DateTimeField(null=True, blank=True)
    
    # Distance and route information
    total_distance_miles = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    estimated_duration_hours = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Trip'
        verbose_name_plural = 'Trips'
    
    def __str__(self):
        return f"Trip {self.id}: {self.pickup_location} to {self.dropoff_location}"
    
    @property
    def is_long_trip(self):
        """Check if trip requires multiple ELD log sheets."""
        return self.estimated_duration_hours and self.estimated_duration_hours > 24


class TripStop(models.Model):
    """
    Model representing stops along a trip route (fuel stops, rest areas, etc.).
    """
    STOP_TYPE_CHOICES = [
        ('fuel', 'Fuel Stop'),
        ('rest', 'Rest Area'),
        ('meal', 'Meal Break'),
        ('pickup', 'Pickup'),
        ('dropoff', 'Dropoff'),
        ('other', 'Other'),
    ]
    
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='stops')
    stop_type = models.CharField(max_length=20, choices=STOP_TYPE_CHOICES)
    name = models.CharField(max_length=255)
    address = models.CharField(max_length=500)
    lat = models.DecimalField(max_digits=9, decimal_places=6)
    lng = models.DecimalField(max_digits=9, decimal_places=6)
    
    # Timing information
    planned_arrival = models.DateTimeField(null=True, blank=True)
    actual_arrival = models.DateTimeField(null=True, blank=True)
    planned_departure = models.DateTimeField(null=True, blank=True)
    actual_departure = models.DateTimeField(null=True, blank=True)
    
    # Stop details
    duration_minutes = models.PositiveIntegerField(
        default=0, 
        help_text="Planned duration in minutes"
    )
    notes = models.TextField(blank=True)
    
    # Order of stops in the trip
    sequence_order = models.PositiveIntegerField(default=1)
    
    class Meta:
        ordering = ['trip', 'sequence_order']
        unique_together = ['trip', 'sequence_order']
    
    def __str__(self):
        return f"{self.trip} - {self.name} ({self.stop_type})"


class RouteSegment(models.Model):
    """
    Model representing individual segments of a trip route.
    """
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='route_segments')
    from_stop = models.ForeignKey(
        TripStop, 
        on_delete=models.CASCADE, 
        related_name='outgoing_segments',
        null=True, 
        blank=True
    )
    to_stop = models.ForeignKey(
        TripStop, 
        on_delete=models.CASCADE, 
        related_name='incoming_segments',
        null=True, 
        blank=True
    )
    
    # Route information
    distance_miles = models.DecimalField(max_digits=8, decimal_places=2)
    estimated_duration_hours = models.DecimalField(max_digits=5, decimal_places=2)
    
    # Route details
    route_instructions = models.TextField(blank=True)
    route_polyline = models.TextField(blank=True, help_text="Encoded polyline for map display")
    
    # Sequence in the trip
    sequence_order = models.PositiveIntegerField(default=1)
    
    class Meta:
        ordering = ['trip', 'sequence_order']
        unique_together = ['trip', 'sequence_order']
    
    def __str__(self):
        return f"{self.trip} - Segment {self.sequence_order}"