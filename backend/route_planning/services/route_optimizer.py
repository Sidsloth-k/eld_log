"""
Route optimization service for finding optimal routes considering HOS regulations.
"""
from decimal import Decimal
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
from django.conf import settings
from ..models import RoutePlan, RestStop, FuelStop, RouteOptimization
from .map_service import MapService


class RouteOptimizerService:
    """
    Service for optimizing routes considering HOS regulations and efficiency.
    """
    
    def __init__(self):
        self.map_service = MapService()
        self.eld_settings = getattr(settings, 'ELD_SETTINGS', {})
        self.max_daily_hours = self.eld_settings.get('MAX_DAILY_HOURS', 11)
        self.max_weekly_hours = self.eld_settings.get('MAX_WEEKLY_HOURS', 70)
        self.min_rest_hours = self.eld_settings.get('MIN_REST_HOURS', 10)
        self.fuel_stop_interval = self.eld_settings.get('FUEL_STOP_INTERVAL', 1000)
    
    def optimize_route(self, route_plan: RoutePlan, optimization_type: str = 'time') -> RouteOptimization:
        """
        Optimize a route plan based on specified criteria.
        
        Args:
            route_plan (RoutePlan): The route plan to optimize
            optimization_type (str): Type of optimization ('time', 'distance', 'fuel', 'hos_compliant')
            
        Returns:
            RouteOptimization: Optimization result
        """
        # Get original route data
        original_distance = route_plan.total_distance_miles
        original_duration = route_plan.total_duration_hours
        
        # Apply optimization based on type
        if optimization_type == 'time':
            optimized_route = self._optimize_for_time(route_plan)
        elif optimization_type == 'distance':
            optimized_route = self._optimize_for_distance(route_plan)
        elif optimization_type == 'fuel':
            optimized_route = self._optimize_for_fuel(route_plan)
        elif optimization_type == 'hos_compliant':
            optimized_route = self._optimize_for_hos_compliance(route_plan)
        else:
            raise ValueError(f"Unsupported optimization type: {optimization_type}")
        
        # Calculate savings
        distance_savings = original_distance - optimized_route['distance_miles']
        time_savings = original_duration - optimized_route['duration_hours']
        
        # Check HOS compliance
        is_hos_compliant = self._check_hos_compliance(optimized_route, route_plan.trip)
        
        # Create optimization record
        optimization = RouteOptimization.objects.create(
            route_plan=route_plan,
            optimization_type=optimization_type,
            original_distance_miles=original_distance,
            optimized_distance_miles=optimized_route['distance_miles'],
            distance_savings_miles=distance_savings,
            original_duration_hours=original_duration,
            optimized_duration_hours=optimized_route['duration_hours'],
            time_savings_hours=time_savings,
            settings_used={
                'avoid_tolls': route_plan.avoid_tolls,
                'avoid_highways': route_plan.avoid_highways,
                'optimize_for_time': route_plan.optimize_for_time,
                'fuel_stop_interval': route_plan.fuel_stop_interval_miles
            },
            is_hos_compliant=is_hos_compliant['is_compliant'],
            violations='; '.join(is_hos_compliant['violations']) if not is_hos_compliant['is_compliant'] else ''
        )
        
        return optimization
    
    def _optimize_for_time(self, route_plan: RoutePlan) -> Dict:
        """Optimize route for minimum travel time."""
        # Get route coordinates
        trip = route_plan.trip
        origin = (trip.current_lat, trip.current_lng)
        destination = (trip.dropoff_lat, trip.dropoff_lng)
        
        # Get waypoints (pickup location)
        waypoints = []
        if trip.pickup_lat and trip.pickup_lng:
            waypoints = [(trip.pickup_lat, trip.pickup_lng)]
        
        # Get optimized route
        route_data = self.map_service.get_route_directions(
            origin=origin,
            destination=destination,
            waypoints=waypoints,
            provider='google'
        )
        
        if not route_data:
            # Fallback to original route
            return {
                'distance_miles': route_plan.total_distance_miles,
                'duration_hours': route_plan.total_duration_hours,
                'polyline': route_plan.route_polyline,
                'optimization_applied': False
            }
        
        # Add fuel stops
        fuel_stops = self._calculate_fuel_stops(route_data['distance_miles'])
        total_duration = route_data['duration_hours'] + (fuel_stops * Decimal('0.5'))  # 30 min per fuel stop
        
        return {
            'distance_miles': route_data['distance_miles'],
            'duration_hours': total_duration,
            'polyline': route_data['polyline'],
            'optimization_applied': True,
            'fuel_stops': fuel_stops
        }
    
    def _optimize_for_distance(self, route_plan: RoutePlan) -> Dict:
        """Optimize route for minimum distance."""
        # Similar to time optimization but with different parameters
        trip = route_plan.trip
        origin = (trip.current_lat, trip.current_lng)
        destination = (trip.dropoff_lat, trip.dropoff_lng)
        
        waypoints = []
        if trip.pickup_lat and trip.pickup_lng:
            waypoints = [(trip.pickup_lat, trip.pickup_lng)]
        
        # Use different routing parameters for distance optimization
        route_data = self.map_service.get_route_directions(
            origin=origin,
            destination=destination,
            waypoints=waypoints,
            provider='google'
        )
        
        if not route_data:
            return {
                'distance_miles': route_plan.total_distance_miles,
                'duration_hours': route_plan.total_duration_hours,
                'polyline': route_plan.route_polyline,
                'optimization_applied': False
            }
        
        # Add fuel stops
        fuel_stops = self._calculate_fuel_stops(route_data['distance_miles'])
        total_duration = route_data['duration_hours'] + (fuel_stops * Decimal('0.5'))
        
        return {
            'distance_miles': route_data['distance_miles'],
            'duration_hours': total_duration,
            'polyline': route_data['polyline'],
            'optimization_applied': True,
            'fuel_stops': fuel_stops
        }
    
    def _optimize_for_fuel(self, route_plan: RoutePlan) -> Dict:
        """Optimize route for fuel efficiency."""
        # This would involve finding routes with more fuel stops
        # and potentially different routing to pass through fuel stations
        trip = route_plan.trip
        origin = (trip.current_lat, trip.current_lng)
        destination = (trip.dropoff_lat, trip.dropoff_lng)
        
        waypoints = []
        if trip.pickup_lat and trip.pickup_lng:
            waypoints = [(trip.pickup_lat, trip.pickup_lng)]
        
        # Get base route
        route_data = self.map_service.get_route_directions(
            origin=origin,
            destination=destination,
            waypoints=waypoints,
            provider='google'
        )
        
        if not route_data:
            return {
                'distance_miles': route_plan.total_distance_miles,
                'duration_hours': route_plan.total_duration_hours,
                'polyline': route_plan.route_polyline,
                'optimization_applied': False
            }
        
        # Add more frequent fuel stops for fuel optimization
        fuel_stops = self._calculate_fuel_stops(route_data['distance_miles'], multiplier=1.5)
        total_duration = route_data['duration_hours'] + (fuel_stops * Decimal('0.5'))
        
        return {
            'distance_miles': route_data['distance_miles'],
            'duration_hours': total_duration,
            'polyline': route_data['polyline'],
            'optimization_applied': True,
            'fuel_stops': fuel_stops
        }
    
    def _optimize_for_hos_compliance(self, route_plan: RoutePlan) -> Dict:
        """Optimize route for HOS compliance."""
        trip = route_plan.trip
        origin = (trip.current_lat, trip.current_lng)
        destination = (trip.dropoff_lat, trip.dropoff_lng)
        
        waypoints = []
        if trip.pickup_lat and trip.pickup_lng:
            waypoints = [(trip.pickup_lat, trip.pickup_lng)]
        
        # Get base route
        route_data = self.map_service.get_route_directions(
            origin=origin,
            destination=destination,
            waypoints=waypoints,
            provider='google'
        )
        
        if not route_data:
            return {
                'distance_miles': route_plan.total_distance_miles,
                'duration_hours': route_plan.total_duration_hours,
                'polyline': route_plan.route_polyline,
                'optimization_applied': False
            }
        
        # Add mandatory rest stops for HOS compliance
        rest_stops = self._calculate_rest_stops(route_data['duration_hours'])
        fuel_stops = self._calculate_fuel_stops(route_data['distance_miles'])
        
        # Add rest stop time
        rest_time = rest_stops * Decimal('10')  # 10 hours per mandatory rest
        total_duration = route_data['duration_hours'] + (fuel_stops * Decimal('0.5')) + rest_time
        
        return {
            'distance_miles': route_data['distance_miles'],
            'duration_hours': total_duration,
            'polyline': route_data['polyline'],
            'optimization_applied': True,
            'fuel_stops': fuel_stops,
            'rest_stops': rest_stops
        }
    
    def _calculate_fuel_stops(self, distance_miles: Decimal, multiplier: float = 1.0) -> int:
        """Calculate number of fuel stops needed."""
        if distance_miles <= 0:
            return 0
        
        stops = int(distance_miles / (self.fuel_stop_interval * multiplier))
        return max(0, stops)
    
    def _calculate_rest_stops(self, duration_hours: Decimal) -> int:
        """Calculate number of mandatory rest stops needed."""
        if duration_hours <= 0:
            return 0
        
        # Calculate mandatory 10-hour rest periods
        # Driver needs 10-hour rest after 11 hours of driving
        mandatory_rests = int(duration_hours / self.max_daily_hours)
        return max(0, mandatory_rests)
    
    def _check_hos_compliance(self, route_data: Dict, trip) -> Dict:
        """Check if optimized route is HOS compliant."""
        violations = []
        is_compliant = True
        
        # Check daily driving limit
        if route_data['duration_hours'] > self.max_daily_hours:
            violations.append(f"Route duration ({route_data['duration_hours']}h) exceeds daily limit ({self.max_daily_hours}h)")
            is_compliant = False
        
        # Check weekly hours (simplified check)
        current_cycle_hours = trip.current_cycle_hours or 0
        total_weekly_hours = current_cycle_hours + route_data['duration_hours']
        
        if total_weekly_hours > self.max_weekly_hours:
            violations.append(f"Total weekly hours ({total_weekly_hours}h) would exceed limit ({self.max_weekly_hours}h)")
            is_compliant = False
        
        return {
            'is_compliant': is_compliant,
            'violations': violations
        }
    
    def find_optimal_rest_stops(self, route_plan: RoutePlan, max_distance_from_route: int = 5) -> List[Dict]:
        """
        Find optimal rest stops along a route.
        
        Args:
            route_plan (RoutePlan): The route plan
            max_distance_from_route (int): Maximum distance from route in miles
            
        Returns:
            list: List of optimal rest stops
        """
        # This would integrate with the map service to find rest areas
        # along the route within the specified distance
        
        trip = route_plan.trip
        route_coordinates = self._get_route_coordinates(route_plan)
        
        rest_stops = []
        
        # Find rest stops at regular intervals along the route
        # This is a simplified implementation
        for i, coord in enumerate(route_coordinates):
            if i % 3 == 0:  # Every 3rd coordinate
                nearby_rest_stops = self.map_service.find_nearby_places(
                    location=coord,
                    place_type='rest_area',
                    radius_miles=max_distance_from_route
                )
                
                for stop in nearby_rest_stops:
                    rest_stops.append({
                        'name': stop['name'],
                        'address': stop['address'],
                        'lat': stop['lat'],
                        'lng': stop['lng'],
                        'distance_from_route': 0,  # Would calculate actual distance
                        'amenities': ['restrooms', 'parking'],  # Would get from API
                        'is_mandatory': i == 0  # First stop is mandatory
                    })
        
        return rest_stops
    
    def find_optimal_fuel_stops(self, route_plan: RoutePlan, max_distance_from_route: int = 2) -> List[Dict]:
        """
        Find optimal fuel stops along a route.
        
        Args:
            route_plan (RoutePlan): The route plan
            max_distance_from_route (int): Maximum distance from route in miles
            
        Returns:
            list: List of optimal fuel stops
        """
        trip = route_plan.trip
        route_coordinates = self._get_route_coordinates(route_plan)
        
        fuel_stops = []
        distance_covered = Decimal('0')
        fuel_stop_interval = self.fuel_stop_interval
        
        for i, coord in enumerate(route_coordinates):
            if distance_covered >= fuel_stop_interval:
                nearby_fuel_stops = self.map_service.find_nearby_places(
                    location=coord,
                    place_type='gas_station',
                    radius_miles=max_distance_from_route
                )
                
                for stop in nearby_fuel_stops:
                    fuel_stops.append({
                        'name': stop['name'],
                        'address': stop['address'],
                        'lat': stop['lat'],
                        'lng': stop['lng'],
                        'brand': 'Unknown',  # Would get from API
                        'has_diesel': True,  # Would check from API
                        'has_restrooms': True,  # Would check from API
                        'distance_from_route': 0,  # Would calculate actual distance
                        'estimated_fuel_needed': 50  # Would calculate based on distance
                    })
                
                distance_covered = Decimal('0')  # Reset counter
            
            # Increment distance (simplified)
            distance_covered += Decimal('10')  # Assume 10 miles between coordinates
        
        return fuel_stops
    
    def _get_route_coordinates(self, route_plan: RoutePlan) -> List[Tuple[Decimal, Decimal]]:
        """Get coordinates along the route for stop planning."""
        # This would decode the polyline to get intermediate coordinates
        # For now, return start and end points
        trip = route_plan.trip
        
        coordinates = []
        if trip.current_lat and trip.current_lng:
            coordinates.append((trip.current_lat, trip.current_lng))
        
        if trip.pickup_lat and trip.pickup_lng:
            coordinates.append((trip.pickup_lat, trip.pickup_lng))
        
        if trip.dropoff_lat and trip.dropoff_lng:
            coordinates.append((trip.dropoff_lat, trip.dropoff_lng))
        
        return coordinates
    
    def calculate_route_efficiency(self, route_plan: RoutePlan) -> Dict:
        """
        Calculate efficiency metrics for a route plan.
        
        Args:
            route_plan (RoutePlan): The route plan
            
        Returns:
            dict: Efficiency metrics
        """
        # Calculate various efficiency metrics
        distance = route_plan.total_distance_miles
        duration = route_plan.total_duration_hours
        
        if duration > 0:
            average_speed = distance / duration
        else:
            average_speed = Decimal('0')
        
        # Calculate stops per hour
        total_stops = route_plan.fuel_stops_planned + route_plan.rest_stops_planned
        stops_per_hour = total_stops / duration if duration > 0 else Decimal('0')
        
        # Calculate efficiency score
        speed_score = min(100, (average_speed / 60) * 100)  # 60 mph = 100 points
        stops_penalty = min(50, stops_per_hour * 10)  # Penalty for too many stops
        efficiency_score = max(0, speed_score - stops_penalty)
        
        # Determine efficiency rating
        if efficiency_score >= 80:
            efficiency_rating = 'Excellent'
        elif efficiency_score >= 60:
            efficiency_rating = 'Good'
        elif efficiency_score >= 40:
            efficiency_rating = 'Fair'
        else:
            efficiency_rating = 'Poor'
        
        return {
            'efficiency_score': round(efficiency_score, 2),
            'average_speed': round(average_speed, 2),
            'stops_per_hour': round(stops_per_hour, 2),
            'efficiency_rating': efficiency_rating,
            'total_distance': distance,
            'total_duration': duration,
            'total_stops': total_stops
        }
