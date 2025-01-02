"""
Tests for ELD logs models.
"""
from django.test import TestCase
from eld_logs.models import User
from django.utils import timezone
from decimal import Decimal
from datetime import date, datetime
from ..models import ELDLog, DutyStatusEntry, HoursOfServiceCalculation
from trips.models import Trip


class ELDLogModelTest(TestCase):
    """Test cases for ELDLog model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testdriver',
            email='test@example.com',
            password='testpass123'
        )
        
        self.trip = Trip.objects.create(
            driver=self.user,
            current_location='New York, NY',
            pickup_location='Boston, MA',
            dropoff_location='Miami, FL',
            current_cycle_hours=Decimal('25.5')
        )
        
        self.eld_log = ELDLog.objects.create(
            trip=self.trip,
            driver=self.user,
            log_date=date.today(),
            driver_name='John Doe',
            carrier_name='ABC Trucking',
            carrier_address='123 Main St, City, State 12345',
            home_terminal_address='123 Main St, City, State 12345',
            total_miles_driving_today=500,
            total_mileage_today=500
        )
    
    def test_eld_log_creation(self):
        """Test ELD log creation."""
        self.assertEqual(self.eld_log.trip, self.trip)
        self.assertEqual(self.eld_log.driver, self.user)
        self.assertEqual(self.eld_log.driver_name, 'John Doe')
        self.assertEqual(self.eld_log.carrier_name, 'ABC Trucking')
        self.assertFalse(self.eld_log.is_certified)
    
    def test_eld_log_str_representation(self):
        """Test ELD log string representation."""
        expected = f"ELD Log - John Doe - {date.today()}"
        self.assertEqual(str(self.eld_log), expected)
    
    def test_total_driving_hours_property(self):
        """Test total driving hours property."""
        # Create duty status entries
        DutyStatusEntry.objects.create(
            eld_log=self.eld_log,
            duty_status='driving',
            start_time=timezone.now(),
            end_time=timezone.now() + timezone.timedelta(hours=8),
            duration_hours=Decimal('8.0'),
            sequence_order=1
        )
        
        DutyStatusEntry.objects.create(
            eld_log=self.eld_log,
            duty_status='driving',
            start_time=timezone.now() + timezone.timedelta(hours=8),
            end_time=timezone.now() + timezone.timedelta(hours=10),
            duration_hours=Decimal('2.0'),
            sequence_order=2
        )
        
        self.assertEqual(self.eld_log.total_driving_hours, Decimal('10.0'))
    
    def test_total_on_duty_hours_property(self):
        """Test total on duty hours property."""
        # Create duty status entries
        DutyStatusEntry.objects.create(
            eld_log=self.eld_log,
            duty_status='driving',
            start_time=timezone.now(),
            end_time=timezone.now() + timezone.timedelta(hours=8),
            duration_hours=Decimal('8.0'),
            sequence_order=1
        )
        
        DutyStatusEntry.objects.create(
            eld_log=self.eld_log,
            duty_status='on_duty_not_driving',
            start_time=timezone.now() + timezone.timedelta(hours=8),
            end_time=timezone.now() + timezone.timedelta(hours=10),
            duration_hours=Decimal('2.0'),
            sequence_order=2
        )
        
        self.assertEqual(self.eld_log.total_on_duty_hours, Decimal('10.0'))


class DutyStatusEntryModelTest(TestCase):
    """Test cases for DutyStatusEntry model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testdriver',
            email='test@example.com',
            password='testpass123'
        )
        
        self.trip = Trip.objects.create(
            driver=self.user,
            current_location='New York, NY',
            pickup_location='Boston, MA',
            dropoff_location='Miami, FL',
            current_cycle_hours=Decimal('25.5')
        )
        
        self.eld_log = ELDLog.objects.create(
            trip=self.trip,
            driver=self.user,
            log_date=date.today(),
            driver_name='John Doe',
            carrier_name='ABC Trucking',
            carrier_address='123 Main St, City, State 12345',
            home_terminal_address='123 Main St, City, State 12345'
        )
        
        self.entry = DutyStatusEntry.objects.create(
            eld_log=self.eld_log,
            duty_status='driving',
            start_time=timezone.now(),
            end_time=timezone.now() + timezone.timedelta(hours=8),
            duration_hours=Decimal('8.0'),
            location='Highway 95, Mile 150',
            sequence_order=1
        )
    
    def test_duty_status_entry_creation(self):
        """Test duty status entry creation."""
        self.assertEqual(self.entry.eld_log, self.eld_log)
        self.assertEqual(self.entry.duty_status, 'driving')
        self.assertEqual(self.entry.duration_hours, Decimal('8.0'))
        self.assertEqual(self.entry.location, 'Highway 95, Mile 150')
    
    def test_duty_status_entry_str_representation(self):
        """Test duty status entry string representation."""
        expected = f"{self.eld_log} - Driving ({self.entry.start_time})"
        self.assertEqual(str(self.entry), expected)
    
    def test_duration_calculation_on_save(self):
        """Test duration calculation on save."""
        start_time = timezone.now()
        end_time = start_time + timezone.timedelta(hours=6, minutes=30)
        
        entry = DutyStatusEntry.objects.create(
            eld_log=self.eld_log,
            duty_status='off_duty',
            start_time=start_time,
            end_time=end_time,
            sequence_order=2
        )
        
        # Duration should be calculated automatically
        self.assertEqual(entry.duration_hours, Decimal('6.5'))
    
    def test_duty_status_choices(self):
        """Test duty status choices."""
        valid_statuses = ['off_duty', 'sleeper_berth', 'driving', 'on_duty_not_driving']
        
        for i, status in enumerate(valid_statuses):
            entry = DutyStatusEntry.objects.create(
                eld_log=self.eld_log,
                duty_status=status,
                start_time=timezone.now(),
                end_time=timezone.now() + timezone.timedelta(hours=1),
                sequence_order=i + 2  # Start from 2 since we already have one entry
            )
            self.assertEqual(entry.duty_status, status)


