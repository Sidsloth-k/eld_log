"""
Tests for trips views.
"""
from django.test import TestCase
from eld_logs.models import User
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from decimal import Decimal
from ..models import Trip, TripStop, RouteSegment


class TripAPITest(APITestCase):
    """Test cases for Trip API endpoints."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testdriver',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
        
        self.trip_data = {
            'current_location': 'New York, NY',
            'pickup_location': 'Boston, MA',
            'dropoff_location': 'Miami, FL',
            'current_cycle_hours': '25.5',
            'planned_start_time': '2024-01-15T08:00:00Z'
        }
    
    def test_create_trip(self):
        """Test creating a new trip."""
        url = reverse('trip-list-create')
        response = self.client.post(url, self.trip_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Trip.objects.count(), 1)
        
        trip = Trip.objects.get()
        self.assertEqual(trip.driver, self.user)
        self.assertEqual(trip.current_location, 'New York, NY')
        self.assertEqual(trip.pickup_location, 'Boston, MA')
        self.assertEqual(trip.dropoff_location, 'Miami, FL')
    
    def test_list_trips(self):
        """Test listing trips."""
        # Create a trip
        Trip.objects.create(
            driver=self.user,
            current_location='New York, NY',
            pickup_location='Boston, MA',
            dropoff_location='Miami, FL',
            current_cycle_hours=Decimal('25.5')
        )
        
        url = reverse('trip-list-create')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
    
    def test_get_trip_detail(self):
        """Test getting trip details."""
        trip = Trip.objects.create(
            driver=self.user,
            current_location='New York, NY',
            pickup_location='Boston, MA',
            dropoff_location='Miami, FL',
            current_cycle_hours=Decimal('25.5')
        )
        
        url = reverse('trip-detail', kwargs={'pk': trip.pk})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['current_location'], 'New York, NY')
    
    def test_update_trip(self):
        """Test updating a trip."""
        trip = Trip.objects.create(
            driver=self.user,
            current_location='New York, NY',
            pickup_location='Boston, MA',
            dropoff_location='Miami, FL',
            current_cycle_hours=Decimal('25.5')
        )
        
        url = reverse('trip-detail', kwargs={'pk': trip.pk})
        update_data = {'status': 'in_progress'}
        response = self.client.patch(url, update_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        trip.refresh_from_db()
        self.assertEqual(trip.status, 'in_progress')
    
    def test_delete_trip(self):
        """Test deleting a trip."""
        trip = Trip.objects.create(
            driver=self.user,
            current_location='New York, NY',
            pickup_location='Boston, MA',
            dropoff_location='Miami, FL',
            current_cycle_hours=Decimal('25.5')
        )
        
        url = reverse('trip-detail', kwargs={'pk': trip.pk})
        response = self.client.delete(url)
        
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Trip.objects.count(), 0)
    
    def test_trip_calculations(self):
        """Test trip calculations endpoint."""
        trip = Trip.objects.create(
            driver=self.user,
            current_location='New York, NY',
            pickup_location='Boston, MA',
            dropoff_location='Miami, FL',
            current_cycle_hours=Decimal('25.5'),
            total_distance_miles=Decimal('1280.5')
        )
        
        url = reverse('trip-calculations', kwargs={'trip_id': trip.pk})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('trip_duration_hours', response.data)
        self.assertIn('fuel_stops_needed', response.data)
        self.assertIn('hos_impact', response.data)
    
    def test_trip_search(self):
        """Test trip search functionality."""
        # Create trips with different locations
        Trip.objects.create(
            driver=self.user,
            current_location='New York, NY',
            pickup_location='Boston, MA',
            dropoff_location='Miami, FL',
            current_cycle_hours=Decimal('25.5')
        )
        
        Trip.objects.create(
            driver=self.user,
            current_location='Los Angeles, CA',
            pickup_location='San Francisco, CA',
            dropoff_location='Seattle, WA',
            current_cycle_hours=Decimal('15.0')
        )
        
        url = reverse('trip-search')
        response = self.client.get(url, {'location': 'New York'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
    
    def test_trip_statistics(self):
        """Test trip statistics endpoint."""
        # Create some trips
        Trip.objects.create(
            driver=self.user,
            current_location='New York, NY',
            pickup_location='Boston, MA',
            dropoff_location='Miami, FL',
            current_cycle_hours=Decimal('25.5'),
            status='completed',
            total_distance_miles=Decimal('1280.5'),
            estimated_duration_hours=Decimal('18.5')
        )
        
        Trip.objects.create(
            driver=self.user,
            current_location='Los Angeles, CA',
            pickup_location='San Francisco, CA',
            dropoff_location='Seattle, WA',
            current_cycle_hours=Decimal('15.0'),
            status='in_progress',
            total_distance_miles=Decimal('800.0'),
            estimated_duration_hours=Decimal('12.0')
        )
        
        url = reverse('trip-statistics')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_trips'], 2)
        self.assertEqual(response.data['completed_trips'], 1)
        self.assertEqual(response.data['in_progress_trips'], 1)


class TripStopAPITest(APITestCase):
    """Test cases for TripStop API endpoints."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testdriver',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
        
        self.trip = Trip.objects.create(
            driver=self.user,
            current_location='New York, NY',
            pickup_location='Boston, MA',
            dropoff_location='Miami, FL',
            current_cycle_hours=Decimal('25.5')
        )
        
        self.stop_data = {
            'stop_type': 'fuel',
            'name': 'Shell Gas Station',
            'address': '123 Main St, Boston, MA',
            'lat': '42.3601',
            'lng': '-71.0589',
            'duration_minutes': 30,
            'sequence_order': 1
        }
    
    def test_create_trip_stop(self):
        """Test creating a trip stop."""
        url = reverse('trip-stop-list-create', kwargs={'trip_id': self.trip.pk})
        response = self.client.post(url, self.stop_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(TripStop.objects.count(), 1)
        
        stop = TripStop.objects.get()
        self.assertEqual(stop.trip, self.trip)
        self.assertEqual(stop.stop_type, 'fuel')
        self.assertEqual(stop.name, 'Shell Gas Station')
    
    def test_list_trip_stops(self):
        """Test listing trip stops."""
        # Create a stop
        TripStop.objects.create(
            trip=self.trip,
            stop_type='fuel',
            name='Shell Gas Station',
            address='123 Main St, Boston, MA',
            lat=Decimal('42.3601'),
            lng=Decimal('-71.0589'),
            sequence_order=1
        )
        
        url = reverse('trip-stop-list-create', kwargs={'trip_id': self.trip.pk})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
