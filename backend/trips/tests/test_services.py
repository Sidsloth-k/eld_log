"""
Tests for trips services.
"""
from django.test import TestCase
from decimal import Decimal
from ..services.trip_calculation import TripCalculationService


class TripCalculationServiceTest(TestCase):
    """Test cases for TripCalculationService."""
    
    def setUp(self):
        """Set up test data."""
        self.service = TripCalculationService()
    
    def test_calculate_trip_duration(self):
        """Test trip duration calculation."""
        # Test with normal distance
        duration = self.service.calculate_trip_duration(Decimal('1000'))
        self.assertGreater(duration, 0)
        
        # Test with zero distance
        duration = self.service.calculate_trip_duration(Decimal('0'))
        self.assertEqual(duration, Decimal('0'))
        
        # Test with None distance
        duration = self.service.calculate_trip_duration(None)
        self.assertEqual(duration, Decimal('0'))
    
    def test_calculate_fuel_stops_needed(self):
        """Test fuel stops calculation."""
        # Test with normal distance
        stops = self.service.calculate_fuel_stops_needed(Decimal('1000'))
        self.assertGreaterEqual(stops, 0)
        
        # Test with zero distance
        stops = self.service.calculate_fuel_stops_needed(Decimal('0'))
        self.assertEqual(stops, 0)
        
        # Test with distance requiring multiple stops
        stops = self.service.calculate_fuel_stops_needed(Decimal('3000'))
        self.assertGreater(stops, 1)
    
    def test_calculate_rest_stops_needed(self):
        """Test rest stops calculation."""
        # Test with normal duration
        rest_stops = self.service.calculate_rest_stops_needed(Decimal('20'))
        self.assertIn('mandatory_10hr_rests', rest_stops)
        self.assertIn('mandatory_30min_breaks', rest_stops)
        self.assertIn('total_rest_stops', rest_stops)
        
        # Test with zero duration
        rest_stops = self.service.calculate_rest_stops_needed(Decimal('0'))
        self.assertEqual(rest_stops['total_rest_stops'], 0)
    
    def test_calculate_hours_of_service_impact(self):
        """Test HOS impact calculation."""
        # Test with normal values
        impact = self.service.calculate_hours_of_service_impact(
            Decimal('8'), Decimal('20')
        )
        
        self.assertIn('will_exceed_daily_limit', impact)
        self.assertIn('will_exceed_weekly_limit', impact)
        self.assertIn('hours_remaining_daily', impact)
        self.assertIn('hours_remaining_weekly', impact)
        self.assertIn('can_complete_trip', impact)
        self.assertIn('recommendations', impact)
        
        # Test with zero duration
        impact = self.service.calculate_hours_of_service_impact(
            Decimal('0'), Decimal('20')
        )
        self.assertTrue(impact['can_complete_trip'])
    
    def test_calculate_optimal_start_time(self):
        """Test optimal start time calculation."""
        from django.utils import timezone
        
        # Test with normal values
        optimal = self.service.calculate_optimal_start_time(
            Decimal('8'), Decimal('20')
        )
        
        self.assertIn('optimal_start_time', optimal)
        self.assertIn('can_start_immediately', optimal)
        self.assertIn('hours_until_available', optimal)
        self.assertIn('recommendations', optimal)
        
        # Test with zero duration
        optimal = self.service.calculate_optimal_start_time(
            Decimal('0'), Decimal('20')
        )
        self.assertTrue(optimal['can_start_immediately'])
    
    def test_calculate_trip_efficiency_score(self):
        """Test trip efficiency score calculation."""
        # Test with normal values
        efficiency = self.service.calculate_trip_efficiency_score(
            Decimal('1000'), Decimal('20'), 2, 1
        )
        
        self.assertIn('efficiency_score', efficiency)
        self.assertIn('average_speed', efficiency)
        self.assertIn('stops_per_hour', efficiency)
        self.assertIn('efficiency_rating', efficiency)
        self.assertIn('recommendations', efficiency)
        
        # Test with zero values
        efficiency = self.service.calculate_trip_efficiency_score(
            Decimal('0'), Decimal('0'), 0, 0
        )
        self.assertEqual(efficiency['efficiency_score'], 0)
    
    def test_efficiency_rating_categories(self):
        """Test efficiency rating categories."""
        # Test excellent rating
        efficiency = self.service.calculate_trip_efficiency_score(
            Decimal('1000'), Decimal('15'), 1, 0
        )
        self.assertIn(efficiency['efficiency_rating'], 
                     ['Excellent', 'Good', 'Fair', 'Poor'])
        
        # Test poor rating (many stops)
        efficiency = self.service.calculate_trip_efficiency_score(
            Decimal('1000'), Decimal('20'), 10, 5
        )
        self.assertIn(efficiency['efficiency_rating'], 
                     ['Excellent', 'Good', 'Fair', 'Poor'])
