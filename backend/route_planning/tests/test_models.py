"""
Tests for route planning models.
"""
from django.test import TestCase
from eld_logs.models import User
from decimal import Decimal
from ..models import RoutePlan, RouteOptimization, RestStop, FuelStop
from trips.models import Trip


class RoutePlanModelTest(TestCase):
    """Test cases for RoutePlan model."""
    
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
        
        self.route_plan = RoutePlan.objects.create(
            trip=self.trip,
            total_distance_miles=Decimal('1280.5'),
            total_duration_hours=Decimal('18.5'),
            total_duration_minutes=1110,  # 18.5 hours * 60 minutes
            fuel_stops_planned=2,
            rest_stops_planned=1,
            route_summary='Take I-95 South to Miami'
        )
    
    def test_route_plan_creation(self):
        """Test route plan creation."""
        self.assertEqual(self.route_plan.trip, self.trip)
        self.assertEqual(self.route_plan.total_distance_miles, Decimal('1280.5'))
        self.assertEqual(self.route_plan.total_duration_hours, Decimal('18.5'))
        self.assertEqual(self.route_plan.fuel_stops_planned, 2)
        self.assertEqual(self.route_plan.rest_stops_planned, 1)
    
    def test_route_plan_str_representation(self):
        """Test route plan string representation."""
        expected = f"Route Plan - Trip {self.trip.id}: Boston, MA to Miami, FL"
        self.assertEqual(str(self.route_plan), expected)


class RouteOptimizationModelTest(TestCase):
    """Test cases for RouteOptimization model."""
    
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
        
        # First create a route plan
        route_plan = RoutePlan.objects.create(
            trip=self.trip,
            total_distance_miles=Decimal('1300.0'),
            total_duration_hours=Decimal('20.0'),
            total_duration_minutes=1200
        )
        
        self.optimization = RouteOptimization.objects.create(
            route_plan=route_plan,
            optimization_type='fuel',
            original_distance_miles=Decimal('1300.0'),
            optimized_distance_miles=Decimal('1280.5'),
            distance_savings_miles=Decimal('19.5'),
            original_duration_hours=Decimal('20.0'),
            optimized_duration_hours=Decimal('19.5'),
            time_savings_hours=Decimal('0.5')
        )
    
    def test_route_optimization_creation(self):
        """Test route optimization creation."""
        self.assertEqual(self.optimization.route_plan.trip, self.trip)
        self.assertEqual(self.optimization.optimization_type, 'fuel')
        self.assertEqual(self.optimization.distance_savings_miles, Decimal('19.5'))
        self.assertEqual(self.optimization.time_savings_hours, Decimal('0.5'))
    
    def test_route_optimization_str_representation(self):
        """Test route optimization string representation."""
        expected = f"Route Plan - Trip {self.trip.id}: Boston, MA to Miami, FL - Fuel Optimization"
        self.assertEqual(str(self.optimization), expected)


class RestStopModelTest(TestCase):
    """Test cases for RestStop model."""
    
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
        
        # First create a route plan
        route_plan = RoutePlan.objects.create(
            trip=self.trip,
            total_distance_miles=Decimal('1280.5'),
            total_duration_hours=Decimal('18.5'),
            total_duration_minutes=1110
        )
        
        from django.utils import timezone
        arrival_time = timezone.now()
        departure_time = arrival_time + timezone.timedelta(minutes=30)
        
        self.rest_stop = RestStop.objects.create(
            route_plan=route_plan,
            name='Rest Area 95',
            address='I-95 South, Mile 150',
            lat=Decimal('40.7128'),
            lng=Decimal('-74.0060'),
            duration_minutes=30,
            rest_type='mandatory_10hr',
            planned_arrival_time=arrival_time,
            planned_departure_time=departure_time
        )
    
    def test_rest_stop_creation(self):
        """Test rest stop creation."""
        self.assertEqual(self.rest_stop.route_plan.trip, self.trip)
        self.assertEqual(self.rest_stop.name, 'Rest Area 95')
        self.assertEqual(self.rest_stop.rest_type, 'mandatory_10hr')
        self.assertEqual(self.rest_stop.duration_minutes, 30)
    
    def test_rest_stop_str_representation(self):
        """Test rest stop string representation."""
        expected = f"Route Plan - Trip {self.trip.id}: Boston, MA to Miami, FL - Rest Area 95 (mandatory_10hr)"
        self.assertEqual(str(self.rest_stop), expected)


class FuelStopModelTest(TestCase):
    """Test cases for FuelStop model."""
    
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
        
        # First create a route plan
        route_plan = RoutePlan.objects.create(
            trip=self.trip,
            total_distance_miles=Decimal('1280.5'),
            total_duration_hours=Decimal('18.5'),
            total_duration_minutes=1110
        )
        
        from django.utils import timezone
        arrival_time = timezone.now()
        departure_time = arrival_time + timezone.timedelta(minutes=30)
        
        self.fuel_stop = FuelStop.objects.create(
            route_plan=route_plan,
            station_name='Shell Gas Station',
            address='123 Main St, Boston, MA',
            lat=Decimal('42.3601'),
            lng=Decimal('-71.0589'),
            planned_arrival_time=arrival_time,
            planned_departure_time=departure_time,
            fuel_price_per_gallon=Decimal('3.50')
        )
    
    def test_fuel_stop_creation(self):
        """Test fuel stop creation."""
        self.assertEqual(self.fuel_stop.route_plan.trip, self.trip)
        self.assertEqual(self.fuel_stop.station_name, 'Shell Gas Station')
        self.assertEqual(self.fuel_stop.fuel_price_per_gallon, Decimal('3.50'))
    
    def test_fuel_stop_str_representation(self):
        """Test fuel stop string representation."""
        expected = f"Route Plan - Trip {self.trip.id}: Boston, MA to Miami, FL - Shell Gas Station"
        self.assertEqual(str(self.fuel_stop), expected)
