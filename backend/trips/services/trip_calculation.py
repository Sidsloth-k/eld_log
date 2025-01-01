"""
Trip calculation service for business logic.
"""
from decimal import Decimal
from typing import Dict, Any


class TripCalculationService:
    """Service for trip-related calculations."""
    
    def calculate_trip_duration(self, distance_miles: Decimal) -> Decimal:
        """
        Calculate trip duration based on distance.
        
        Args:
            distance_miles: Distance in miles
            
        Returns:
            Duration in hours
        """
        if not distance_miles or distance_miles <= 0:
            return Decimal('0')
        
        # Assume average speed of 55 mph for trucking
        average_speed = Decimal('55')
        duration = distance_miles / average_speed
        
        return duration.quantize(Decimal('0.01'))
    
    def calculate_fuel_stops_needed(self, distance_miles: Decimal) -> int:
        """
        Calculate number of fuel stops needed.
        
        Args:
            distance_miles: Distance in miles
            
        Returns:
            Number of fuel stops needed
        """
        if not distance_miles or distance_miles <= 0:
            return 0
        
        # Assume truck can go 1000 miles on a full tank
        miles_per_tank = Decimal('1000')
        stops_needed = (distance_miles / miles_per_tank).quantize(Decimal('1'), rounding='ROUND_UP')
        
        return int(stops_needed)
    
    def calculate_rest_stops_needed(self, duration_hours: Decimal) -> Dict[str, Any]:
        """
        Calculate rest stops needed based on HOS regulations.
        
        Args:
            duration_hours: Trip duration in hours
            
        Returns:
            Dictionary with rest stop calculations
        """
        if not duration_hours or duration_hours <= 0:
            return {
                'mandatory_10hr_rests': 0,
                'mandatory_30min_breaks': 0,
                'total_rest_stops': 0
            }
        
        # Calculate mandatory 10-hour rest periods
        # Driver can work maximum 14 hours, then needs 10-hour rest
        work_cycle_hours = Decimal('24')  # 14 hours work + 10 hours rest
        mandatory_10hr_rests = (duration_hours / work_cycle_hours).quantize(Decimal('1'), rounding='ROUND_UP')
        
        # Calculate mandatory 30-minute breaks
        # One break required for every 8 hours of driving
        mandatory_30min_breaks = (duration_hours / Decimal('8')).quantize(Decimal('1'), rounding='ROUND_UP')
        
        total_rest_stops = mandatory_10hr_rests + mandatory_30min_breaks
        
        return {
            'mandatory_10hr_rests': int(mandatory_10hr_rests),
            'mandatory_30min_breaks': int(mandatory_30min_breaks),
            'total_rest_stops': int(total_rest_stops)
        }
    
    def calculate_hours_of_service_impact(self, trip_duration_hours: Decimal, current_cycle_hours: Decimal) -> Dict[str, Any]:
        """
        Calculate HOS impact for the trip.
        
        Args:
            trip_duration_hours: Planned trip duration
            current_cycle_hours: Current hours in the 70-hour cycle
            
        Returns:
            Dictionary with HOS impact analysis
        """
        # HOS limits
        daily_driving_limit = Decimal('11')
        daily_on_duty_limit = Decimal('14')
        weekly_limit = Decimal('70')
        
        # Calculate if trip will exceed limits
        will_exceed_daily_limit = trip_duration_hours > daily_driving_limit
        will_exceed_weekly_limit = (current_cycle_hours + trip_duration_hours) > weekly_limit
        
        # Calculate remaining hours
        hours_remaining_daily = max(Decimal('0'), daily_driving_limit - trip_duration_hours)
        hours_remaining_weekly = max(Decimal('0'), weekly_limit - current_cycle_hours - trip_duration_hours)
        
        # Determine if trip can be completed
        can_complete_trip = not will_exceed_daily_limit and not will_exceed_weekly_limit
        
        # Generate recommendations
        recommendations = []
        if will_exceed_daily_limit:
            recommendations.append("Trip exceeds daily driving limit. Consider splitting into multiple days.")
        if will_exceed_weekly_limit:
            recommendations.append("Trip exceeds weekly limit. Wait for cycle reset or reduce trip duration.")
        if not recommendations:
            recommendations.append("Trip is compliant with HOS regulations.")
        
        return {
            'will_exceed_daily_limit': will_exceed_daily_limit,
            'will_exceed_weekly_limit': will_exceed_weekly_limit,
            'hours_remaining_daily': hours_remaining_daily,
            'hours_remaining_weekly': hours_remaining_weekly,
            'can_complete_trip': can_complete_trip,
            'recommendations': recommendations
        }
    
    def calculate_optimal_start_time(self, trip_duration_hours: Decimal, current_cycle_hours: Decimal) -> Dict[str, Any]:
        """
        Calculate optimal start time for the trip.
        
        Args:
            trip_duration_hours: Planned trip duration
            current_cycle_hours: Current hours in the 70-hour cycle
            
        Returns:
            Dictionary with optimal start time analysis
        """
        from datetime import datetime, timedelta
        
        # Check if can start immediately
        can_start_immediately = current_cycle_hours + trip_duration_hours <= Decimal('70')
        
        # Calculate hours until available (if not immediately)
        hours_until_available = Decimal('0')
        if not can_start_immediately:
            hours_until_available = Decimal('70') - current_cycle_hours
        
        # Calculate optimal start time (simplified - just add hours to current time)
        optimal_start_time = datetime.now() + timedelta(hours=float(hours_until_available))
        
        # Generate recommendations
        recommendations = []
        if can_start_immediately:
            recommendations.append("Trip can start immediately.")
        else:
            recommendations.append(f"Wait {hours_until_available} hours before starting trip.")
            recommendations.append("Consider taking a 34-hour restart to reset cycle.")
        
        return {
            'optimal_start_time': optimal_start_time,
            'can_start_immediately': can_start_immediately,
            'hours_until_available': hours_until_available,
            'recommendations': recommendations
        }
    
    def calculate_trip_efficiency_score(self, distance_miles: Decimal, duration_hours: Decimal, 
                                      fuel_stops: int, rest_stops: int) -> Dict[str, Any]:
        """
        Calculate trip efficiency score.
        
        Args:
            distance_miles: Trip distance
            duration_hours: Trip duration
            fuel_stops: Number of fuel stops
            rest_stops: Number of rest stops
            
        Returns:
            Dictionary with efficiency analysis
        """
        if not distance_miles or not duration_hours or duration_hours <= 0:
            return {
                'efficiency_score': 0,
                'average_speed': 0,
                'stops_per_hour': 0,
                'efficiency_rating': 'Poor',
                'recommendations': ['Invalid trip parameters']
            }
        
        # Calculate average speed
        average_speed = distance_miles / duration_hours
        
        # Calculate stops per hour
        total_stops = fuel_stops + rest_stops
        stops_per_hour = total_stops / duration_hours if duration_hours > 0 else 0
        
        # Calculate efficiency score (0-100)
        # Higher speed and fewer stops = higher score
        speed_score = min(100, (average_speed / Decimal('60')) * 100)  # 60 mph = 100 points
        stops_score = max(0, 100 - (stops_per_hour * 20))  # Each stop per hour reduces by 20 points
        efficiency_score = (speed_score + stops_score) / 2
        
        # Determine efficiency rating
        if efficiency_score >= 80:
            efficiency_rating = 'Excellent'
        elif efficiency_score >= 60:
            efficiency_rating = 'Good'
        elif efficiency_score >= 40:
            efficiency_rating = 'Fair'
        else:
            efficiency_rating = 'Poor'
        
        # Generate recommendations
        recommendations = []
        if average_speed < Decimal('50'):
            recommendations.append("Consider route optimization to improve average speed.")
        if stops_per_hour > 0.5:
            recommendations.append("Consider consolidating stops to improve efficiency.")
        if efficiency_score >= 80:
            recommendations.append("Trip is highly efficient.")
        
        return {
            'efficiency_score': efficiency_score.quantize(Decimal('0.01')),
            'average_speed': average_speed.quantize(Decimal('0.01')),
            'stops_per_hour': stops_per_hour.quantize(Decimal('0.01')),
            'efficiency_rating': efficiency_rating,
            'recommendations': recommendations
        }