#!/usr/bin/env python
"""
Test script for PDF viewing and generation functionality using real database data.
Allows fleet managers and admins to select drivers and generate their ELD logs.
"""
import os
import sys
import django
from pathlib import Path

# Add the backend directory to Python path
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eld_log_project.settings.development')
django.setup()

from eld_logs.models import User, ELDLog, DutyStatusEntry
from trips.models import Trip
from eld_logs.services.pdf_generator import ELDPDFGenerator
from decimal import Decimal
from datetime import date, datetime, timedelta
from django.utils import timezone

def list_available_drivers():
    """List all available drivers from the database."""
    print("📋 Available Drivers:")
    print("-" * 50)
    
    drivers = User.objects.filter(role='driver').order_by('username')
    if not drivers.exists():
        print("❌ No drivers found in database!")
        return []
    
    for i, driver in enumerate(drivers, 1):
        print(f"{i}. {driver.username} - {driver.get_full_name()}")
        print(f"   Email: {driver.email}")
        print(f"   License: {driver.license_number or 'N/A'}")
        print(f"   Carrier: {driver.carrier_name or 'N/A'}")
        print(f"   ELD Logs: {driver.eld_logs.count()}")
        print()
    
    return list(drivers)

def select_driver(drivers):
    """Allow user to select a driver."""
    if not drivers:
        return None
    
    while True:
        try:
            choice = input(f"Select driver (1-{len(drivers)}) or 'q' to quit: ").strip()
            if choice.lower() == 'q':
                return None
            
            choice_num = int(choice)
            if 1 <= choice_num <= len(drivers):
                selected_driver = drivers[choice_num - 1]
                print(f"✅ Selected driver: {selected_driver.get_full_name()}")
                return selected_driver
            else:
                print(f"❌ Please enter a number between 1 and {len(drivers)}")
        except ValueError:
            print("❌ Please enter a valid number or 'q' to quit")
        except KeyboardInterrupt:
            print("\n👋 Exiting...")
            return None

def get_or_create_eld_log_for_driver(driver):
    """Get or create an ELD log for the selected driver using their real data."""
    print(f"📊 Getting ELD log data for {driver.get_full_name()}...")
    
    # Get the most recent trip for this driver
    trip = Trip.objects.filter(driver=driver).order_by('-created_at').first()
    if not trip:
        print("   Creating new trip...")
        trip = Trip.objects.create(
            driver=driver,
            current_location=driver.home_terminal_address or 'Unknown Location',
            pickup_location='Pickup Location',
            dropoff_location='Dropoff Location',
            current_cycle_hours=Decimal('0.0')
        )
    
    # Get or create ELD log for today
    today = date.today()
    eld_log = ELDLog.objects.filter(trip=trip, log_date=today).first()
    
    if not eld_log:
        print("   Creating new ELD log...")
        eld_log = ELDLog.objects.create(
            trip=trip,
            driver=driver,
            log_date=today,
            driver_name=driver.get_full_name(),  # Use real driver name
            driver_license_number=driver.license_number or '',
            carrier_name=driver.carrier_name or 'Unknown Carrier',
            carrier_address=driver.carrier_address or 'Unknown Address',
            home_terminal_address=driver.home_terminal_address or 'Unknown Terminal',
            truck_tractor_number='TRK' + str(driver.id).zfill(3),
            trailer_number='TRL' + str(driver.id).zfill(3),
            license_plate_state=driver.license_state or 'XX',
            total_miles_driving_today=0,
            total_mileage_today=0,
            dvl_manifest_number='DVL' + str(driver.id).zfill(6),
            shipper_commodity='General Freight',
            remarks=f'ELD log for {driver.get_full_name()}'
        )
    
    # Create realistic duty status entries if none exist
    if not eld_log.duty_entries.exists():
        print("   Creating duty status entries...")
        base_time = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Create a realistic 24-hour schedule
        duty_schedule = [
            ('off_duty', 0, 8, 'Home Terminal'),
            ('driving', 8, 10, 'Highway 95, Mile 150'),
            ('on_duty_not_driving', 10, 11, 'Rest Area'),
            ('driving', 11, 13, 'Highway 95, Mile 200'),
            ('off_duty', 13, 21, 'Rest Area'),
            ('sleeper_berth', 21, 24, 'Truck Cab')
        ]
        
        for i, (status, start_hour, end_hour, location) in enumerate(duty_schedule, 1):
            start_time = base_time + timedelta(hours=start_hour)
            end_time = base_time + timedelta(hours=end_hour)
            duration = end_hour - start_hour
            
            DutyStatusEntry.objects.create(
                eld_log=eld_log,
                duty_status=status,
                start_time=start_time,
                end_time=end_time,
                duration_hours=Decimal(str(duration)),
                location=location,
                sequence_order=i
            )
    
    print(f"✅ ELD log data ready!")
    print(f"   Driver: {driver.get_full_name()}")
    print(f"   Trip: {trip.id}")
    print(f"   ELD Log: {eld_log.id}")
    print(f"   Duty Entries: {eld_log.duty_entries.count()}")
    print(f"   Total Driving Hours: {eld_log.total_driving_hours}")
    print(f"   Total On-Duty Hours: {eld_log.total_on_duty_hours}")
    
    return driver, trip, eld_log

