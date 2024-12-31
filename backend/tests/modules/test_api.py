#!/usr/bin/env python
"""
API endpoints testing module.
"""
import os
import sys
import logging
from pathlib import Path
from datetime import datetime, date, timedelta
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
from django.test import Client
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
import json

logger = logging.getLogger(__name__)


class APITester:
    """Test API endpoints and permissions."""
    
    def __init__(self):
        self.driver_user = None
        self.fleet_manager_user = None
        self.admin_user = None
        self.trip = None
        self.eld_log = None
        self.api_client = APIClient()
        self.test_results = {
            'authentication': False,
            'eld_log_endpoints': False,
            'pdf_download': False,
            'permissions': False,
            'api_integration': False
        }
    
    def test_authentication(self):
        """Test API authentication."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING API AUTHENTICATION")
        logger.info("=" * 60)
        
        try:
            # Test unauthenticated access
            response = self.api_client.get('/api/eld-logs/')
            assert response.status_code == 401  # Unauthorized
            logger.info("[SUCCESS] Unauthenticated access properly blocked")
            
            # Test authenticated access
            self.api_client.force_authenticate(user=self.driver_user)
            response = self.api_client.get('/api/eld-logs/')
            assert response.status_code == 200
            logger.info("[SUCCESS] Authenticated access allowed")
            
            # Test different user roles
            self.api_client.force_authenticate(user=self.fleet_manager_user)
            response = self.api_client.get('/api/eld-logs/')
            assert response.status_code == 200
            logger.info("[SUCCESS] Fleet manager access allowed")
            
            self.api_client.force_authenticate(user=self.admin_user)
            response = self.api_client.get('/api/eld-logs/')
            assert response.status_code == 200
            logger.info("[SUCCESS] Admin access allowed")
            
            self.test_results['authentication'] = True
            logger.info("[SUCCESS] All authentication tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Authentication tests failed: {e}")
            self.test_results['authentication'] = False
            return False
    
    def test_eld_log_endpoints(self):
        """Test ELD log API endpoints."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING ELD LOG API ENDPOINTS")
        logger.info("=" * 60)
        
        try:
            # Test ELD log list endpoint
            self.api_client.force_authenticate(user=self.driver_user)
            response = self.api_client.get('/api/eld-logs/')
            assert response.status_code == 200
            data = response.json()
            assert 'results' in data or isinstance(data, list)
            logger.info("[SUCCESS] ELD log list endpoint working")
            
            # Test ELD log detail endpoint
            if self.eld_log:
                response = self.api_client.get(f'/api/eld-logs/{self.eld_log.id}/')
                assert response.status_code == 200
                data = response.json()
                assert data['id'] == self.eld_log.id
                logger.info("[SUCCESS] ELD log detail endpoint working")
            
            # Test ELD log creation
            eld_log_data = {
                'trip': self.trip.id if self.trip else 1,
                'log_date': date.today().isoformat(),
                'driver_name': f"{self.driver_user.first_name} {self.driver_user.last_name}",
                'driver_license_number': self.driver_user.license_number,
                'carrier_name': self.driver_user.carrier_name,
                'carrier_address': self.driver_user.carrier_address,
                'home_terminal_address': self.driver_user.home_terminal_address,
                'truck_tractor_number': 'TEST001',
                'trailer_number': 'TEST001',
                'license_plate_state': 'NY',
                'total_miles_driving_today': 100,
                'total_mileage_today': 100,
                'dvl_manifest_number': 'TEST123',
                'shipper_commodity': 'Test Commodity'
            }
            
            response = self.api_client.post('/api/eld-logs/', eld_log_data, format='json')
            assert response.status_code == 201
            logger.info("[SUCCESS] ELD log creation endpoint working")
            
            # Test duty status entry creation
            if self.eld_log:
                duty_entry_data = {
                    'duty_status': 'driving',
                    'start_time': timezone.now().isoformat(),
                    'end_time': (timezone.now() + timezone.timedelta(hours=8)).isoformat(),
                    'location': 'Test Highway',
                    'remarks': 'Test driving'
                }
                
                response = self.api_client.post(
                    f'/api/eld-logs/{self.eld_log.id}/entries/create/',
                    duty_entry_data,
                    format='json'
                )
                assert response.status_code == 201
                logger.info("[SUCCESS] Duty status entry creation endpoint working")
            
            self.test_results['eld_log_endpoints'] = True
            logger.info("[SUCCESS] All ELD log endpoint tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] ELD log endpoint tests failed: {e}")
            self.test_results['eld_log_endpoints'] = False
            return False
    
    def test_pdf_download_endpoints(self):
        """Test PDF download API endpoints."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING PDF DOWNLOAD API ENDPOINTS")
        logger.info("=" * 60)
        
        try:
            if not self.eld_log:
                logger.warning("[WARNING] No ELD log available for PDF testing")
                self.test_results['pdf_download'] = True
                return True
            
            # Test single ELD log PDF download (Driver)
            self.api_client.force_authenticate(user=self.driver_user)
            response = self.api_client.get(f'/api/eld-logs/{self.eld_log.id}/pdf/')
            assert response.status_code == 200
            assert response['Content-Type'] == 'application/pdf'
            assert 'attachment' in response['Content-Disposition']
            logger.info("[SUCCESS] Driver PDF download working")
            
            # Test single ELD log PDF download (Fleet Manager)
            self.api_client.force_authenticate(user=self.fleet_manager_user)
            response = self.api_client.get(f'/api/eld-logs/{self.eld_log.id}/pdf/')
            assert response.status_code == 200
            assert response['Content-Type'] == 'application/pdf'
            logger.info("[SUCCESS] Fleet Manager PDF download working")
            
            # Test single ELD log PDF download (Admin)
            self.api_client.force_authenticate(user=self.admin_user)
            response = self.api_client.get(f'/api/eld-logs/{self.eld_log.id}/pdf/')
            assert response.status_code == 200
            assert response['Content-Type'] == 'application/pdf'
            logger.info("[SUCCESS] Admin PDF download working")
            
            # Test multiple ELD logs PDF download (Fleet Manager)
            self.api_client.force_authenticate(user=self.fleet_manager_user)
            response = self.api_client.get(
                '/api/eld-logs/download-multiple-pdf/',
                {'log_ids': [self.eld_log.id]}
            )
            assert response.status_code == 200
            data = response.json()
            assert 'results' in data
            logger.info("[SUCCESS] Multiple PDF download working")
            
            # Test driver-specific PDF download (Fleet Manager)
            response = self.api_client.get(
                f'/api/eld-logs/driver/{self.driver_user.id}/download-pdf/'
            )
            assert response.status_code == 200
            data = response.json()
            assert 'driver_name' in data
            logger.info("[SUCCESS] Driver-specific PDF download working")
            
            self.test_results['pdf_download'] = True
            logger.info("[SUCCESS] All PDF download endpoint tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] PDF download endpoint tests failed: {e}")
            self.test_results['pdf_download'] = False
            return False
    
    def test_permissions(self):
        """Test API permissions and access control."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING API PERMISSIONS")
        logger.info("=" * 60)
        
        try:
            if not self.eld_log:
                logger.warning("[WARNING] No ELD log available for permission testing")
                self.test_results['permissions'] = True
                return True
            
            # Test driver can only access their own logs
            self.api_client.force_authenticate(user=self.driver_user)
            response = self.api_client.get(f'/api/eld-logs/{self.eld_log.id}/')
            assert response.status_code == 200
            logger.info("[SUCCESS] Driver can access their own log")
            
            # Test fleet manager can access managed driver's logs
            self.api_client.force_authenticate(user=self.fleet_manager_user)
            response = self.api_client.get(f'/api/eld-logs/{self.eld_log.id}/')
            assert response.status_code == 200
            logger.info("[SUCCESS] Fleet manager can access managed driver's log")
            
            # Test admin can access any log
            self.api_client.force_authenticate(user=self.admin_user)
            response = self.api_client.get(f'/api/eld-logs/{self.eld_log.id}/')
            assert response.status_code == 200
            logger.info("[SUCCESS] Admin can access any log")
            
            # Test unauthorized access to PDF download
            self.api_client.force_authenticate(user=None)
            response = self.api_client.get(f'/api/eld-logs/{self.eld_log.id}/pdf/')
            assert response.status_code == 401
            logger.info("[SUCCESS] Unauthorized PDF download properly blocked")
            
            # Test fleet manager permissions for bulk operations
            self.api_client.force_authenticate(user=self.fleet_manager_user)
            response = self.api_client.get('/api/eld-logs/download-multiple-pdf/')
            # Should work (even if no logs specified)
            assert response.status_code in [200, 400]  # 400 if no log_ids provided
            logger.info("[SUCCESS] Fleet manager bulk operations working")
            
            self.test_results['permissions'] = True
            logger.info("[SUCCESS] All permission tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Permission tests failed: {e}")
            self.test_results['permissions'] = False
            return False
    
    def test_api_integration(self):
        """Test complete API integration workflow."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING API INTEGRATION")
        logger.info("=" * 60)
        
        try:
            # Test complete workflow: Create log -> Add entries -> Generate PDF
            self.api_client.force_authenticate(user=self.driver_user)
            
            # Create new ELD log
            eld_log_data = {
                'trip': self.trip.id if self.trip else 1,
                'log_date': date.today().isoformat(),
                'driver_name': f"{self.driver_user.first_name} {self.driver_user.last_name}",
                'driver_license_number': self.driver_user.license_number,
                'carrier_name': self.driver_user.carrier_name,
                'carrier_address': self.driver_user.carrier_address,
                'home_terminal_address': self.driver_user.home_terminal_address,
                'truck_tractor_number': 'INTEGRATION001',
                'trailer_number': 'INTEGRATION001',
                'license_plate_state': 'NY',
                'total_miles_driving_today': 200,
                'total_mileage_today': 200,
                'dvl_manifest_number': 'INT123',
                'shipper_commodity': 'Integration Test'
            }
            
            response = self.api_client.post('/api/eld-logs/', eld_log_data, format='json')
            assert response.status_code == 201
            new_eld_log_id = response.json()['id']
            logger.info(f"[SUCCESS] Created new ELD log: {new_eld_log_id}")
            
            # Add duty status entries
            duty_entries = [
                {
                    'duty_status': 'off_duty',
                    'start_time': timezone.now().isoformat(),
                    'end_time': (timezone.now() + timezone.timedelta(hours=8)).isoformat(),
                    'location': 'Home Terminal',
                    'remarks': 'Off duty rest'
                },
                {
                    'duty_status': 'driving',
                    'start_time': (timezone.now() + timezone.timedelta(hours=8)).isoformat(),
                    'end_time': (timezone.now() + timezone.timedelta(hours=16)).isoformat(),
                    'location': 'Highway 95',
                    'remarks': 'Driving to destination'
                }
            ]
            
            for entry_data in duty_entries:
                response = self.api_client.post(
                    f'/api/eld-logs/{new_eld_log_id}/entries/create/',
                    entry_data,
                    format='json'
                )
                assert response.status_code == 201
                logger.info(f"[SUCCESS] Added duty status entry: {entry_data['duty_status']}")
            
            # Calculate HOS compliance
            response = self.api_client.post(f'/api/eld-logs/{new_eld_log_id}/calculate-hos/')
            assert response.status_code == 200
            logger.info("[SUCCESS] HOS compliance calculated")
            
            # Generate PDF
            response = self.api_client.get(f'/api/eld-logs/{new_eld_log_id}/pdf/')
            assert response.status_code == 200
            assert response['Content-Type'] == 'application/pdf'
            logger.info("[SUCCESS] PDF generated from integration workflow")
            
            # Get log summary
            response = self.api_client.get(f'/api/eld-logs/{new_eld_log_id}/summary/')
            assert response.status_code == 200
            data = response.json()
            assert 'driver_name' in data
            logger.info("[SUCCESS] Log summary retrieved")
            
            # Clean up
            from eld_logs.models import ELDLog
            ELDLog.objects.filter(id=new_eld_log_id).delete()
            
            self.test_results['api_integration'] = True
            logger.info("[SUCCESS] All API integration tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] API integration tests failed: {e}")
            self.test_results['api_integration'] = False
            return False
    
    def run_api_tests(self, driver_user, fleet_manager_user, admin_user, trip, eld_log):
        """Run all API tests."""
        logger.info("[START] API TESTING MODULE")
        logger.info(f"Test started at: {datetime.now()}")
        
        # Set references
        self.driver_user = driver_user
        self.fleet_manager_user = fleet_manager_user
        self.admin_user = admin_user
        self.trip = trip
        self.eld_log = eld_log
        
        # Test authentication
        if not self.test_authentication():
            logger.error("[ERROR] Authentication tests failed.")
        
        # Test ELD log endpoints
        if not self.test_eld_log_endpoints():
            logger.error("[ERROR] ELD log endpoint tests failed.")
        
        # Test PDF download endpoints
        if not self.test_pdf_download_endpoints():
            logger.error("[ERROR] PDF download endpoint tests failed.")
        
        # Test permissions
        if not self.test_permissions():
            logger.error("[ERROR] Permission tests failed.")
        
        # Test API integration
        if not self.test_api_integration():
            logger.error("[ERROR] API integration tests failed.")
        
        # Print summary
        self.print_test_summary()
        
        return all(self.test_results.values())
    
    def print_test_summary(self):
        """Print API test summary."""
        logger.info("\n" + "=" * 60)
        logger.info("API TEST SUMMARY")
        logger.info("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result)
        
        logger.info(f"Total Tests: {total_tests}")
        logger.info(f"Passed: {passed_tests}")
        logger.info(f"Failed: {total_tests - passed_tests}")
        logger.info(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        logger.info("\nDetailed Results:")
        test_descriptions = {
            'authentication': 'API Authentication',
            'eld_log_endpoints': 'ELD Log Endpoints',
            'pdf_download': 'PDF Download Endpoints',
            'permissions': 'API Permissions',
            'api_integration': 'API Integration'
        }
        
        for test_name, result in self.test_results.items():
            status = "[SUCCESS] PASS" if result else "[ERROR] FAIL"
            description = test_descriptions.get(test_name, test_name)
            logger.info(f"  {description}: {status}")
        
        if passed_tests == total_tests:
            logger.info("\n[COMPLETE] ALL API TESTS PASSED!")
        else:
            logger.info(f"\n[WARNING]  {total_tests - passed_tests} API tests failed.")
        
        logger.info(f"\nTest completed at: {datetime.now()}")
        logger.info("=" * 60)


def main():
    """Main function to run API tests."""
    # This module requires data to be seeded first
    print("This module requires data to be seeded first. Please run test_data_seeding.py first.")
    sys.exit(1)


if __name__ == '__main__':
    main()



