#!/usr/bin/env python
"""
Data seeding and model testing module.
"""
import os
import sys
import logging
from pathlib import Path
from datetime import datetime, date, time, timedelta
from decimal import Decimal

# Add the backend directory to Python path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR))

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eld_log_project.settings.development')

import django
django.setup()

from eld_logs.models import User
from django.utils import timezone
from django.db import transaction

# Import models
from trips.models import Trip, TripStop, RouteSegment
from eld_logs.models import ELDLog, DutyStatusEntry, HoursOfServiceCalculation
from route_planning.models import RoutePlan, RestStop, FuelStop, RouteOptimization

logger = logging.getLogger(__name__)


class DataSeedingTester:
    """Test data seeding and model functionality."""
    
    def __init__(self):
        self.driver_user = None
        self.fleet_manager_user = None
        self.admin_user = None
        self.trip = None
        self.eld_log = None
        self.test_results = {
            'data_seeding': False,
            'model_creation': False,
            'relationships': False,
            'data_persistence': False
        }
    
    def seed_database(self):
        """Seed the database with comprehensive test data."""
        logger.info("\n" + "=" * 60)
        logger.info("SEEDING DATABASE WITH TEST DATA")
        logger.info("=" * 60)
        
        try:
            with transaction.atomic():
                # Clear existing test data
                Trip.objects.filter(driver=self.driver_user).delete()
                
                # Create Trip
                self.trip = Trip.objects.create(
                    driver=self.driver_user,
                    current_location='New York, NY',
                    pickup_location='Boston, MA',
                    dropoff_location='Miami, FL',
                    current_cycle_hours=Decimal('25.5'),
                    status='active',
                    created_at=timezone.now()
                )
                logger.info(f"[SUCCESS] Trip created: {self.trip.id}")
                
                # Create Trip Stops
                stops_data = [
                    {'name': 'Boston Pickup', 'address': 'Boston, MA', 'stop_type': 'pickup', 'lat': 42.3601, 'lng': -71.0589},
                    {'name': 'Hartford Rest', 'address': 'Hartford, CT', 'stop_type': 'rest', 'lat': 41.7658, 'lng': -72.6734},
                    {'name': 'Philadelphia Fuel', 'address': 'Philadelphia, PA', 'stop_type': 'fuel', 'lat': 39.9526, 'lng': -75.1652},
                    {'name': 'Miami Dropoff', 'address': 'Miami, FL', 'stop_type': 'dropoff', 'lat': 25.7617, 'lng': -80.1918}
                ]
                
                for i, stop_data in enumerate(stops_data):
                    stop = TripStop.objects.create(
                        trip=self.trip,
                        stop_type=stop_data['stop_type'],
                        name=stop_data['name'],
                        address=stop_data['address'],
                        lat=Decimal(str(stop_data['lat'])),
                        lng=Decimal(str(stop_data['lng'])),
                        planned_arrival=timezone.now() + timedelta(hours=i * 2),
                        duration_minutes=30,
                        sequence_order=i + 1
                    )
                    logger.info(f"[SUCCESS] Trip stop created: {stop.name}")
                
                # Create Route Segments (after TripStops are created)
                stops = TripStop.objects.filter(trip=self.trip).order_by('sequence_order')
                
                for i in range(len(stops) - 1):
                    from_stop = stops[i]
                    to_stop = stops[i + 1]
                    
                    # Calculate distance (simplified)
                    distance = Decimal('100.0')  # Simplified distance calculation
                    
                    segment = RouteSegment.objects.create(
                        trip=self.trip,
                        from_stop=from_stop,
                        to_stop=to_stop,
                        distance_miles=distance,
                        estimated_duration_hours=Decimal(str(float(distance) / 60)),
                        sequence_order=i + 1
                    )
                    logger.info(f"[SUCCESS] Route segment created: {from_stop.name} -> {to_stop.name}")
                
                # Create ELD Log
                self.eld_log = ELDLog.objects.create(
                    trip=self.trip,
                    driver=self.driver_user,
                    log_date=date.today(),
                    driver_name=f"{self.driver_user.first_name} {self.driver_user.last_name}",
                    driver_license_number='DL123456789',
                    carrier_name='Test Carrier Inc.',
                    carrier_address='123 Test St, Test City, TC 12345',
                    home_terminal_address='456 Home St, Home City, HC 54321',
                    truck_tractor_number='TRUCK001',
                    trailer_number='TRAILER001',
                    license_plate_state='NY',
                    total_miles_driving_today=1465,
                    total_mileage_today=1465,
                    dvl_manifest_number='DVL123456',
                    shipper_commodity='General Freight'
                )
                logger.info(f"[SUCCESS] ELD Log created: {self.eld_log.id}")
                
                # Create Duty Status Entries
                duty_entries_data = [
                    {'status': 'off_duty', 'start_time': '00:00', 'end_time': '08:00', 'location': 'New York, NY'},
                    {'status': 'driving', 'start_time': '08:00', 'end_time': '10:30', 'location': 'New York, NY'},
                    {'status': 'on_duty', 'start_time': '10:30', 'end_time': '11:00', 'location': 'Boston, MA'},
                    {'status': 'driving', 'start_time': '11:00', 'end_time': '13:00', 'location': 'Boston, MA'},
                    {'status': 'off_duty', 'start_time': '13:00', 'end_time': '21:00', 'location': 'Hartford, CT'},
                    {'status': 'sleeper_berth', 'start_time': '21:00', 'end_time': '05:00', 'location': 'Hartford, CT'}
                ]
                
                for i, entry_data in enumerate(duty_entries_data):
                    start_time = datetime.combine(date.today(), time.fromisoformat(entry_data['start_time']))
                    end_time = datetime.combine(date.today(), time.fromisoformat(entry_data['end_time']))
                    
                    # Handle overnight entries
                    if end_time < start_time:
                        end_time += timedelta(days=1)
                    
                    entry = DutyStatusEntry.objects.create(
                        eld_log=self.eld_log,
                        duty_status=entry_data['status'],
                        start_time=timezone.make_aware(start_time),
                        end_time=timezone.make_aware(end_time),
                        location=entry_data['location'],
                        sequence_order=i + 1
                    )
                    logger.info(f"[SUCCESS] Duty status entry created: {entry.duty_status} ({entry.start_time} - {entry.end_time})")
                
                # Create Hours of Service Calculation
                hos_calc = HoursOfServiceCalculation.objects.create(
                    eld_log=self.eld_log,
                    total_driving_hours=Decimal('4.5'),
                    total_on_duty_hours=Decimal('5.0'),
                    hours_last_7_days=Decimal('25.5'),
                    has_daily_violation=False,
                    has_weekly_violation=False,
                    violation_description=''
                )
                logger.info(f"[SUCCESS] HOS calculation created: {hos_calc.id}")
                
                # Create Route Plan
                route_plan = RoutePlan.objects.create(
                    trip=self.trip,
                    total_distance_miles=Decimal('1465.0'),
                    total_duration_hours=Decimal('24.5'),
                    total_duration_minutes=1470,  # 24.5 hours * 60 minutes
                    fuel_stops_planned=2,
                    rest_stops_planned=3,
                    route_summary='NY -> Boston -> Hartford -> Philly -> Miami'
                )
                logger.info(f"[SUCCESS] Route plan created: {route_plan.id}")
                
                # Create Rest Stops
                rest_stops_data = [
                    {'name': 'Hartford Rest Area', 'address': 'Hartford, CT', 'rest_type': 'sleeper_berth', 'duration_minutes': 480, 'lat': 41.7658, 'lng': -72.6734},
                    {'name': 'Philadelphia Break', 'address': 'Philadelphia, PA', 'rest_type': 'mandatory_30min', 'duration_minutes': 30, 'lat': 39.9526, 'lng': -75.1652},
                    {'name': 'Richmond Meal Stop', 'address': 'Richmond, VA', 'rest_type': 'meal_break', 'duration_minutes': 60, 'lat': 37.5407, 'lng': -77.4360}
                ]
                
                for i, rest_data in enumerate(rest_stops_data):
                    arrival_time = timezone.now() + timedelta(hours=8 + i * 4)
                    departure_time = arrival_time + timedelta(minutes=rest_data['duration_minutes'])
                    
                    rest_stop = RestStop.objects.create(
                        route_plan=route_plan,
                        rest_type=rest_data['rest_type'],
                        name=rest_data['name'],
                        address=rest_data['address'],
                        lat=Decimal(str(rest_data['lat'])),
                        lng=Decimal(str(rest_data['lng'])),
                        planned_arrival_time=arrival_time,
                        planned_departure_time=departure_time,
                        duration_minutes=rest_data['duration_minutes'],
                        sequence_order=i + 1
                    )
                    logger.info(f"[SUCCESS] Rest stop created: {rest_stop.name}")
                
                # Create Fuel Stops
                fuel_stops_data = [
                    {'station_name': 'Shell Station', 'address': 'Philadelphia, PA', 'lat': 39.9526, 'lng': -75.1652, 'brand': 'Shell'},
                    {'station_name': 'BP Station', 'address': 'Richmond, VA', 'lat': 37.5407, 'lng': -77.4360, 'brand': 'BP'}
                ]
                
                for i, fuel_data in enumerate(fuel_stops_data):
                    arrival_time = timezone.now() + timedelta(hours=12 + i * 6)
                    departure_time = arrival_time + timedelta(minutes=30)
                    
                    fuel_stop = FuelStop.objects.create(
                        route_plan=route_plan,
                        station_name=fuel_data['station_name'],
                        brand=fuel_data['brand'],
                        address=fuel_data['address'],
                        lat=Decimal(str(fuel_data['lat'])),
                        lng=Decimal(str(fuel_data['lng'])),
                        planned_arrival_time=arrival_time,
                        planned_departure_time=departure_time,
                        duration_minutes=30,
                        estimated_fuel_needed_gallons=Decimal('50.0'),
                        fuel_price_per_gallon=Decimal('3.50'),
                        sequence_order=i + 1
                    )
                    logger.info(f"[SUCCESS] Fuel stop created: {fuel_stop.station_name}")
                
                # Create Route Optimization
                optimization = RouteOptimization.objects.create(
                    route_plan=route_plan,
                    optimization_type='time',
                    original_distance_miles=Decimal('1500.0'),
                    optimized_distance_miles=Decimal('1465.0'),
                    distance_savings_miles=Decimal('35.0'),
                    original_duration_hours=Decimal('26.0'),
                    optimized_duration_hours=Decimal('24.5'),
                    time_savings_hours=Decimal('1.5'),
                    is_hos_compliant=True,
                    violations=''
                )
                logger.info(f"[SUCCESS] Route optimization created: {optimization.id}")
                
                self.test_results['data_seeding'] = True
                logger.info("[SUCCESS] Database seeding completed successfully!")
                return True
                
        except Exception as e:
            logger.error(f"[ERROR] Database seeding failed: {e}")
            self.test_results['data_seeding'] = False
            return False
    
    def test_models(self):
        """Test all model functionality."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING MODELS")
        logger.info("=" * 60)
        
        try:
            # Test Trip model
            trip_count = Trip.objects.count()
            logger.info(f"[SUCCESS] Trip count: {trip_count}")
            
            # Test TripStop model
            stop_count = TripStop.objects.count()
            logger.info(f"[SUCCESS] TripStop count: {stop_count}")
            
            # Test RouteSegment model
            segment_count = RouteSegment.objects.count()
            logger.info(f"[SUCCESS] RouteSegment count: {segment_count}")
            
            # Test ELDLog model
            eld_log_count = ELDLog.objects.count()
            logger.info(f"[SUCCESS] ELDLog count: {eld_log_count}")
            
            # Test DutyStatusEntry model
            duty_entry_count = DutyStatusEntry.objects.count()
            logger.info(f"[SUCCESS] DutyStatusEntry count: {duty_entry_count}")
            
            # Test HoursOfServiceCalculation model
            hos_calc_count = HoursOfServiceCalculation.objects.count()
            logger.info(f"[SUCCESS] HoursOfServiceCalculation count: {hos_calc_count}")
            
            # Test RoutePlan model
            route_plan_count = RoutePlan.objects.count()
            logger.info(f"[SUCCESS] RoutePlan count: {route_plan_count}")
            
            # Test RestStop model
            rest_stop_count = RestStop.objects.count()
            logger.info(f"[SUCCESS] RestStop count: {rest_stop_count}")
            
            # Test FuelStop model
            fuel_stop_count = FuelStop.objects.count()
            logger.info(f"[SUCCESS] FuelStop count: {fuel_stop_count}")
            
            # Test RouteOptimization model
            optimization_count = RouteOptimization.objects.count()
            logger.info(f"[SUCCESS] RouteOptimization count: {optimization_count}")
            
            self.test_results['model_creation'] = True
            logger.info("[SUCCESS] All model tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Model tests failed: {e}")
            self.test_results['model_creation'] = False
            return False
    
    def test_relationships(self):
        """Test model relationships and data integrity."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING MODEL RELATIONSHIPS")
        logger.info("=" * 60)
        
        try:
            # Test Trip relationships
            trip = Trip.objects.first()
            if trip:
                stops = trip.stops.all()
                segments = trip.route_segments.all()
                eld_logs = trip.eld_logs.all()
                logger.info(f"[SUCCESS] Trip has {stops.count()} stops, {segments.count()} segments, {eld_logs.count()} ELD logs")
            
            # Test ELD Log relationships
            eld_log = ELDLog.objects.first()
            if eld_log:
                entries = eld_log.duty_entries.all()
                hos_calc = eld_log.hos_calculation
                logger.info(f"[SUCCESS] ELD Log has {entries.count()} duty entries and HOS calculation: {hos_calc is not None}")
            
            # Test Route Plan relationships
            route_plan = RoutePlan.objects.first()
            if route_plan:
                rest_stops = route_plan.rest_stops.all()
                fuel_stops = route_plan.fuel_stops.all()
                optimizations = route_plan.optimizations.all()
                logger.info(f"[SUCCESS] Route Plan has {rest_stops.count()} rest stops, {fuel_stops.count()} fuel stops, {optimizations.count()} optimizations")
            
            self.test_results['relationships'] = True
            logger.info("[SUCCESS] All relationship tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Relationship tests failed: {e}")
            self.test_results['relationships'] = False
            return False
    
    def test_data_persistence(self):
        """Test data persistence and retrieval."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING DATA PERSISTENCE")
        logger.info("=" * 60)
        
        try:
            # Test data retrieval
            all_trips = Trip.objects.all()
            all_eld_logs = ELDLog.objects.all()
            all_users = User.objects.all()
            
            logger.info(f"[SUCCESS] Retrieved {all_trips.count()} trips, {all_eld_logs.count()} ELD logs, {all_users.count()} users")
            
            # Test data consistency
            for trip in all_trips:
                assert trip.driver is not None
                assert trip.current_location is not None
                logger.info(f"[SUCCESS] Trip {trip.id} data is consistent")
            
            for eld_log in all_eld_logs:
                assert eld_log.driver is not None
                assert eld_log.trip is not None
                assert eld_log.log_date is not None
                logger.info(f"[SUCCESS] ELD Log {eld_log.id} data is consistent")
            
            self.test_results['data_persistence'] = True
            logger.info("[SUCCESS] All data persistence tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Data persistence tests failed: {e}")
            self.test_results['data_persistence'] = False
            return False
    
    def run_data_seeding_tests(self, driver_user, fleet_manager_user, admin_user):
        """Run all data seeding tests."""
        logger.info("[START] DATA SEEDING TESTING MODULE")
        logger.info(f"Test started at: {datetime.now()}")
        
        # Set user references
        self.driver_user = driver_user
        self.fleet_manager_user = fleet_manager_user
        self.admin_user = admin_user
        
        # Seed database
        if not self.seed_database():
            logger.error("[ERROR] Database seeding failed. Aborting tests.")
            return False
        
        # Test models
        if not self.test_models():
            logger.error("[ERROR] Model tests failed.")
        
        # Test relationships
        if not self.test_relationships():
            logger.error("[ERROR] Relationship tests failed.")
        
        # Test data persistence
        if not self.test_data_persistence():
            logger.error("[ERROR] Data persistence tests failed.")
        
        # Print summary
        self.print_test_summary()
        
        return all(self.test_results.values())
    
    def print_test_summary(self):
        """Print data seeding test summary."""
        logger.info("\n" + "=" * 60)
        logger.info("DATA SEEDING TEST SUMMARY")
        logger.info("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result)
        
        logger.info(f"Total Tests: {total_tests}")
        logger.info(f"Passed: {passed_tests}")
        logger.info(f"Failed: {total_tests - passed_tests}")
        logger.info(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        logger.info("\nDetailed Results:")
        test_descriptions = {
            'data_seeding': 'Database Seeding',
            'model_creation': 'Model Creation',
            'relationships': 'Model Relationships',
            'data_persistence': 'Data Persistence'
        }
        
        for test_name, result in self.test_results.items():
            status = "[SUCCESS] PASS" if result else "[ERROR] FAIL"
            description = test_descriptions.get(test_name, test_name)
            logger.info(f"  {description}: {status}")
        
        if passed_tests == total_tests:
            logger.info("\n[COMPLETE] ALL DATA SEEDING TESTS PASSED!")
        else:
            logger.info(f"\n[WARNING]  {total_tests - passed_tests} data seeding tests failed.")
        
        logger.info(f"\nTest completed at: {datetime.now()}")
        logger.info("=" * 60)


def main():
    """Main function to run data seeding tests."""
    # This module requires users to be created first
    print("This module requires users to be created first. Please run test_user_management.py first.")
    sys.exit(1)


if __name__ == '__main__':
    main()