class HoursOfServiceCalculationModelTest(TestCase):
    """Test cases for HoursOfServiceCalculation model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testdriver',
            email='test@example.com',
            password='testpass123'
        )
        
        self.trip = Trip.objects.create(
            driver=self.user,
            current_location='New York, NY',
            pickup_location='Boston, MA',
            dropoff_location='Miami, FL',
            current_cycle_hours=Decimal('25.5')
        )
        
        self.eld_log = ELDLog.objects.create(
            trip=self.trip,
            driver=self.user,
            log_date=date.today(),
            driver_name='John Doe',
            carrier_name='ABC Trucking',
            carrier_address='123 Main St, City, State 12345',
            home_terminal_address='123 Main St, City, State 12345'
        )
        
        self.hos_calc = HoursOfServiceCalculation.objects.create(
            eld_log=self.eld_log,
            total_driving_hours=Decimal('8.5'),
            total_on_duty_hours=Decimal('10.0'),
            total_off_duty_hours=Decimal('14.0'),
            total_sleeper_berth_hours=Decimal('0.0'),
            hours_last_7_days=Decimal('45.0'),
            hours_available_tomorrow_70hr=Decimal('25.0'),
            hours_last_5_days=Decimal('30.0'),
            hours_available_tomorrow_60hr=Decimal('30.0')
        )
    
    def test_hos_calculation_creation(self):
        """Test HOS calculation creation."""
        self.assertEqual(self.hos_calc.eld_log, self.eld_log)
        self.assertEqual(self.hos_calc.total_driving_hours, Decimal('8.5'))
        self.assertEqual(self.hos_calc.total_on_duty_hours, Decimal('10.0'))
        self.assertFalse(self.hos_calc.has_daily_violation)
        self.assertFalse(self.hos_calc.has_weekly_violation)
    
    def test_hos_calculation_str_representation(self):
        """Test HOS calculation string representation."""
        expected = f"HOS Calculation - {self.eld_log} - {self.hos_calc.calculated_at.date()}"
        self.assertEqual(str(self.hos_calc), expected)
    
    def test_is_compliant_property(self):
        """Test is_compliant property."""
        # Test compliant case
        self.hos_calc.has_daily_violation = False
        self.hos_calc.has_weekly_violation = False
        self.assertTrue(self.hos_calc.is_compliant)
        
        # Test non-compliant case (daily violation)
        self.hos_calc.has_daily_violation = True
        self.hos_calc.has_weekly_violation = False
        self.assertFalse(self.hos_calc.is_compliant)
        
        # Test non-compliant case (weekly violation)
        self.hos_calc.has_daily_violation = False
        self.hos_calc.has_weekly_violation = True
        self.assertFalse(self.hos_calc.is_compliant)
