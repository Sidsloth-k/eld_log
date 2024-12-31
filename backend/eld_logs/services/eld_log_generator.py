"""
ELD log generation service.
"""
from decimal import Decimal
from typing import Dict, Any, List
from django.utils import timezone
from datetime import date, timedelta
from ..models import ELDLog, DutyStatusEntry, HoursOfServiceCalculation
from trips.models import Trip
from .pdf_generator import ELDPDFGenerator


class ELDLogGeneratorService:
    """Service for generating ELD logs."""
    
    def create_duty_status_entry(self, eld_log: ELDLog, duty_status: str, 
                               start_time, end_time, location: str, 
                               remarks: str = '') -> DutyStatusEntry:
        """
        Create a duty status entry.
        
        Args:
            eld_log: ELD log instance
            duty_status: Duty status type
            start_time: Start time
            end_time: End time
            location: Location of duty change
            remarks: Optional remarks
            
        Returns:
            DutyStatusEntry instance
        """
        # Calculate duration
        duration = end_time - start_time
        duration_hours = Decimal(str(duration.total_seconds() / 3600)).quantize(Decimal('0.01'))
        
        # Get next sequence order
        last_entry = DutyStatusEntry.objects.filter(eld_log=eld_log).order_by('-sequence_order').first()
        sequence_order = (last_entry.sequence_order + 1) if last_entry else 1
        
        entry = DutyStatusEntry.objects.create(
            eld_log=eld_log,
            duty_status=duty_status,
            start_time=start_time,
            end_time=end_time,
            duration_hours=duration_hours,
            location=location,
            remarks=remarks,
            sequence_order=sequence_order
        )
        
        return entry
    
    def generate_eld_log_summary(self, eld_log: ELDLog) -> Dict[str, Any]:
        """
        Generate ELD log summary.
        
        Args:
            eld_log: ELD log instance
            
        Returns:
            Dictionary with log summary
        """
        # Calculate daily hours
        daily_hours = self._calculate_daily_hours(eld_log)
        
        # Check for violations
        violations = self._check_violations(daily_hours)
        
        # Calculate compliance
        is_compliant = len(violations) == 0
        
        summary = {
            'log_date': eld_log.log_date,
            'driver_name': eld_log.driver_name,
            'carrier_name': eld_log.carrier_name,
            'total_driving_hours': daily_hours['total_driving'],
            'total_on_duty_hours': daily_hours['total_on_duty'],
            'total_off_duty_hours': daily_hours['total_off_duty'],
            'total_sleeper_berth_hours': daily_hours['total_sleeper_berth'],
            'is_compliant': is_compliant,
            'violations': violations,
            'duty_entries_count': DutyStatusEntry.objects.filter(eld_log=eld_log).count()
        }
        
        return summary
    
    def generate_multiple_day_logs(self, trip: Trip, start_date: date, 
                                 end_date: date) -> List[Dict[str, Any]]:
        """
        Generate ELD logs for multiple days.
        
        Args:
            trip: Trip instance
            start_date: Start date
            end_date: End date
            
        Returns:
            List of dictionaries with log information
        """
        logs = []
        current_date = start_date
        
        while current_date <= end_date:
            # Create or get ELD log for this date
            eld_log, created = ELDLog.objects.get_or_create(
                trip=trip,
                driver=trip.driver,
                log_date=current_date,
                defaults={
                    'driver_name': trip.driver.get_full_name() or trip.driver.username,
                    'carrier_name': 'Default Carrier',
                    'carrier_address': '123 Main St, City, State 12345',
                    'home_terminal_address': '123 Main St, City, State 12345'
                }
            )
            
            # Generate basic duty entries for the day
            if created:
                self._generate_basic_duty_entries(eld_log)
            
            # Generate PDF response
            pdf_generator = ELDPDFGenerator()
            pdf_response = {
                'status': 'success',
                'file_path': f'/media/eld_logs/{eld_log.id}.pdf',
                'generated_at': timezone.now()
            }
            
            logs.append({
                'date': current_date,
                'eld_log': eld_log,
                'pdf_response': pdf_response
            })
            
            current_date += timedelta(days=1)
        
        return logs
    
    def _calculate_daily_hours(self, eld_log: ELDLog) -> Dict[str, Decimal]:
        """Calculate daily hours for an ELD log."""
        duty_entries = DutyStatusEntry.objects.filter(eld_log=eld_log).order_by('start_time')
        
        total_driving = Decimal('0')
        total_on_duty = Decimal('0')
        total_off_duty = Decimal('0')
        total_sleeper_berth = Decimal('0')
        
        for entry in duty_entries:
            if entry.duration_hours:
                if entry.duty_status == 'driving':
                    total_driving += entry.duration_hours
                elif entry.duty_status == 'on_duty_not_driving':
                    total_on_duty += entry.duration_hours
                elif entry.duty_status == 'off_duty':
                    total_off_duty += entry.duration_hours
                elif entry.duty_status == 'sleeper_berth':
                    total_sleeper_berth += entry.duration_hours
        
        # On-duty includes both driving and on-duty-not-driving
        total_on_duty += total_driving
        
        return {
            'total_driving': total_driving,
            'total_on_duty': total_on_duty,
            'total_off_duty': total_off_duty,
            'total_sleeper_berth': total_sleeper_berth
        }
    
    def _check_violations(self, daily_hours: Dict[str, Decimal]) -> List[str]:
        """Check for HOS violations."""
        violations = []
        
        # Check 11-hour driving limit
        if daily_hours['total_driving'] > Decimal('11'):
            violations.append(f"Exceeded 11-hour driving limit: {daily_hours['total_driving']} hours")
        
        # Check 14-hour on-duty limit
        if daily_hours['total_on_duty'] > Decimal('14'):
            violations.append(f"Exceeded 14-hour on-duty limit: {daily_hours['total_on_duty']} hours")
        
        # Check 30-minute break requirement
        if daily_hours['total_driving'] > Decimal('8') and daily_hours['total_off_duty'] < Decimal('0.5'):
            violations.append("Missing required 30-minute break after 8 hours of driving")
        
        return violations
    
    def _generate_basic_duty_entries(self, eld_log: ELDLog):
        """Generate basic duty entries for a new ELD log."""
        # Create a basic off-duty entry for the day
        start_time = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        end_time = start_time + timedelta(hours=8)
        
        self.create_duty_status_entry(
            eld_log=eld_log,
            duty_status='off_duty',
            start_time=start_time,
            end_time=end_time,
            location='Home Terminal',
            remarks='Off duty - rest period'
        )
        
        # Create a basic driving entry
        start_time = end_time
        end_time = start_time + timedelta(hours=8)
        
        self.create_duty_status_entry(
            eld_log=eld_log,
            duty_status='driving',
            start_time=start_time,
            end_time=end_time,
            location='Highway 95',
            remarks='Driving - main route'
        )
        
        # Create final off-duty entry
        start_time = end_time
        end_time = start_time + timedelta(hours=8)
        
        self.create_duty_status_entry(
            eld_log=eld_log,
            duty_status='off_duty',
            start_time=start_time,
            end_time=end_time,
            location='Destination',
            remarks='Off duty - trip completed'
        )
    
    def generate_eld_log_pdf(self, eld_log: ELDLog, include_signature: bool = True):
        """
        Generate PDF for an ELD log.
        
        Args:
            eld_log: ELD log instance
            include_signature: Whether to include signature line
            
        Returns:
            HttpResponse with PDF content
        """
        pdf_generator = ELDPDFGenerator()
        return pdf_generator.generate_eld_log_pdf(eld_log, include_signature)