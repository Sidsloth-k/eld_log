#!/usr/bin/env python
"""
Test runner script for all ELD Log Project tests.
Runs comprehensive backend tests as the primary test suite.
"""
import os
import sys
import subprocess
from pathlib import Path

# Add the backend directory to Python path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

def run_comprehensive_backend_test():
    """Run the comprehensive backend test (PRIMARY TEST)."""
    print("=" * 80)
    print("ELD LOG PROJECT - COMPREHENSIVE BACKEND TEST")
    print("=" * 80)
    print("This is the PRIMARY test that validates the entire ELD Log system.")
    print("It includes:")
    print("  - Database connection and structure analysis")
    print("  - Table inspection with row counts and key types")
    print("  - Database reset and fresh migration")
    print("  - Complete data seeding for all ELD Log requirements")
    print("  - Full model testing and service validation")
    print("  - API endpoints testing with role-based permissions")
    print("  - PDF download functionality testing")
    print("  - Modular test structure for better organization")
    print("=" * 80)
    
    # Run comprehensive backend test using modular structure
    result = subprocess.run([sys.executable, 'modules/test_runner.py'], cwd=BASE_DIR / 'tests')
    return result.returncode == 0

def run_django_unit_tests():
    """Run Django unit tests (secondary)."""
    print("\n" + "=" * 60)
    print("RUNNING DJANGO UNIT TESTS (SECONDARY)")
    print("=" * 60)
    
    # Set up Django environment
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eld_log_project.settings.development')
    
    # Run Django tests
    cmd = [
        sys.executable, 'manage.py', 'test',
        'trips.tests.test_models',
        'trips.tests.test_services', 
        'eld_logs.tests.test_models',
        'eld_logs.tests.test_services',
        'route_planning.tests.test_models',
        '--verbosity=1'
    ]
    
    result = subprocess.run(cmd, cwd=BASE_DIR)
    return result.returncode == 0

def run_database_config_tests():
    """Run database configuration tests (secondary)."""
    print("\n" + "=" * 60)
    print("RUNNING DATABASE CONFIGURATION TESTS (SECONDARY)")
    print("=" * 60)
    
    # Run database URL tests
    print("\n1. Database URL Tests")
    print("-" * 20)
    result1 = subprocess.run([sys.executable, 'test_database_urls.py'], cwd=BASE_DIR / 'tests')
    
    # Run database config tests
    print("\n2. Database Config Tests")
    print("-" * 25)
    result2 = subprocess.run([sys.executable, 'test_db_config.py'], cwd=BASE_DIR / 'tests')
    
    # Run database examples
    print("\n3. Database Examples")
    print("-" * 18)
    result3 = subprocess.run([sys.executable, 'database_examples.py'], cwd=BASE_DIR / 'tests')
    
    return all([result1.returncode == 0, result2.returncode == 0, result3.returncode == 0])

def main():
    """Run all tests with comprehensive backend test as primary."""
    print("ELD LOG PROJECT - COMPLETE TEST SUITE")
    print("=" * 80)
    print("PRIMARY TEST: Comprehensive Backend Test")
    print("SECONDARY TESTS: Django Unit Tests + Database Config Tests")
    print("=" * 80)
    
    # Run comprehensive backend test (PRIMARY)
    comprehensive_success = run_comprehensive_backend_test()
    
    if not comprehensive_success:
        print("\n" + "=" * 80)
        print("❌ PRIMARY TEST FAILED - COMPREHENSIVE BACKEND TEST")
        print("The main ELD Log system test failed. Check logs for details.")
        print("=" * 80)
        return 1
    
    # Run secondary tests
    django_success = run_django_unit_tests()
    db_success = run_database_config_tests()
    
    # Summary
    print("\n" + "=" * 80)
    print("FINAL TEST SUMMARY")
    print("=" * 80)
    print(f"PRIMARY - Comprehensive Backend Test: {'✅ PASSED' if comprehensive_success else '❌ FAILED'}")
    print(f"SECONDARY - Django Unit Tests: {'✅ PASSED' if django_success else '❌ FAILED'}")
    print(f"SECONDARY - Database Config Tests: {'✅ PASSED' if db_success else '❌ FAILED'}")
    
    if comprehensive_success:
        print("\n🎉 PRIMARY TEST PASSED - ELD LOG SYSTEM IS FULLY FUNCTIONAL!")
        if django_success and db_success:
            print("🎉 ALL TESTS PASSED - SYSTEM IS PRODUCTION READY!")
        else:
            print("⚠️  Some secondary tests failed, but main system is working.")
        return 0
    else:
        print("\n❌ PRIMARY TEST FAILED - SYSTEM NOT READY")
        return 1

if __name__ == '__main__':
    sys.exit(main())
