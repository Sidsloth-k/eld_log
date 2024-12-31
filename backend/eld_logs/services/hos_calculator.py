"""
Hours of Service (HOS) calculation service.
"""
from decimal import Decimal
from typing import Dict, Any, List
from django.utils import timezone
from datetime import date, timedelta
from ..models import ELDLog, DutyStatusEntry, HoursOfServiceCalculation


class HOSCalculatorService:
    """Service for Hours of Service calculations."""
    
    def calculate_daily_hours(self, eld_log: ELDLog) -> Dict[str, Decimal]:
        """
        Calculate daily hours for an ELD log.
        
        Args:
            eld_log: ELD log instance
            
        Returns:
            Dictionary with daily hour calculations
        """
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
            'total_sleeper_berth': total_sleeper_berth,
            'total_hours': total_on_duty
        }
    
    def calculate_weekly_hours(self, driver, end_date: date) -> Dict[str, Any]:
        """
        Calculate weekly hours for a driver.
        
        Args:
            driver: Driver user instance
            end_date: End date for calculation
            
        Returns:
            Dictionary with weekly hour calculations
        """
        start_date = end_date - timedelta(days=7)
        
        # Get all ELD logs for the past 7 days
        eld_logs = ELDLog.objects.filter(
            driver=driver,
            log_date__gte=start_date,
            log_date__lte=end_date
        ).order_by('log_date')
        
        total_hours = Decimal('0')
        daily_breakdown = []
        
        for eld_log in eld_logs:
            daily_hours = self.calculate_daily_hours(eld_log)
            total_hours += daily_hours['total_on_duty']
            daily_breakdown.append({
                'date': eld_log.log_date,
                'hours': daily_hours['total_on_duty']
            })
        
        return {
            'total_hours': total_hours,
            'daily_breakdown': daily_breakdown,
            'start_date': start_date,
            'end_date': end_date
        }
    
    def check_daily_violations(self, daily_hours: Dict[str, Decimal]) -> Dict[str, Any]:
        """
        Check for daily HOS violations.
        
        Args:
            daily_hours: Dictionary with daily hour calculations
            
        Returns:
            Dictionary with violation analysis
        """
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
        
        has_violations = len(violations) > 0
        is_compliant = not has_violations
        
        return {
            'has_violations': has_violations,
            'is_compliant': is_compliant,
            'violations': violations
        }
    
    def check_weekly_violations(self, weekly_hours: Dict[str, Any]) -> Dict[str, Any]:
        """
        Check for weekly HOS violations.
        
        Args:
            weekly_hours: Dictionary with weekly hour calculations
            
        Returns:
            Dictionary with violation analysis
        """
        violations = []
        
        # Check 70-hour/8-day limit
        if weekly_hours['total_hours'] > Decimal('70'):
            violations.append(f"Exceeded 70-hour/8-day limit: {weekly_hours['total_hours']} hours")
        
        has_violations = len(violations) > 0
        is_compliant = not has_violations
        
        return {
            'has_violations': has_violations,
            'is_compliant': is_compliant,
            'violations': violations
        }
    
    def calculate_hos_compliance(self, eld_log: ELDLog) -> HoursOfServiceCalculation:
        """
        Calculate complete HOS compliance for an ELD log.
        
        Args:
            eld_log: ELD log instance
            
        Returns:
            HoursOfServiceCalculation instance
        """
        # Calculate daily hours
        daily_hours = self.calculate_daily_hours(eld_log)
        
        # Calculate weekly hours
        weekly_hours = self.calculate_weekly_hours(eld_log.driver, eld_log.log_date)
        
        # Check for violations
        daily_violations = self.check_daily_violations(daily_hours)
        weekly_violations = self.check_weekly_violations(weekly_hours)
        
        # Calculate hours available tomorrow
        hours_available_tomorrow_70hr = max(Decimal('0'), Decimal('70') - weekly_hours['total_hours'])
        hours_available_tomorrow_60hr = max(Decimal('0'), Decimal('60') - weekly_hours['total_hours'])
        
        # Create HOS calculation record
        hos_calc = HoursOfServiceCalculation.objects.create(
            eld_log=eld_log,
            total_driving_hours=daily_hours['total_driving'],
            total_on_duty_hours=daily_hours['total_on_duty'],
            total_off_duty_hours=daily_hours['total_off_duty'],
            total_sleeper_berth_hours=daily_hours['total_sleeper_berth'],
            hours_last_7_days=weekly_hours['total_hours'],
            hours_available_tomorrow_70hr=hours_available_tomorrow_70hr,
            hours_last_5_days=weekly_hours['total_hours'],  # Simplified for now
            hours_available_tomorrow_60hr=hours_available_tomorrow_60hr,
            has_daily_violation=daily_violations['has_violations'],
            has_weekly_violation=weekly_violations['has_violations'],
            violation_description='; '.join(daily_violations['violations'] + weekly_violations['violations'])
        )
        
        return hos_calc