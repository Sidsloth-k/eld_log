#!/usr/bin/env python
"""
Services testing module for ELD logs, HOS calculations, and PDF generation.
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
from django.db import transaction
from django.http import HttpResponse

# Import models
from trips.models import Trip
from eld_logs.models import ELDLog, DutyStatusEntry, HoursOfServiceCalculation

# Import services
from eld_logs.services.hos_calculator import HOSCalculatorService
from eld_logs.services.eld_log_generator import ELDLogGeneratorService
from eld_logs.services.pdf_generator import ELDPDFGenerator

logger = logging.getLogger(__name__)


class ServicesTester:
    """Test all service functionality."""
    
    def __init__(self):
        self.driver_user = None
        self.trip = None
        self.eld_log = None
        self.test_results = {
            'hos_calculator': False,
            'eld_log_generator': False,
            'pdf_generator': False,
            'service_integration': False
        }
    
    def test_hos_calculator_service(self):
        """Test HOS Calculator Service."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING HOS CALCULATOR SERVICE")
        logger.info("=" * 60)
        
        try:
            # Test HOS Calculator Service
            hos_service = HOSCalculatorService()
            
            # Test daily hours calculation
            daily_hours = hos_service.calculate_daily_hours(self.eld_log)
            logger.info(f"[SUCCESS] Daily hours calculated: {daily_hours}")
            
            # Test weekly hours calculation
            weekly_hours = hos_service.calculate_weekly_hours(self.driver_user, date.today())
            logger.info(f"[SUCCESS] Weekly hours calculated: {weekly_hours}")
            
            # Test violation checking
            daily_violations = hos_service.check_daily_violations(daily_hours)
            weekly_violations = hos_service.check_weekly_violations(weekly_hours)
            logger.info(f"[SUCCESS] Daily violations checked: {daily_violations}")
            logger.info(f"[SUCCESS] Weekly violations checked: {weekly_violations}")
            
            # Test HOS compliance calculation (get existing or create new)
            try:
                hos_compliance = hos_service.calculate_hos_compliance(self.eld_log)
                logger.info(f"[SUCCESS] HOS compliance calculated: {hos_compliance.id}")
            except Exception as e:
                # If it already exists, get the existing one
                hos_compliance = HoursOfServiceCalculation.objects.get(eld_log=self.eld_log)
                logger.info(f"[SUCCESS] HOS compliance retrieved: {hos_compliance.id}")
            
            self.test_results['hos_calculator'] = True
            logger.info("[SUCCESS] All HOS calculator service tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] HOS calculator service tests failed: {e}")
            self.test_results['hos_calculator'] = False
            return False
    
    def test_eld_log_generator_service(self):
        """Test ELD Log Generator Service."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING ELD LOG GENERATOR SERVICE")
        logger.info("=" * 60)
        
        try:
            generator = ELDLogGeneratorService()
            
            # Test creating duty status entry
            start_time = timezone.now()
            end_time = start_time + timezone.timedelta(hours=8)
            
            entry = generator.create_duty_status_entry(
                eld_log=self.eld_log,
                duty_status='driving',
                start_time=start_time,
                end_time=end_time,
                location='Highway 95, Mile 150',
                remarks='Smooth driving conditions'
            )
            
            logger.info(f"[SUCCESS] Duty status entry created: {entry.id}")
            
            # Test ELD log summary generation
            summary = generator.generate_eld_log_summary(self.eld_log)
            logger.info(f"[SUCCESS] ELD log summary generated: {summary['driver_name']}")
            
            # Test multiple day logs generation
            start_date = date.today()
            end_date = start_date + timedelta(days=2)
            
            logs = generator.generate_multiple_day_logs(
                self.trip, start_date, end_date
            )
            logger.info(f"[SUCCESS] Generated {len(logs)} multi-day logs")
            
            # Test daily hours calculation
            daily_hours = generator._calculate_daily_hours(self.eld_log)
            logger.info(f"[SUCCESS] Daily hours calculated: {daily_hours}")
            
            # Test violation checking
            violations = generator._check_violations(daily_hours)
            logger.info(f"[SUCCESS] Violations checked: {len(violations)} violations found")
            
            self.test_results['eld_log_generator'] = True
            logger.info("[SUCCESS] All ELD log generator service tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] ELD log generator service tests failed: {e}")
            self.test_results['eld_log_generator'] = False
            return False
    
    def test_pdf_generator_service(self):
        """Test PDF Generator Service."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING PDF GENERATOR SERVICE")
        logger.info("=" * 60)
        
        try:
            pdf_generator = ELDPDFGenerator()
            
            # Test PDF generation
            pdf_response = pdf_generator.generate_eld_log_pdf(self.eld_log, include_signature=True)
            
            # Verify response is HttpResponse
            assert isinstance(pdf_response, HttpResponse)
            assert pdf_response['Content-Type'] == 'application/pdf'
            assert 'attachment' in pdf_response['Content-Disposition']
            
            logger.info("[SUCCESS] PDF generated successfully")
            logger.info(f"[SUCCESS] Content-Type: {pdf_response['Content-Type']}")
            logger.info(f"[SUCCESS] Content-Disposition: {pdf_response['Content-Disposition']}")
            
            # Test PDF content length
            pdf_content = pdf_response.content
            assert len(pdf_content) > 0
            logger.info(f"[SUCCESS] PDF content length: {len(pdf_content)} bytes")
            
            # Test PDF header (should start with PDF signature)
            assert pdf_content.startswith(b'%PDF')
            logger.info("[SUCCESS] PDF header verified")
            
            self.test_results['pdf_generator'] = True
            logger.info("[SUCCESS] All PDF generator service tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] PDF generator service tests failed: {e}")
            self.test_results['pdf_generator'] = False
            return False
    
    def test_service_integration(self):
        """Test service integration and workflow."""
        logger.info("\n" + "=" * 60)
        logger.info("TESTING SERVICE INTEGRATION")
        logger.info("=" * 60)
        
        try:
            # Test complete workflow: Create log -> Calculate HOS -> Generate PDF
            generator = ELDLogGeneratorService()
            hos_service = HOSCalculatorService()
            pdf_generator = ELDPDFGenerator()
            
            # Create a new ELD log for testing
            test_trip = Trip.objects.create(
                driver=self.driver_user,
                current_location='Test Location',
                pickup_location='Test Pickup',
                dropoff_location='Test Dropoff',
                current_cycle_hours=Decimal('20.0'),
                status='active'
            )
            
            test_eld_log = ELDLog.objects.create(
                trip=test_trip,
                driver=self.driver_user,
                log_date=date.today(),
                driver_name=f"{self.driver_user.first_name} {self.driver_user.last_name}",
                driver_license_number=self.driver_user.license_number,
                carrier_name=self.driver_user.carrier_name,
                carrier_address=self.driver_user.carrier_address,
                home_terminal_address=self.driver_user.home_terminal_address,
                truck_tractor_number='TEST001',
                trailer_number='TEST001',
                license_plate_state='NY'
            )
            
            # Add duty entries
            generator.create_duty_status_entry(
                eld_log=test_eld_log,
                duty_status='driving',
                start_time=timezone.now(),
                end_time=timezone.now() + timezone.timedelta(hours=8),
                location='Test Highway',
                remarks='Test driving'
            )
            
            # Calculate HOS compliance
            hos_compliance = hos_service.calculate_hos_compliance(test_eld_log)
            logger.info(f"[SUCCESS] HOS compliance calculated: {hos_compliance.id}")
            
            # Generate PDF
            pdf_response = pdf_generator.generate_eld_log_pdf(test_eld_log, include_signature=True)
            assert isinstance(pdf_response, HttpResponse)
            logger.info("[SUCCESS] PDF generated from integrated workflow")
            
            # Test summary generation
            summary = generator.generate_eld_log_summary(test_eld_log)
            assert 'driver_name' in summary
            assert 'total_driving_hours' in summary
            logger.info("[SUCCESS] Summary generated from integrated workflow")
            
            # Clean up test data
            test_eld_log.delete()
            test_trip.delete()
            
            self.test_results['service_integration'] = True
            logger.info("[SUCCESS] All service integration tests passed!")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Service integration tests failed: {e}")
            self.test_results['service_integration'] = False
            return False
    
    def run_services_tests(self, driver_user, trip, eld_log):
        """Run all services tests."""
        logger.info("[START] SERVICES TESTING MODULE")
        logger.info(f"Test started at: {datetime.now()}")
        
        # Set references
        self.driver_user = driver_user
        self.trip = trip
        self.eld_log = eld_log
        
        # Test HOS Calculator Service
        if not self.test_hos_calculator_service():
            logger.error("[ERROR] HOS calculator service tests failed.")
        
        # Test ELD Log Generator Service
        if not self.test_eld_log_generator_service():
            logger.error("[ERROR] ELD log generator service tests failed.")
        
        # Test PDF Generator Service
        if not self.test_pdf_generator_service():
            logger.error("[ERROR] PDF generator service tests failed.")
        
        # Test Service Integration
        if not self.test_service_integration():
            logger.error("[ERROR] Service integration tests failed.")
        
        # Print summary
        self.print_test_summary()
        
        return all(self.test_results.values())
    
    def print_test_summary(self):
        """Print services test summary."""
        logger.info("\n" + "=" * 60)
        logger.info("SERVICES TEST SUMMARY")
        logger.info("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result)
        
        logger.info(f"Total Tests: {total_tests}")
        logger.info(f"Passed: {passed_tests}")
        logger.info(f"Failed: {total_tests - passed_tests}")
        logger.info(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        logger.info("\nDetailed Results:")
        test_descriptions = {
            'hos_calculator': 'HOS Calculator Service',
            'eld_log_generator': 'ELD Log Generator Service',
            'pdf_generator': 'PDF Generator Service',
            'service_integration': 'Service Integration'
        }
        
        for test_name, result in self.test_results.items():
            status = "[SUCCESS] PASS" if result else "[ERROR] FAIL"
            description = test_descriptions.get(test_name, test_name)
            logger.info(f"  {description}: {status}")
        
        if passed_tests == total_tests:
            logger.info("\n[COMPLETE] ALL SERVICES TESTS PASSED!")
        else:
            logger.info(f"\n[WARNING]  {total_tests - passed_tests} services tests failed.")
        
        logger.info(f"\nTest completed at: {datetime.now()}")
        logger.info("=" * 60)


def main():
    """Main function to run services tests."""
    # This module requires data to be seeded first
    print("This module requires data to be seeded first. Please run test_data_seeding.py first.")
    sys.exit(1)


if __name__ == '__main__':
    main()
