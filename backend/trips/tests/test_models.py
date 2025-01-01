"""
Tests for trips models.
"""
from django.test import TestCase
from eld_logs.models import User
from decimal import Decimal
from ..models import Trip, TripStop, RouteSegment


class TripModelTest(TestCase):
    """Test cases for Trip model."""
    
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
            current_lat=Decimal('40.7128'),
            current_lng=Decimal('-74.0060'),
            pickup_lat=Decimal('42.3601'),
            pickup_lng=Decimal('-71.0589'),
            dropoff_lat=Decimal('25.7617'),
            dropoff_lng=Decimal('-80.1918'),
            current_cycle_hours=Decimal('25.5'),
            total_distance_miles=Decimal('1280.5'),
            estimated_duration_hours=Decimal('18.5')
        )
    
    def test_trip_creation(self):
        """Test trip creation."""
        self.assertEqual(self.trip.driver, self.user)
        self.assertEqual(self.trip.status, 'planned')
        self.assertEqual(self.trip.current_location, 'New York, NY')
        self.assertEqual(self.trip.pickup_location, 'Boston, MA')
        self.assertEqual(self.trip.dropoff_location, 'Miami, FL')
        self.assertEqual(self.trip.current_cycle_hours, Decimal('25.5'))
    
    def test_trip_str_representation(self):
        """Test trip string representation."""
        expected = f"Trip {self.trip.id}: Boston, MA to Miami, FL"
        self.assertEqual(str(self.trip), expected)
    
    def test_is_long_trip_property(self):
        """Test is_long_trip property."""
        # Trip with duration > 24 hours should be long
        self.trip.estimated_duration_hours = Decimal('25.0')
        self.assertTrue(self.trip.is_long_trip)
        
        # Trip with duration <= 24 hours should not be long
        self.trip.estimated_duration_hours = Decimal('20.0')
        self.assertFalse(self.trip.is_long_trip)
        
        # Trip with no duration should not be long
        self.trip.estimated_duration_hours = None
        self.assertFalse(self.trip.is_long_trip)
    
    def test_trip_status_choices(self):
        """Test trip status choices."""
        valid_statuses = ['planned', 'in_progress', 'completed', 'cancelled']
        
        for status in valid_statuses:
            self.trip.status = status
            self.trip.save()
            self.assertEqual(self.trip.status, status)


class TripStopModelTest(TestCase):
    """Test cases for TripStop model."""
    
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
        
        self.stop = TripStop.objects.create(
            trip=self.trip,
            stop_type='fuel',
            name='Shell Gas Station',
            address='123 Main St, Boston, MA',
            lat=Decimal('42.3601'),
            lng=Decimal('-71.0589'),
            duration_minutes=30,
            sequence_order=1
        )
    
    def test_trip_stop_creation(self):
        """Test trip stop creation."""
        self.assertEqual(self.stop.trip, self.trip)
        self.assertEqual(self.stop.stop_type, 'fuel')
        self.assertEqual(self.stop.name, 'Shell Gas Station')
        self.assertEqual(self.stop.sequence_order, 1)
    
    def test_trip_stop_str_representation(self):
        """Test trip stop string representation."""
        expected = f"{self.trip} - Shell Gas Station (fuel)"
        self.assertEqual(str(self.stop), expected)
    
    def test_trip_stop_choices(self):
        """Test trip stop type choices."""
        valid_types = ['fuel', 'rest', 'meal', 'pickup', 'dropoff', 'other']
        
        for stop_type in valid_types:
            self.stop.stop_type = stop_type
            self.stop.save()
            self.assertEqual(self.stop.stop_type, stop_type)


class RouteSegmentModelTest(TestCase):
    """Test cases for RouteSegment model."""
    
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
        
        self.segment = RouteSegment.objects.create(
            trip=self.trip,
            distance_miles=Decimal('200.5'),
            estimated_duration_hours=Decimal('3.5'),
            route_instructions='Take I-95 South',
            sequence_order=1
        )
    
    def test_route_segment_creation(self):
        """Test route segment creation."""
        self.assertEqual(self.segment.trip, self.trip)
        self.assertEqual(self.segment.distance_miles, Decimal('200.5'))
        self.assertEqual(self.segment.estimated_duration_hours, Decimal('3.5'))
        self.assertEqual(self.segment.sequence_order, 1)
    
    def test_route_segment_str_representation(self):
        """Test route segment string representation."""
        expected = f"{self.trip} - Segment 1"
        self.assertEqual(str(self.segment), expected)
