#!/usr/bin/env python
"""
Quick test script to verify PDF download functionality.
"""
import os
import sys
import logging
from pathlib import Path
from datetime import datetime, date, time, timedelta
from decimal import Decimal

# Add the backend directory to Python path
BASE_DIR = Path(__file__).resolve().parent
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
from trips.models import Trip
from eld_logs.models import ELDLog, DutyStatusEntry

# Import services
from eld_logs.services.pdf_generator import ELDPDFGenerator

logger = logging.getLogger(__name__)


def test_pdf_generation():
    """Test PDF generation functionality."""
    print("=" * 60)
    print("TESTING PDF GENERATION FUNCTIONALITY")
    print("=" * 60)
    
    try:
        # Create test user
        user, created = User.objects.get_or_create(
            username='pdftest',
            defaults={
                'email': 'pdftest@example.com',
                'password': 'testpass123',
                'first_name': 'PDF',
                'last_name': 'Test',
                'role': 'driver',
                'employee_id': 'PDF001',
                'license_number': 'PDF123456',
                'license_state': 'NY',
                'carrier_name': 'PDF Test Carrier',
                'carrier_address': '123 PDF St, Test City, TC 12345',
                'home_terminal_address': '456 PDF Terminal, Test City, TC 12345'
            }
        )
        
        if created:
            user.set_password('testpass123')
            user.save()
            print(f"[SUCCESS] Created test user: {user.username}")
        else:
            print(f"[SUCCESS] Using existing test user: {user.username}")
        
        # Create test trip
        trip, created = Trip.objects.get_or_create(
            driver=user,
            current_location='New York, NY',
            defaults={
                'pickup_location': 'Boston, MA',
                'dropoff_location': 'Miami, FL',
                'current_cycle_hours': Decimal('25.5'),
                'status': 'active'
            }
        )
        
        if created:
            print(f"[SUCCESS] Created test trip: {trip.id}")
        else:
            print(f"[SUCCESS] Using existing test trip: {trip.id}")
        
        # Create test ELD log
        eld_log, created = ELDLog.objects.get_or_create(
            trip=trip,
            driver=user,
            log_date=date.today(),
            defaults={
                'driver_name': f"{user.first_name} {user.last_name}",
                'driver_license_number': user.license_number,
                'carrier_name': user.carrier_name,
                'carrier_address': user.carrier_address,
                'home_terminal_address': user.home_terminal_address,
                'truck_tractor_number': 'PDF001',
                'trailer_number': 'PDF001',
                'license_plate_state': 'NY',
                'total_miles_driving_today': 500,
                'total_mileage_today': 500,
                'dvl_manifest_number': 'PDF123456',
                'shipper_commodity': 'PDF Test Commodity'
            }
        )
        
        if created:
            print(f"[SUCCESS] Created test ELD log: {eld_log.id}")
        else:
            print(f"[SUCCESS] Using existing test ELD log: {eld_log.id}")
        
        # Create duty status entries
        if not DutyStatusEntry.objects.filter(eld_log=eld_log).exists():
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
                
                DutyStatusEntry.objects.create(
                    eld_log=eld_log,
                    duty_status=entry_data['status'],
                    start_time=timezone.make_aware(start_time),
                    end_time=timezone.make_aware(end_time),
                    location=entry_data['location'],
                    sequence_order=i + 1
                )
            
            print(f"[SUCCESS] Created {len(duty_entries_data)} duty status entries")
        else:
            print(f"[SUCCESS] Using existing duty status entries")
        
        # Test PDF generation
        print("\n[INFO] Testing PDF generation...")
        pdf_generator = ELDPDFGenerator()
        
        # Test PDF with signature
        pdf_response = pdf_generator.generate_eld_log_pdf(eld_log, include_signature=True)
        
        # Verify response
        assert pdf_response['Content-Type'] == 'application/pdf'
        assert 'attachment' in pdf_response['Content-Disposition']
        
        # Verify PDF content
        pdf_content = pdf_response.content
        assert len(pdf_content) > 0
        assert pdf_content.startswith(b'%PDF')
        assert b'%%EOF' in pdf_content
        
        print(f"[SUCCESS] PDF generated successfully!")
        print(f"[SUCCESS] PDF size: {len(pdf_content)} bytes")
        print(f"[SUCCESS] Content-Type: {pdf_response['Content-Type']}")
        print(f"[SUCCESS] Content-Disposition: {pdf_response['Content-Disposition']}")
        
        # Test PDF without signature
        pdf_response_no_sig = pdf_generator.generate_eld_log_pdf(eld_log, include_signature=False)
        assert pdf_response_no_sig['Content-Type'] == 'application/pdf'
        print(f"[SUCCESS] PDF without signature generated successfully!")
        
        # Test PDF content validation
        pdf_text = pdf_content.decode('latin-1', errors='ignore')
        
        # Check for key ELD log elements
        expected_elements = [
            'RECORD OF DUTY STATUS',
            'Driver\'s Daily Log',
            eld_log.driver_name,
            eld_log.carrier_name,
            'Time',
            'Status',
            'Location',
            'Remarks'
        ]
        
        print(f"\n[INFO] Checking PDF content for expected elements:")
        for element in expected_elements:
            if element in pdf_text:
                print(f"[SUCCESS] Found: {element}")
            else:
                print(f"[WARNING] Not found: {element}")
        
        print(f"\n[SUCCESS] PDF generation test completed successfully!")
        return True
        
    except Exception as e:
        print(f"[ERROR] PDF generation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main function to test PDF functionality."""
    print("ELD LOG PDF FUNCTIONALITY TEST")
    print("=" * 60)
    print("This script tests the PDF download functionality for ELD logs.")
    print("It creates test data and generates a PDF to verify the functionality.")
    print("=" * 60)
    
    success = test_pdf_generation()
    
    if success:
        print("\n[COMPLETE] PDF functionality test passed!")
        print("The ELD log PDF download functionality is working correctly.")
        print("You can now test the API endpoints for PDF download.")
        sys.exit(0)
    else:
        print("\n[ERROR] PDF functionality test failed!")
        print("Check the error messages above for details.")
        sys.exit(1)


if __name__ == '__main__':
    main()