def test_pdf_generation_with_real_data():
    """Test PDF generation using real database data."""
    print("\n" + "="*60)
    print("TESTING PDF GENERATION WITH REAL DATABASE DATA")
    print("="*60)
    
    # List available drivers
    drivers = list_available_drivers()
    if not drivers:
        print("❌ No drivers found! Please create some drivers first.")
        return False
    
    # Let user select a driver
    selected_driver = select_driver(drivers)
    if not selected_driver:
        print("👋 No driver selected. Exiting...")
        return False
    
    # Get or create ELD log for selected driver
    driver, trip, eld_log = get_or_create_eld_log_for_driver(selected_driver)
    
    # Generate PDF
    print("\nGenerating PDF...")
    pdf_generator = ELDPDFGenerator()
    
    try:
        # Generate PDF with signature
        response = pdf_generator.generate_eld_log_pdf(
            eld_log, 
            include_signature=True, 
            save_to_file=True
        )
        
        print("✅ PDF generated successfully!")
        print(f"   Content-Type: {response['Content-Type']}")
        print(f"   Content-Disposition: {response['Content-Disposition']}")
        
        # Check if file was saved
        pdf_path = pdf_generator.get_pdf_file_path(eld_log, include_signature=True)
        if os.path.exists(pdf_path):
            file_size = os.path.getsize(pdf_path)
            print(f"   File saved to: {pdf_path}")
            print(f"   File size: {file_size} bytes")
        else:
            print("❌ PDF file was not saved!")
            return False
            
    except Exception as e:
        print(f"❌ Error generating PDF: {e}")
        return False
    
    return True

def test_pdf_listing():
    """Test PDF listing functionality."""
    print("\n" + "="*60)
    print("TESTING PDF LISTING")
    print("="*60)
    
    pdf_generator = ELDPDFGenerator()
    
    try:
        pdf_files = pdf_generator.list_generated_pdfs()
        
        print(f"✅ Found {len(pdf_files)} PDF files:")
        for pdf_file in pdf_files:
            print(f"   📄 {pdf_file['filename']}")
            print(f"      Size: {pdf_file['size_bytes']} bytes")
            print(f"      Created: {datetime.fromtimestamp(pdf_file['created_at'])}")
            print(f"      Path: {pdf_file['file_path']}")
            print()
            
    except Exception as e:
        print(f"❌ Error listing PDFs: {e}")
        return False
    
    return True

def test_pdf_viewing():
    """Test PDF viewing functionality."""
    print("\n" + "="*60)
    print("TESTING PDF VIEWING")
    print("="*60)
    
    # Get the most recent ELD log
    eld_log = ELDLog.objects.order_by('-id').first()
    if not eld_log:
        print("❌ No ELD logs found!")
        return False
    
    pdf_generator = ELDPDFGenerator()
    pdf_path = pdf_generator.get_pdf_file_path(eld_log, include_signature=True)
    
    if os.path.exists(pdf_path):
        print(f"✅ PDF file exists: {pdf_path}")
        print(f"   File size: {os.path.getsize(pdf_path)} bytes")
        print(f"   You can view this PDF in your browser or PDF viewer")
        print(f"   Direct file path: {os.path.abspath(pdf_path)}")
        
        # Test the API endpoints
        print(f"\n📋 API Endpoints for viewing PDFs:")
        print(f"   View in browser: GET /api/eld-logs/{eld_log.id}/view-pdf/")
        print(f"   List all PDFs: GET /api/eld-logs/pdfs/")
        print(f"   Download PDF: GET /api/eld-logs/pdfs/{os.path.basename(pdf_path)}/")
        
    else:
        print("❌ PDF file not found!")
        print(f"   Expected path: {pdf_path}")
        return False
    
    return True

def show_database_stats():
    """Show database statistics."""
    print("\n" + "="*60)
    print("DATABASE STATISTICS")
    print("="*60)
    
    print(f"📊 Users: {User.objects.count()}")
    print(f"   - Drivers: {User.objects.filter(role='driver').count()}")
    print(f"   - Fleet Managers: {User.objects.filter(role='fleet_manager').count()}")
    print(f"   - Admins: {User.objects.filter(role='admin').count()}")
    print(f"📊 Trips: {Trip.objects.count()}")
    print(f"📊 ELD Logs: {ELDLog.objects.count()}")
    print(f"📊 Duty Status Entries: {DutyStatusEntry.objects.count()}")
    print()

def main():
    """Main test function."""
    print("ELD LOG PDF GENERATION TEST - REAL DATABASE DATA")
    print("="*60)
    print("This script uses real database data to generate ELD log PDFs.")
    print("Fleet managers and admins can select drivers and generate their logs.")
    print("="*60)
    
    # Show database stats
    show_database_stats()
    
    # Test PDF generation with real data
    if not test_pdf_generation_with_real_data():
        print("\n❌ PDF generation test failed!")
        return
    
    # Test PDF listing
    if not test_pdf_listing():
        print("\n❌ PDF listing test failed!")
        return
    
    # Test PDF viewing
    if not test_pdf_viewing():
        print("\n❌ PDF viewing test failed!")
        return
    
    print("\n" + "="*60)
    print("🎉 ALL TESTS PASSED!")
    print("="*60)
    print("PDF functionality is working correctly with real database data!")
    print("\nNext steps:")
    print("1. Check the 'pdfgenerated' folder for generated PDFs")
    print("2. Open any PDF file to view the ELD log details")
    print("3. Use the API endpoints to view PDFs in the browser:")
    print("   - GET /api/eld-logs/{id}/view-pdf/ - View PDF in browser")
    print("   - GET /api/eld-logs/pdfs/ - List all generated PDFs")
    print("   - GET /api/eld-logs/pdfs/{filename}/ - Download specific PDF")

if __name__ == '__main__':
    main()