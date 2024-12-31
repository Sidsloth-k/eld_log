#!/usr/bin/env python
"""
Main test runner that orchestrates all test modules.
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
from trips.models import Trip
from eld_logs.models import ELDLog

# Import test modules
from test_database import DatabaseTester
from test_user_management import UserManagementTester
from test_data_seeding import DataSeedingTester
from test_services import ServicesTester
from test_api import APITester
from test_pdf_download import PDFDownloadTester

logger = logging.getLogger(__name__)


class ComprehensiveTestRunner:
    """Main test runner that orchestrates all test modules."""
    
    def __init__(self):
        self.test_results = {
            'database': False,
            'user_management': False,
            'data_seeding': False,
            'services': False,
            'api': False,
            'pdf_download': False
        }
        
        # Test data references
        self.driver_user = None
        self.fleet_manager_user = None
        self.admin_user = None
        self.trip = None
        self.eld_log = None
    
    def run_database_tests(self):
        """Run database tests."""
        logger.info("\n" + "=" * 80)
        logger.info("RUNNING DATABASE TESTS")
        logger.info("=" * 80)
        
        try:
            tester = DatabaseTester()
            success = tester.run_database_tests()
            self.test_results['database'] = success
            return success
        except Exception as e:
            logger.error(f"[ERROR] Database tests failed: {e}")
            self.test_results['database'] = False
            return False
    
    def run_user_management_tests(self):
        """Run user management tests."""
        logger.info("\n" + "=" * 80)
        logger.info("RUNNING USER MANAGEMENT TESTS")
        logger.info("=" * 80)
        
        try:
            tester = UserManagementTester()
            success = tester.run_user_management_tests()
            
            if success:
                # Store user references for other tests
                self.driver_user = User.objects.get(username='testdriver')
                self.fleet_manager_user = User.objects.get(username='testfleetmanager')
                self.admin_user = User.objects.get(username='testadmin')
            
            self.test_results['user_management'] = success
            return success
        except Exception as e:
            logger.error(f"[ERROR] User management tests failed: {e}")
            self.test_results['user_management'] = False
            return False
    
    def run_data_seeding_tests(self):
        """Run data seeding tests."""
        logger.info("\n" + "=" * 80)
        logger.info("RUNNING DATA SEEDING TESTS")
        logger.info("=" * 80)
        
        try:
            if not all([self.driver_user, self.fleet_manager_user, self.admin_user]):
                logger.error("[ERROR] Users not available for data seeding tests")
                self.test_results['data_seeding'] = False
                return False
            
            tester = DataSeedingTester()
            success = tester.run_data_seeding_tests(
                self.driver_user, 
                self.fleet_manager_user, 
                self.admin_user
            )
            
            if success:
                # Store data references for other tests
                self.trip = Trip.objects.filter(driver=self.driver_user).first()
                self.eld_log = ELDLog.objects.filter(driver=self.driver_user).first()
            
            self.test_results['data_seeding'] = success
            return success
        except Exception as e:
            logger.error(f"[ERROR] Data seeding tests failed: {e}")
            self.test_results['data_seeding'] = False
            return False
    
    def run_services_tests(self):
        """Run services tests."""
        logger.info("\n" + "=" * 80)
        logger.info("RUNNING SERVICES TESTS")
        logger.info("=" * 80)
        
        try:
            if not all([self.driver_user, self.trip, self.eld_log]):
                logger.error("[ERROR] Required data not available for services tests")
                self.test_results['services'] = False
                return False
            
            tester = ServicesTester()
            success = tester.run_services_tests(
                self.driver_user, 
                self.trip, 
                self.eld_log
            )
            
            self.test_results['services'] = success
            return success
        except Exception as e:
            logger.error(f"[ERROR] Services tests failed: {e}")
            self.test_results['services'] = False
            return False
    
    def run_api_tests(self):
        """Run API tests."""
        logger.info("\n" + "=" * 80)
        logger.info("RUNNING API TESTS")
        logger.info("=" * 80)
        
        try:
            if not all([self.driver_user, self.fleet_manager_user, self.admin_user, self.trip, self.eld_log]):
                logger.error("[ERROR] Required data not available for API tests")
                self.test_results['api'] = False
                return False
            
            tester = APITester()
            success = tester.run_api_tests(
                self.driver_user,
                self.fleet_manager_user,
                self.admin_user,
                self.trip,
                self.eld_log
            )
            
            self.test_results['api'] = success
            return success
        except Exception as e:
            logger.error(f"[ERROR] API tests failed: {e}")
            self.test_results['api'] = False
            return False
    
    def run_pdf_download_tests(self):
        """Run PDF download tests."""
        logger.info("\n" + "=" * 80)
        logger.info("RUNNING PDF DOWNLOAD TESTS")
        logger.info("=" * 80)
        
        try:
            if not all([self.driver_user, self.fleet_manager_user, self.admin_user, self.trip, self.eld_log]):
                logger.error("[ERROR] Required data not available for PDF download tests")
                self.test_results['pdf_download'] = False
                return False
            
            tester = PDFDownloadTester()
            success = tester.run_pdf_download_tests(
                self.driver_user,
                self.fleet_manager_user,
                self.admin_user,
                self.trip,
                self.eld_log
            )
            
            self.test_results['pdf_download'] = success
            return success
        except Exception as e:
            logger.error(f"[ERROR] PDF download tests failed: {e}")
            self.test_results['pdf_download'] = False
            return False
    
    def run_comprehensive_tests(self):
        """Run all comprehensive tests."""
        logger.info("[START] COMPREHENSIVE BACKEND TESTING")
        logger.info(f"Test started at: {datetime.now()}")
        logger.info("=" * 80)
        
        # Run tests in sequence
        tests = [
            ("Database Tests", self.run_database_tests),
            ("User Management Tests", self.run_user_management_tests),
            ("Data Seeding Tests", self.run_data_seeding_tests),
            ("Services Tests", self.run_services_tests),
            ("API Tests", self.run_api_tests),
            ("PDF Download Tests", self.run_pdf_download_tests)
        ]
        
        for test_name, test_func in tests:
            logger.info(f"\n{'='*20} {test_name} {'='*20}")
            try:
                success = test_func()
                if not success:
                    logger.error(f"[ERROR] {test_name} failed!")
            except Exception as e:
                logger.error(f"[ERROR] {test_name} failed with exception: {e}")
        
        # Print final summary
        self.print_final_summary()
        
        return all(self.test_results.values())
    
    def print_final_summary(self):
        """Print comprehensive test summary."""
        logger.info("\n" + "=" * 80)
        logger.info("COMPREHENSIVE TEST SUMMARY")
        logger.info("=" * 80)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result)
        
        logger.info(f"Total Test Modules: {total_tests}")
        logger.info(f"Passed: {passed_tests}")
        logger.info(f"Failed: {total_tests - passed_tests}")
        logger.info(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        logger.info("\nDetailed Results:")
        test_descriptions = {
            'database': 'Database Connection & Structure',
            'user_management': 'User Management & Roles',
            'data_seeding': 'Data Seeding & Models',
            'services': 'Services (HOS, PDF, ELD)',
            'api': 'API Endpoints & Permissions',
            'pdf_download': 'PDF Download Functionality'
        }
        
        for test_name, result in self.test_results.items():
            status = "[SUCCESS] PASS" if result else "[ERROR] FAIL"
            description = test_descriptions.get(test_name, test_name)
            logger.info(f"  {description}: {status}")
        
        if passed_tests == total_tests:
            logger.info("\n[COMPLETE] ALL TESTS PASSED! Backend is fully functional.")
        else:
            logger.info(f"\n[WARNING]  {total_tests - passed_tests} test modules failed. Check logs for details.")
        
        logger.info(f"\nTest completed at: {datetime.now()}")
        logger.info("=" * 80)


def main():
    """Main function to run comprehensive backend tests."""
    # Set up logging
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('backend_test.log'),
            logging.StreamHandler()
        ]
    )
    
    runner = ComprehensiveTestRunner()
    success = runner.run_comprehensive_tests()
    
    if success:
        print("\n[COMPLETE] Comprehensive backend testing completed successfully!")
        sys.exit(0)
    else:
        print("\n[ERROR] Comprehensive backend testing failed. Check logs for details.")
        sys.exit(1)


if __name__ == '__main__':
    main()
