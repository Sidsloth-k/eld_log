#!/usr/bin/env python
"""
PDF download functionality testing module.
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
from django.test import Client
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.http import HttpResponse

# Import models
from trips.models import Trip
from eld_logs.models import ELDLog, DutyStatusEntry, HoursOfServiceCalculation

# Import services
from eld_logs.services.pdf_generator import ELDPDFGenerator
from eld_logs.services.eld_log_generator import ELDLogGeneratorService

logger = logging.getLogger(__name__)


class PDFDownloadTester:
    """Test PDF download functionality for all user roles."""
    
    def __init__(self):
        self.driver_user = None
        self.fleet_manager_user = None
        self.admin_user = None
        self.trip = None
        self.eld_log = None
        self.api_client = APIClient()
        self.test_results = {
            'pdf_generation': False,
            'driver_pdf_access': False,
            'fleet_manager_pdf_access': False,
            'admin_pdf_access': False,
            'bulk_pdf_download': False,
            'pdf_content_validation': False
        }
    
    def test_pdf_generation(self):
        """Test basic PDF generation functionality."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING PDF GENERATION")
        logger.info("=" * 60)
        
        try:
            if not self.eld_log:
                logger.error("[ERROR] No ELD log available for PDF testing")
                self.test_results['pdf_generation'] = False
                return False
            
            # Test PDF generator service
            pdf_generator = ELDPDFGenerator()
            
            # Test PDF generation with signature
            pdf_response = pdf_generator.generate_eld_log_pdf(self.eld_log, include_signature=True)
            
            # Verify response type
            assert isinstance(pdf_response, HttpResponse)
            assert pdf_response['Content-Type'] == 'application/pdf'
            assert 'attachment' in pdf_response['Content-Disposition']
            
            # Verify PDF content
            pdf_content = pdf_response.content
            assert len(pdf_content) > 0
            assert pdf_content.startswith(b'%PDF')
            
            logger.info("[SUCCESS] PDF generation working correctly")
            logger.info(f"[SUCCESS] PDF size: {len(pdf_content)} bytes")
            logger.info(f"[SUCCESS] Content-Type: {pdf_response['Content-Type']}")
            
            # Test PDF generation without signature
            pdf_response_no_sig = pdf_generator.generate_eld_log_pdf(self.eld_log, include_signature=False)
            assert isinstance(pdf_response_no_sig, HttpResponse)
            assert pdf_response_no_sig['Content-Type'] == 'application/pdf'
            
            logger.info("[SUCCESS] PDF generation without signature working")
            
            self.test_results['pdf_generation'] = True
            logger.info("[SUCCESS] All PDF generation tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] PDF generation tests failed: {e}")
            self.test_results['pdf_generation'] = False
            return False
    
    def test_driver_pdf_access(self):
        """Test driver PDF download access."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING DRIVER PDF ACCESS")
        logger.info("=" * 60)
        
        try:
            if not self.eld_log or not self.driver_user:
                logger.error("[ERROR] Required data not available for driver PDF testing")
                self.test_results['driver_pdf_access'] = False
                return False
            
            # Test driver can download their own PDF
            self.api_client.force_authenticate(user=self.driver_user)
            response = self.api_client.get(f'/api/eld-logs/{self.eld_log.id}/pdf/')
            
            assert response.status_code == 200
            assert response['Content-Type'] == 'application/pdf'
            assert 'attachment' in response['Content-Disposition']
            
            # Verify PDF content
            pdf_content = response.content
            assert len(pdf_content) > 0
            assert pdf_content.startswith(b'%PDF')
            
            logger.info("[SUCCESS] Driver can download their own ELD log PDF")
            logger.info(f"[SUCCESS] PDF size: {len(pdf_content)} bytes")
            
            # Test driver cannot download other drivers' PDFs
            # Create another driver and ELD log
            other_driver = User.objects.create_user(
                username='otherdriver',
                email='other@example.com',
                password='testpass123',
                first_name='Other',
                last_name='Driver',
                role='driver',
                employee_id='OTHER001'
            )
            
            other_trip = Trip.objects.create(
                driver=other_driver,
                current_location='Other Location',
                pickup_location='Other Pickup',
                dropoff_location='Other Dropoff',
                current_cycle_hours=Decimal('20.0'),
                status='active'
            )
            
            other_eld_log = ELDLog.objects.create(
                trip=other_trip,
                driver=other_driver,
                log_date=date.today(),
                driver_name=f"{other_driver.first_name} {other_driver.last_name}",
                driver_license_number='OTHER123',
                carrier_name='Other Carrier',
                carrier_address='Other Address',
                home_terminal_address='Other Terminal',
                truck_tractor_number='OTHER001',
                trailer_number='OTHER001',
                license_plate_state='CA'
            )
            
            # Try to access other driver's PDF
            response = self.api_client.get(f'/api/eld-logs/{other_eld_log.id}/pdf/')
            assert response.status_code == 404  # Should not be found for this driver
            
            logger.info("[SUCCESS] Driver cannot access other drivers' PDFs")
            
            # Clean up
            other_eld_log.delete()
            other_trip.delete()
            other_driver.delete()
            
            self.test_results['driver_pdf_access'] = True
            logger.info("[SUCCESS] All driver PDF access tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Driver PDF access tests failed: {e}")
            self.test_results['driver_pdf_access'] = False
            return False
    
    def test_fleet_manager_pdf_access(self):
        """Test fleet manager PDF download access."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING FLEET MANAGER PDF ACCESS")
        logger.info("=" * 60)
        
        try:
            if not self.eld_log or not self.fleet_manager_user:
                logger.error("[ERROR] Required data not available for fleet manager PDF testing")
                self.test_results['fleet_manager_pdf_access'] = False
                return False
            
            # Test fleet manager can download managed driver's PDF
            self.api_client.force_authenticate(user=self.fleet_manager_user)
            response = self.api_client.get(f'/api/eld-logs/{self.eld_log.id}/pdf/')
            
            assert response.status_code == 200
            assert response['Content-Type'] == 'application/pdf'
            assert 'attachment' in response['Content-Disposition']
            
            # Verify PDF content
            pdf_content = response.content
            assert len(pdf_content) > 0
            assert pdf_content.startswith(b'%PDF')
            
            logger.info("[SUCCESS] Fleet manager can download managed driver's PDF")
            logger.info(f"[SUCCESS] PDF size: {len(pdf_content)} bytes")
            
            # Test bulk PDF download
            response = self.api_client.get(
                '/api/eld-logs/download-multiple-pdf/',
                {'log_ids': [self.eld_log.id]}
            )
            assert response.status_code == 200
            data = response.json()
            assert 'results' in data
            assert len(data['results']) == 1
            assert data['results'][0]['status'] == 'success'
            
            logger.info("[SUCCESS] Fleet manager bulk PDF download working")
            
            # Test driver-specific PDF download
            response = self.api_client.get(
                f'/api/eld-logs/driver/{self.driver_user.id}/download-pdf/'
            )
            assert response.status_code == 200
            data = response.json()
            assert 'driver_name' in data
            assert 'total_logs' in data
            
            logger.info("[SUCCESS] Fleet manager driver-specific PDF download working")
            
            self.test_results['fleet_manager_pdf_access'] = True
            logger.info("[SUCCESS] All fleet manager PDF access tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Fleet manager PDF access tests failed: {e}")
            self.test_results['fleet_manager_pdf_access'] = False
            return False
    
    def test_admin_pdf_access(self):
        """Test admin PDF download access."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING ADMIN PDF ACCESS")
        logger.info("=" * 60)
        
        try:
            if not self.eld_log or not self.admin_user:
                logger.error("[ERROR] Required data not available for admin PDF testing")
                self.test_results['admin_pdf_access'] = False
                return False
            
            # Test admin can download any PDF
            self.api_client.force_authenticate(user=self.admin_user)
            response = self.api_client.get(f'/api/eld-logs/{self.eld_log.id}/pdf/')
            
            assert response.status_code == 200
            assert response['Content-Type'] == 'application/pdf'
            assert 'attachment' in response['Content-Disposition']
            
            # Verify PDF content
            pdf_content = response.content
            assert len(pdf_content) > 0
            assert pdf_content.startswith(b'%PDF')
            
            logger.info("[SUCCESS] Admin can download any ELD log PDF")
            logger.info(f"[SUCCESS] PDF size: {len(pdf_content)} bytes")
            
            # Test admin bulk PDF download
            response = self.api_client.get(
                '/api/eld-logs/download-multiple-pdf/',
                {'log_ids': [self.eld_log.id]}
            )
            assert response.status_code == 200
            data = response.json()
            assert 'results' in data
            
            logger.info("[SUCCESS] Admin bulk PDF download working")
            
            # Test admin driver-specific PDF download
            response = self.api_client.get(
                f'/api/eld-logs/driver/{self.driver_user.id}/download-pdf/'
            )
            assert response.status_code == 200
            data = response.json()
            assert 'driver_name' in data
            
            logger.info("[SUCCESS] Admin driver-specific PDF download working")
            
            self.test_results['admin_pdf_access'] = True
            logger.info("[SUCCESS] All admin PDF access tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Admin PDF access tests failed: {e}")
            self.test_results['admin_pdf_access'] = False
            return False
    
    def test_bulk_pdf_download(self):
        """Test bulk PDF download functionality."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING BULK PDF DOWNLOAD")
        logger.info("=" * 60)
        
        try:
            if not self.eld_log or not self.fleet_manager_user:
                logger.error("[ERROR] Required data not available for bulk PDF testing")
                self.test_results['bulk_pdf_download'] = False
                return False
            
            # Create additional ELD logs for bulk testing
            additional_logs = []
            for i in range(2):
                trip = Trip.objects.create(
                    driver=self.driver_user,
                    current_location=f'Location {i}',
                    pickup_location=f'Pickup {i}',
                    dropoff_location=f'Dropoff {i}',
                    current_cycle_hours=Decimal('20.0'),
                    status='active'
                )
                
                eld_log = ELDLog.objects.create(
                    trip=trip,
                    driver=self.driver_user,
                    log_date=date.today() - timedelta(days=i+1),
                    driver_name=f"{self.driver_user.first_name} {self.driver_user.last_name}",
                    driver_license_number=self.driver_user.license_number,
                    carrier_name=self.driver_user.carrier_name,
                    carrier_address=self.driver_user.carrier_address,
                    home_terminal_address=self.driver_user.home_terminal_address,
                    truck_tractor_number=f'BULK{i+1:03d}',
                    trailer_number=f'BULK{i+1:03d}',
                    license_plate_state='NY'
                )
                additional_logs.append(eld_log)
            
            # Test bulk PDF download
            self.api_client.force_authenticate(user=self.fleet_manager_user)
            log_ids = [self.eld_log.id] + [log.id for log in additional_logs]
            
            response = self.api_client.get(
                '/api/eld-logs/download-multiple-pdf/',
                {'log_ids': log_ids}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert 'results' in data
            assert len(data['results']) == len(log_ids)
            
            # Check that all PDFs were generated successfully
            success_count = sum(1 for result in data['results'] if result['status'] == 'success')
            assert success_count == len(log_ids)
            
            logger.info(f"[SUCCESS] Bulk PDF download generated {success_count} PDFs")
            
            # Test date range filtering
            response = self.api_client.get(
                f'/api/eld-logs/driver/{self.driver_user.id}/download-pdf/',
                {
                    'start_date': (date.today() - timedelta(days=5)).isoformat(),
                    'end_date': date.today().isoformat()
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            assert 'total_logs' in data
            assert data['total_logs'] >= 1
            
            logger.info("[SUCCESS] Date range filtering working")
            
            # Clean up additional logs
            for log in additional_logs:
                log.trip.delete()
                log.delete()
            
            self.test_results['bulk_pdf_download'] = True
            logger.info("[SUCCESS] All bulk PDF download tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Bulk PDF download tests failed: {e}")
            self.test_results['bulk_pdf_download'] = False
            return False
    
    def test_pdf_content_validation(self):
        """Test PDF content validation and format."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING PDF CONTENT VALIDATION")
        logger.info("=" * 60)
        
        try:
            if not self.eld_log:
                logger.error("[ERROR] No ELD log available for PDF content validation")
                self.test_results['pdf_content_validation'] = False
                return False
            
            # Generate PDF and validate content
            pdf_generator = ELDPDFGenerator()
            pdf_response = pdf_generator.generate_eld_log_pdf(self.eld_log, include_signature=True)
            
            # Basic PDF validation
            pdf_content = pdf_response.content
            assert len(pdf_content) > 1000  # Should be substantial PDF
            assert pdf_content.startswith(b'%PDF')
            assert b'%%EOF' in pdf_content  # PDF should have proper ending
            
            logger.info("[SUCCESS] PDF format validation passed")
            
            # Test PDF contains expected content (basic checks)
            pdf_text = pdf_content.decode('latin-1', errors='ignore')
            
            # Check for key ELD log elements
            expected_elements = [
                'RECORD OF DUTY STATUS',
                'Driver\'s Daily Log',
                self.eld_log.driver_name,
                self.eld_log.carrier_name,
                'Time',
                'Status',
                'Location',
                'Remarks'
            ]
            
            for element in expected_elements:
                if element in pdf_text:
                    logger.info(f"[SUCCESS] Found expected element: {element}")
                else:
                    logger.warning(f"[WARNING] Expected element not found: {element}")
            
            # Test PDF filename
            content_disposition = pdf_response['Content-Disposition']
            assert 'eld_log_' in content_disposition
            assert str(self.eld_log.id) in content_disposition
            assert str(self.eld_log.log_date) in content_disposition
            
            logger.info("[SUCCESS] PDF filename validation passed")
            
            # Test different PDF options
            pdf_response_no_sig = pdf_generator.generate_eld_log_pdf(self.eld_log, include_signature=False)
            assert isinstance(pdf_response_no_sig, HttpResponse)
            assert pdf_response_no_sig['Content-Type'] == 'application/pdf'
            
            logger.info("[SUCCESS] PDF options validation passed")
            
            self.test_results['pdf_content_validation'] = True
            logger.info("[SUCCESS] All PDF content validation tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] PDF content validation tests failed: {e}")
            self.test_results['pdf_content_validation'] = False
            return False
    
    def run_pdf_download_tests(self, driver_user, fleet_manager_user, admin_user, trip, eld_log):
        """Run all PDF download tests."""
        logger.info("[START] PDF DOWNLOAD TESTING MODULE")
        logger.info(f"Test started at: {datetime.now()}")
        
        # Set references
        self.driver_user = driver_user
        self.fleet_manager_user = fleet_manager_user
        self.admin_user = admin_user
        self.trip = trip
        self.eld_log = eld_log
        
        # Test PDF generation
        if not self.test_pdf_generation():
            logger.error("[ERROR] PDF generation tests failed.")
        
        # Test driver PDF access
        if not self.test_driver_pdf_access():
            logger.error("[ERROR] Driver PDF access tests failed.")
        
        # Test fleet manager PDF access
        if not self.test_fleet_manager_pdf_access():
            logger.error("[ERROR] Fleet manager PDF access tests failed.")
        
        # Test admin PDF access
        if not self.test_admin_pdf_access():
            logger.error("[ERROR] Admin PDF access tests failed.")
        
        # Test bulk PDF download
        if not self.test_bulk_pdf_download():
            logger.error("[ERROR] Bulk PDF download tests failed.")
        
        # Test PDF content validation
        if not self.test_pdf_content_validation():
            logger.error("[ERROR] PDF content validation tests failed.")
        
        # Print summary
        self.print_test_summary()
        
        return all(self.test_results.values())
    
    def print_test_summary(self):
        """Print PDF download test summary."""
        logger.info("\n" + "=" * 60)
        logger.info("PDF DOWNLOAD TEST SUMMARY")
        logger.info("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result)
        
        logger.info(f"Total Tests: {total_tests}")
        logger.info(f"Passed: {passed_tests}")
        logger.info(f"Failed: {total_tests - passed_tests}")
        logger.info(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        logger.info("\nDetailed Results:")
        test_descriptions = {
            'pdf_generation': 'PDF Generation Service',
            'driver_pdf_access': 'Driver PDF Access',
            'fleet_manager_pdf_access': 'Fleet Manager PDF Access',
            'admin_pdf_access': 'Admin PDF Access',
            'bulk_pdf_download': 'Bulk PDF Download',
            'pdf_content_validation': 'PDF Content Validation'
        }
        
        for test_name, result in self.test_results.items():
            status = "[SUCCESS] PASS" if result else "[ERROR] FAIL"
            description = test_descriptions.get(test_name, test_name)
            logger.info(f"  {description}: {status}")
        
        if passed_tests == total_tests:
            logger.info("\n[COMPLETE] ALL PDF DOWNLOAD TESTS PASSED!")
        else:
            logger.info(f"\n[WARNING]  {total_tests - passed_tests} PDF download tests failed.")
        
        logger.info(f"\nTest completed at: {datetime.now()}")
        logger.info("=" * 60)


def main():
    """Main function to run PDF download tests."""
    # This module requires data to be seeded first
    print("This module requires data to be seeded first. Please run test_data_seeding.py first.")
    sys.exit(1)


if __name__ == '__main__':
    main()
