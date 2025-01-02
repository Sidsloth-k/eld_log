"""
Tests for ELD logs services.
"""
from django.test import TestCase
from eld_logs.models import User
from django.utils import timezone
from decimal import Decimal
from datetime import date, datetime, timedelta
from ..services.hos_calculator import HOSCalculatorService
from ..services.eld_log_generator import ELDLogGeneratorService
from ..models import ELDLog, DutyStatusEntry, HoursOfServiceCalculation
from trips.models import Trip


class HOSCalculatorServiceTest(TestCase):
    """Test cases for HOSCalculatorService."""
    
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
        
        self.service = HOSCalculatorService()
    
    def test_calculate_daily_hours(self):
        """Test daily hours calculation."""
        # Create duty entries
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
        
        daily_hours = self.service.calculate_daily_hours(self.eld_log)
        
        self.assertEqual(daily_hours['total_driving'], Decimal('8.0'))
        self.assertEqual(daily_hours['total_on_duty'], Decimal('10.0'))
        self.assertEqual(daily_hours['total_hours'], Decimal('10.0'))
    
    def test_calculate_weekly_hours(self):
        """Test weekly hours calculation."""
        # Create ELD logs for the past week (7 days)
        for i in range(1, 8):  # Start from 1 to avoid today
            log_date = date.today() - timedelta(days=i)
            # Create a new trip for each day to avoid unique constraint
            trip = Trip.objects.create(
                driver=self.user,
                current_location='New York, NY',
                pickup_location='Boston, MA',
                dropoff_location='Miami, FL',
                current_cycle_hours=Decimal('25.5')
            )
            eld_log = ELDLog.objects.create(
                trip=trip,
                driver=self.user,
                log_date=log_date,
                driver_name='John Doe',
                carrier_name='ABC Trucking',
                carrier_address='123 Main St, City, State 12345',
                home_terminal_address='123 Main St, City, State 12345'
            )
            
            # Add duty entries
            DutyStatusEntry.objects.create(
                eld_log=eld_log,
                duty_status='driving',
                start_time=timezone.now(),
                end_time=timezone.now() + timezone.timedelta(hours=8),
                duration_hours=Decimal('8.0'),
                sequence_order=1
            )
        
        weekly_hours = self.service.calculate_weekly_hours(self.user, date.today())
        
        self.assertEqual(weekly_hours['total_hours'], Decimal('56.0'))  # 7 days * 8 hours
        self.assertEqual(len(weekly_hours['daily_breakdown']), 8)  # 7 days + today
    
    def test_check_daily_violations(self):
        """Test daily violation checking."""
        # Test no violations
        daily_hours = {
            'total_driving': Decimal('8.0'),
            'total_on_duty': Decimal('10.0'),
            'total_off_duty': Decimal('14.0'),
            'total_sleeper_berth': Decimal('0.0')
        }
        
        violations = self.service.check_daily_violations(daily_hours)
        self.assertFalse(violations['has_violations'])
        self.assertTrue(violations['is_compliant'])
        
        # Test driving violation
        daily_hours['total_driving'] = Decimal('12.0')  # Exceeds 11-hour limit
        
        violations = self.service.check_daily_violations(daily_hours)
        self.assertTrue(violations['has_violations'])
        self.assertFalse(violations['is_compliant'])
        self.assertIn('Exceeded 11-hour driving limit', violations['violations'][0])
        
        # Test on-duty violation
        daily_hours['total_driving'] = Decimal('8.0')
        daily_hours['total_on_duty'] = Decimal('15.0')  # Exceeds 14-hour limit
        
        violations = self.service.check_daily_violations(daily_hours)
        self.assertTrue(violations['has_violations'])
        self.assertIn('Exceeded 14-hour on-duty limit', violations['violations'][0])
    
    def test_check_weekly_violations(self):
        """Test weekly violation checking."""
        # Test no violations
        weekly_hours = {'total_hours': Decimal('60.0')}
        
        violations = self.service.check_weekly_violations(weekly_hours)
        self.assertFalse(violations['has_violations'])
        self.assertTrue(violations['is_compliant'])
        
        # Test weekly violation
        weekly_hours['total_hours'] = Decimal('75.0')  # Exceeds 70-hour limit
        
        violations = self.service.check_weekly_violations(weekly_hours)
        self.assertTrue(violations['has_violations'])
        self.assertFalse(violations['is_compliant'])
        self.assertIn('Exceeded 70-hour/8-day limit', violations['violations'][0])
    
    def test_calculate_hos_compliance(self):
        """Test complete HOS compliance calculation."""
        # Create duty entries
        DutyStatusEntry.objects.create(
            eld_log=self.eld_log,
            duty_status='driving',
            start_time=timezone.now(),
            end_time=timezone.now() + timezone.timedelta(hours=8),
            duration_hours=Decimal('8.0'),
            sequence_order=1
        )
        
        hos_calc = self.service.calculate_hos_compliance(self.eld_log)
        
        self.assertIsInstance(hos_calc, HoursOfServiceCalculation)
        self.assertEqual(hos_calc.eld_log, self.eld_log)
        self.assertIn('total_driving_hours', hos_calc.__dict__)
        self.assertIn('total_on_duty_hours', hos_calc.__dict__)


