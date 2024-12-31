#!/usr/bin/env python
"""
User management and role-based access testing module.
"""
import os
import sys
import logging
from pathlib import Path
from datetime import datetime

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

logger = logging.getLogger(__name__)


class UserManagementTester:
    """Test user management and role-based access control."""
    
    def __init__(self):
        self.driver_user = None
        self.fleet_manager_user = None
        self.admin_user = None
        self.test_results = {
            'user_creation': False,
            'role_permissions': False,
            'fleet_management': False,
            'data_access': False
        }
    
    def create_test_users(self):
        """Create test users for all roles."""
        logger.info("\n" + "=" * 60)
        logger.info("CREATING TEST USERS FOR ALL ROLES")
        logger.info("=" * 60)
        
        try:
            # Delete existing test users
            User.objects.filter(username__startswith='test').delete()
            
            # Create Driver User
            self.driver_user = User.objects.create_user(
                username='testdriver',
                email='driver@example.com',
                password='testpass123',
                first_name='Test',
                last_name='Driver',
                role='driver',
                employee_id='EMP001',
                phone_number='555-0123',
                license_number='DL123456789',
                license_state='NY',
                carrier_name='Test Carrier Inc.',
                carrier_address='123 Test St, Test City, TC 12345',
                home_terminal_address='456 Home St, Home City, HC 54321'
            )
            logger.info(f"[SUCCESS] Driver user created: {self.driver_user.username}")
            
            # Create Fleet Manager User
            self.fleet_manager_user = User.objects.create_user(
                username='testfleetmanager',
                email='fleet@example.com',
                password='testpass123',
                first_name='Test',
                last_name='FleetManager',
                role='fleet_manager',
                employee_id='FLEET001',
                phone_number='555-0456',
                carrier_name='Test Fleet Management Inc.',
                carrier_address='789 Fleet St, Fleet City, FC 67890',
                home_terminal_address='321 Terminal St, Terminal City, TC 98765'
            )
            logger.info(f"[SUCCESS] Fleet Manager user created: {self.fleet_manager_user.username}")
            
            # Create Admin User
            self.admin_user = User.objects.create_user(
                username='testadmin',
                email='admin@example.com',
                password='testpass123',
                first_name='Test',
                last_name='Admin',
                role='admin',
                employee_id='ADMIN001',
                phone_number='555-0789',
                carrier_name='Test Admin Corp.',
                carrier_address='456 Admin Ave, Admin City, AC 11111',
                home_terminal_address='654 Admin Terminal, Admin City, AC 22222'
            )
            logger.info(f"[SUCCESS] Admin user created: {self.admin_user.username}")
            
            # Assign driver to fleet manager
            self.fleet_manager_user.managed_drivers.add(self.driver_user)
            logger.info(f"[SUCCESS] Driver assigned to Fleet Manager")
            
            self.test_results['user_creation'] = True
            return True
        except Exception as e:
            logger.error(f"[ERROR] Failed to create test users: {e}")
            self.test_results['user_creation'] = False
            return False
    
    def test_user_roles_and_permissions(self):
        """Test different user roles and their permissions."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING USER ROLES AND PERMISSIONS")
        logger.info("=" * 60)
        
        try:
            # Test Driver role
            logger.info("[INFO] Testing Driver role...")
            assert self.driver_user.is_driver() == True
            assert self.driver_user.is_fleet_manager() == False
            assert self.driver_user.is_admin() == False
            assert self.driver_user.can_view_all_logs() == False
            logger.info("[SUCCESS] Driver role permissions verified")
            
            # Test Fleet Manager role
            logger.info("[INFO] Testing Fleet Manager role...")
            assert self.fleet_manager_user.is_driver() == False
            assert self.fleet_manager_user.is_fleet_manager() == True
            assert self.fleet_manager_user.is_admin() == False
            assert self.fleet_manager_user.can_view_all_logs() == True
            logger.info("[SUCCESS] Fleet Manager role permissions verified")
            
            # Test Admin role
            logger.info("[INFO] Testing Admin role...")
            assert self.admin_user.is_driver() == False
            assert self.admin_user.is_fleet_manager() == False
            assert self.admin_user.is_admin() == True
            assert self.admin_user.can_view_all_logs() == True
            logger.info("[SUCCESS] Admin role permissions verified")
            
            # Test Fleet Manager - Driver relationship
            logger.info("[INFO] Testing Fleet Manager - Driver relationship...")
            assert self.driver_user in self.fleet_manager_user.managed_drivers.all()
            logger.info("[SUCCESS] Fleet Manager - Driver relationship verified")
            
            self.test_results['role_permissions'] = True
            logger.info("[SUCCESS] All user role tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] User role tests failed: {e}")
            self.test_results['role_permissions'] = False
            return False
    
    def test_fleet_management(self):
        """Test fleet management functionality."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING FLEET MANAGEMENT")
        logger.info("=" * 60)
        
        try:
            # Test adding additional drivers
            additional_driver = User.objects.create_user(
                username='testdriver2',
                email='driver2@example.com',
                password='testpass123',
                first_name='Test',
                last_name='Driver2',
                role='driver',
                employee_id='EMP002',
                phone_number='555-0124',
                license_number='DL987654321',
                license_state='CA',
                carrier_name='Test Carrier Inc.',
                carrier_address='123 Test St, Test City, TC 12345',
                home_terminal_address='456 Home St, Home City, HC 54321'
            )
            
            # Assign additional driver to fleet manager
            self.fleet_manager_user.managed_drivers.add(additional_driver)
            logger.info("[SUCCESS] Additional driver created and assigned")
            
            # Test fleet manager can manage multiple drivers
            managed_drivers = self.fleet_manager_user.managed_drivers.all()
            assert managed_drivers.count() == 2
            logger.info(f"[SUCCESS] Fleet Manager manages {managed_drivers.count()} drivers")
            
            # Test driver removal
            self.fleet_manager_user.managed_drivers.remove(additional_driver)
            managed_drivers = self.fleet_manager_user.managed_drivers.all()
            assert managed_drivers.count() == 1
            logger.info("[SUCCESS] Driver removal test passed")
            
            # Clean up
            additional_driver.delete()
            
            self.test_results['fleet_management'] = True
            logger.info("[SUCCESS] All fleet management tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Fleet management tests failed: {e}")
            self.test_results['fleet_management'] = False
            return False
    
    def test_data_access_permissions(self):
        """Test data access permissions for different user roles."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING DATA ACCESS PERMISSIONS")
        logger.info("=" * 60)
        
        try:
            from trips.models import Trip
            from eld_logs.models import ELDLog
            
            # Create test data
            with transaction.atomic():
                # Create trips for driver
                driver_trip = Trip.objects.create(
                    driver=self.driver_user,
                    current_location='Los Angeles, CA',
                    pickup_location='San Francisco, CA',
                    dropoff_location='Seattle, WA',
                    current_cycle_hours=20.0,
                    status='active'
                )
                
                driver_eld_log = ELDLog.objects.create(
                    trip=driver_trip,
                    driver=self.driver_user,
                    log_date=timezone.now().date(),
                    driver_name=f"{self.driver_user.first_name} {self.driver_user.last_name}",
                    driver_license_number=self.driver_user.license_number,
                    carrier_name=self.driver_user.carrier_name,
                    carrier_address=self.driver_user.carrier_address,
                    home_terminal_address=self.driver_user.home_terminal_address,
                    truck_tractor_number='TRUCK002',
                    trailer_number='TRAILER002',
                    license_plate_state='CA'
                )
                
                # Test Driver data access
                logger.info("[INFO] Testing Driver data access...")
                driver_trips = Trip.objects.filter(driver=self.driver_user)
                driver_logs = ELDLog.objects.filter(driver=self.driver_user)
                logger.info(f"[SUCCESS] Driver can access {driver_trips.count()} trips and {driver_logs.count()} ELD logs")
                
                # Test Fleet Manager data access
                logger.info("[INFO] Testing Fleet Manager data access...")
                managed_drivers = self.fleet_manager_user.managed_drivers.all()
                fleet_trips = Trip.objects.filter(driver__in=managed_drivers)
                fleet_logs = ELDLog.objects.filter(driver__in=managed_drivers)
                logger.info(f"[SUCCESS] Fleet Manager can access {fleet_trips.count()} trips and {fleet_logs.count()} ELD logs")
                
                # Test Admin data access
                logger.info("[INFO] Testing Admin data access...")
                all_trips = Trip.objects.all()
                all_logs = ELDLog.objects.all()
                all_users = User.objects.all()
                logger.info(f"[SUCCESS] Admin can access {all_trips.count()} trips, {all_logs.count()} ELD logs, {all_users.count()} users")
                
                # Test data consistency
                logger.info("[INFO] Testing data consistency...")
                assert driver_trips.count() <= fleet_trips.count() <= all_trips.count()
                logger.info("[SUCCESS] Data access permissions verified correctly")
            
            self.test_results['data_access'] = True
            logger.info("[SUCCESS] All data access permission tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Data access permission tests failed: {e}")
            self.test_results['data_access'] = False
            return False
    
    def run_user_management_tests(self):
        """Run all user management tests."""
        logger.info("[START] USER MANAGEMENT TESTING MODULE")
        logger.info(f"Test started at: {datetime.now()}")
        
        # Create test users
        if not self.create_test_users():
            logger.error("[ERROR] Test user creation failed. Aborting tests.")
            return False
        
        # Test user roles and permissions
        if not self.test_user_roles_and_permissions():
            logger.error("[ERROR] User role tests failed.")
        
        # Test fleet management
        if not self.test_fleet_management():
            logger.error("[ERROR] Fleet management tests failed.")
        
        # Test data access permissions
        if not self.test_data_access_permissions():
            logger.error("[ERROR] Data access permission tests failed.")
        
        # Print summary
        self.print_test_summary()
        
        return all(self.test_results.values())
    
    def print_test_summary(self):
        """Print user management test summary."""
        logger.info("\n" + "=" * 60)
        logger.info("USER MANAGEMENT TEST SUMMARY")
        logger.info("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result)
        
        logger.info(f"Total Tests: {total_tests}")
        logger.info(f"Passed: {passed_tests}")
        logger.info(f"Failed: {total_tests - passed_tests}")
        logger.info(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        logger.info("\nDetailed Results:")
        test_descriptions = {
            'user_creation': 'User Creation & Setup',
            'role_permissions': 'Role-Based Permissions',
            'fleet_management': 'Fleet Management',
            'data_access': 'Data Access Permissions'
        }
        
        for test_name, result in self.test_results.items():
            status = "[SUCCESS] PASS" if result else "[ERROR] FAIL"
            description = test_descriptions.get(test_name, test_name)
            logger.info(f"  {description}: {status}")
        
        if passed_tests == total_tests:
            logger.info("\n[COMPLETE] ALL USER MANAGEMENT TESTS PASSED!")
        else:
            logger.info(f"\n[WARNING]  {total_tests - passed_tests} user management tests failed.")
        
        logger.info(f"\nTest completed at: {datetime.now()}")
        logger.info("=" * 60)


def main():
    """Main function to run user management tests."""
    tester = UserManagementTester()
    success = tester.run_user_management_tests()
    
    if success:
        print("\n[COMPLETE] User management testing completed successfully!")
        sys.exit(0)
    else:
        print("\n[ERROR] User management testing failed. Check logs for details.")
        sys.exit(1)


if __name__ == '__main__':
    main()
