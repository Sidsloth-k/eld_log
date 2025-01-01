"""
ELD Log models for tracking driver hours of service.
"""
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal


class User(AbstractUser):
    """
    Custom user model with role-based access control.
    """
    ROLE_CHOICES = [
        ('driver', 'Driver'),
        ('fleet_manager', 'Fleet Manager'),
        ('admin', 'Administrator'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='driver')
    employee_id = models.CharField(max_length=50, unique=True, blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    
    # Driver specific fields
    license_number = models.CharField(max_length=50, blank=True, null=True)
    license_state = models.CharField(max_length=2, blank=True, null=True)
    carrier_name = models.CharField(max_length=255, blank=True, null=True)
    carrier_address = models.TextField(blank=True, null=True)
    home_terminal_address = models.TextField(blank=True, null=True)
    
    # Fleet Manager specific fields
    managed_drivers = models.ManyToManyField(
        'self', 
        symmetrical=False, 
        related_name='fleet_managers', 
        blank=True,
        limit_choices_to={'role': 'driver'}
    )

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    def is_driver(self):
        return self.role == 'driver'

    def is_fleet_manager(self):
        return self.role == 'fleet_manager'
    
    def is_admin(self):
        return self.is_superuser or self.role == 'admin'

    def can_view_all_logs(self):
        return self.is_fleet_manager() or self.is_admin()
    
    def can_manage_driver(self, driver):
        """Check if this user can manage the specified driver."""
        if self.is_admin():
            return True
        if self.is_fleet_manager():
            return driver in self.managed_drivers.all()
        return False


class ELDLog(models.Model):
    """
    Model representing a daily ELD log sheet for a driver.
    """
    DUTY_STATUS_CHOICES = [
        ('off_duty', 'Off Duty'),
        ('sleeper_berth', 'Sleeper Berth'),
        ('driving', 'Driving'),
        ('on_duty_not_driving', 'On Duty (Not Driving)'),
    ]
    
    # Basic information
    trip = models.ForeignKey('trips.Trip', on_delete=models.CASCADE, related_name='eld_logs')
    driver = models.ForeignKey('eld_logs.User', on_delete=models.CASCADE, related_name='eld_logs')
    log_date = models.DateField()
    
    # Driver and carrier information
    driver_name = models.CharField(max_length=255)
    driver_license_number = models.CharField(max_length=50, blank=True)
    carrier_name = models.CharField(max_length=255)
    carrier_address = models.TextField()
    home_terminal_address = models.TextField()
    
    # Vehicle information
    truck_tractor_number = models.CharField(max_length=100, blank=True)
    trailer_number = models.CharField(max_length=100, blank=True)
    license_plate_state = models.CharField(max_length=2, blank=True)
    
    # Mileage information
    total_miles_driving_today = models.PositiveIntegerField(default=0)
    total_mileage_today = models.PositiveIntegerField(default=0)
    
    # Shipping documents
    dvl_manifest_number = models.CharField(max_length=100, blank=True)
    shipper_commodity = models.CharField(max_length=255, blank=True)
    
    # Remarks
    remarks = models.TextField(blank=True)
    
    # Status
    is_certified = models.BooleanField(default=False)
    certified_at = models.DateTimeField(null=True, blank=True)
    certified_by = models.ForeignKey('eld_logs.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='certified_logs')
    certifier_name = models.CharField(max_length=255, blank=True)
    certifier_title = models.CharField(max_length=100, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-log_date', 'driver']
        unique_together = ['trip', 'log_date']
        verbose_name = 'ELD Log'
        verbose_name_plural = 'ELD Logs'
    
    def __str__(self):
        return f"ELD Log - {self.driver_name} - {self.log_date}"
    
    @property
    def total_driving_hours(self):
        """Calculate total driving hours for the day."""
        return sum(
            entry.duration_hours for entry in self.duty_entries.filter(
                duty_status='driving'
            )
        )
    
    @property
    def total_on_duty_hours(self):
        """Calculate total on-duty hours for the day."""
        return sum(
            entry.duration_hours for entry in self.duty_entries.filter(
                duty_status__in=['driving', 'on_duty_not_driving']
            )
        )


class DutyStatusEntry(models.Model):
    """
    Model representing individual duty status entries in an ELD log.
    """
    DUTY_STATUS_CHOICES = [
        ('off_duty', 'Off Duty'),
        ('sleeper_berth', 'Sleeper Berth'),
        ('driving', 'Driving'),
        ('on_duty_not_driving', 'On Duty (Not Driving)'),
    ]
    
    eld_log = models.ForeignKey(ELDLog, on_delete=models.CASCADE, related_name='duty_entries')
    duty_status = models.CharField(max_length=30, choices=DUTY_STATUS_CHOICES)
    
    # Time information
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    duration_hours = models.DecimalField(
        max_digits=5, 
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    
    # Location information
    location = models.CharField(max_length=255, blank=True)
    location_description = models.TextField(blank=True)
    
    # Additional details
    remarks = models.TextField(blank=True)
    
    # Sequence in the day
    sequence_order = models.PositiveIntegerField(default=1)
    
    class Meta:
        ordering = ['eld_log', 'start_time']
        unique_together = ['eld_log', 'sequence_order']
    
    def __str__(self):
        return f"{self.eld_log} - {self.get_duty_status_display()} ({self.start_time})"
    
    def save(self, *args, **kwargs):
        """Calculate duration when saving."""
        if self.start_time and self.end_time:
            delta = self.end_time - self.start_time
            duration_seconds = delta.total_seconds()
            self.duration_hours = Decimal(str(duration_seconds / 3600)).quantize(Decimal('0.01'))
        super().save(*args, **kwargs)


class HoursOfServiceCalculation(models.Model):
    """
    Model for storing hours of service calculations and compliance status.
    """
    eld_log = models.OneToOneField(ELDLog, on_delete=models.CASCADE, related_name='hos_calculation')
    
    # Daily calculations
    total_driving_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    total_on_duty_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    total_off_duty_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    total_sleeper_berth_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # 70-hour/8-day calculations
    hours_last_7_days = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    hours_available_tomorrow_70hr = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    hours_last_5_days = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # 60-hour/7-day calculations (if applicable)
    hours_available_tomorrow_60hr = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Compliance status
    is_34_hour_rest_taken = models.BooleanField(default=False)
    has_34_hour_rest_available = models.BooleanField(default=True)
    
    # Violations
    has_daily_violation = models.BooleanField(default=False)
    has_weekly_violation = models.BooleanField(default=False)
    violation_description = models.TextField(blank=True)
    
    # Calculation timestamp
    calculated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Hours of Service Calculation'
        verbose_name_plural = 'Hours of Service Calculations'
    
    def __str__(self):
        return f"HOS Calculation - {self.eld_log} - {self.calculated_at.date()}"
    
    @property
    def is_compliant(self):
        """Check if the driver is in compliance with HOS regulations."""
        return not (self.has_daily_violation or self.has_weekly_violation)