class ELDLogGeneratorServiceTest(TestCase):
    """Test cases for ELDLogGeneratorService."""
    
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
        
        self.service = ELDLogGeneratorService()
    
    def test_create_duty_status_entry(self):
        """Test creating duty status entry."""
        start_time = timezone.now()
        end_time = start_time + timezone.timedelta(hours=8)
        
        entry = self.service.create_duty_status_entry(
            eld_log=self.eld_log,
            duty_status='driving',
            start_time=start_time,
            end_time=end_time,
            location='Highway 95, Mile 150',
            remarks='Smooth driving conditions'
        )
        
        self.assertEqual(entry.eld_log, self.eld_log)
        self.assertEqual(entry.duty_status, 'driving')
        self.assertEqual(entry.duration_hours, Decimal('8.0'))
        self.assertEqual(entry.location, 'Highway 95, Mile 150')
        self.assertEqual(entry.remarks, 'Smooth driving conditions')
    
    def test_generate_eld_log_summary(self):
        """Test ELD log summary generation."""
        # Create duty entries
        DutyStatusEntry.objects.create(
            eld_log=self.eld_log,
            duty_status='driving',
            start_time=timezone.now(),
            end_time=timezone.now() + timezone.timedelta(hours=8),
            duration_hours=Decimal('8.0'),
            sequence_order=1
        )
        
        summary = self.service.generate_eld_log_summary(self.eld_log)
        
        self.assertIn('log_date', summary)
        self.assertIn('driver_name', summary)
        self.assertIn('total_driving_hours', summary)
        self.assertIn('total_on_duty_hours', summary)
        self.assertIn('is_compliant', summary)
        self.assertIn('violations', summary)
        
        self.assertEqual(summary['driver_name'], 'John Doe')
        self.assertEqual(summary['total_driving_hours'], Decimal('8.0'))
    
    def test_generate_multiple_day_logs(self):
        """Test generating logs for multiple days."""
        start_date = date.today()
        end_date = start_date + timedelta(days=2)
        
        logs = self.service.generate_multiple_day_logs(
            self.trip, start_date, end_date
        )
        
        self.assertEqual(len(logs), 3)  # 3 days
        
        for log in logs:
            self.assertIn('date', log)
            self.assertIn('eld_log', log)
            self.assertIn('pdf_response', log)
            self.assertIsInstance(log['eld_log'], ELDLog)
    
    def test_calculate_daily_hours(self):
        """Test daily hours calculation."""
        # Create duty entries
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
            duty_status='off_duty',
            start_time=timezone.now() + timezone.timedelta(hours=8),
            end_time=timezone.now() + timezone.timedelta(hours=18),
            duration_hours=Decimal('10.0'),
            sequence_order=2
        )
        
        daily_hours = self.service._calculate_daily_hours(self.eld_log)
        
        self.assertEqual(daily_hours['total_driving'], Decimal('8.0'))
        self.assertEqual(daily_hours['total_off_duty'], Decimal('10.0'))
    
    def test_check_violations(self):
        """Test violation checking."""
        # Test no violations
        daily_hours = {
            'total_driving': Decimal('8.0'),
            'total_on_duty': Decimal('10.0'),
            'total_off_duty': Decimal('14.0')
        }
        
        violations = self.service._check_violations(daily_hours)
        self.assertEqual(len(violations), 0)
        
        # Test violations
        daily_hours['total_driving'] = Decimal('12.0')  # Exceeds 11-hour limit
        
        violations = self.service._check_violations(daily_hours)
        self.assertGreater(len(violations), 0)
        self.assertIn('Exceeded 11-hour driving limit', violations[0])
