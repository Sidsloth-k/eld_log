"""
Map service for route planning and geocoding.
"""
import requests
from decimal import Decimal
from django.conf import settings
from typing import Dict, List, Optional, Tuple


class MapService:
    """
    Service for interacting with map APIs and geocoding services.
    """
    
    def __init__(self):
        self.google_maps_api_key = getattr(settings, 'GOOGLE_MAPS_API_KEY', None)
        self.mapbox_api_key = getattr(settings, 'MAPBOX_API_KEY', None)
        self.default_provider = 'google'  # or 'mapbox'
    
    def geocode_address(self, address: str, provider: str = None) -> Optional[Dict]:
        """
        Geocode an address to get coordinates.
        
        Args:
            address (str): Address to geocode
            provider (str): Map provider ('google' or 'mapbox')
            
        Returns:
            dict: Geocoding result with lat, lng, formatted_address
        """
        provider = provider or self.default_provider
        
        if provider == 'google':
            return self._geocode_google(address)
        elif provider == 'mapbox':
            return self._geocode_mapbox(address)
        else:
            raise ValueError(f"Unsupported map provider: {provider}")
    
    def _geocode_google(self, address: str) -> Optional[Dict]:
        """Geocode using Google Maps API."""
        if not self.google_maps_api_key:
            raise ValueError("Google Maps API key not configured")
        
        url = "https://maps.googleapis.com/maps/api/geocode/json"
        params = {
            'address': address,
            'key': self.google_maps_api_key
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data['status'] == 'OK' and data['results']:
                result = data['results'][0]
                location = result['geometry']['location']
                return {
                    'lat': Decimal(str(location['lat'])),
                    'lng': Decimal(str(location['lng'])),
                    'formatted_address': result['formatted_address'],
                    'place_id': result.get('place_id'),
                    'provider': 'google'
                }
            else:
                return None
                
        except requests.RequestException as e:
            raise Exception(f"Geocoding failed: {str(e)}")
    
    def _geocode_mapbox(self, address: str) -> Optional[Dict]:
        """Geocode using Mapbox API."""
        if not self.mapbox_api_key:
            raise ValueError("Mapbox API key not configured")
        
        url = "https://api.mapbox.com/geocoding/v5/mapbox.places/{}.json".format(
            address.replace(' ', '%20')
        )
        params = {
            'access_token': self.mapbox_api_key,
            'limit': 1
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data['features']:
                feature = data['features'][0]
                coordinates = feature['center']
                return {
                    'lat': Decimal(str(coordinates[1])),
                    'lng': Decimal(str(coordinates[0])),
                    'formatted_address': feature['place_name'],
                    'place_id': feature.get('id'),
                    'provider': 'mapbox'
                }
            else:
                return None
                
        except requests.RequestException as e:
            raise Exception(f"Geocoding failed: {str(e)}")
    
    def get_route_directions(self, origin: Tuple[Decimal, Decimal], 
                           destination: Tuple[Decimal, Decimal],
                           waypoints: List[Tuple[Decimal, Decimal]] = None,
                           provider: str = None) -> Optional[Dict]:
        """
        Get route directions between two points.
        
        Args:
            origin: (lat, lng) tuple for origin
            destination: (lat, lng) tuple for destination
            waypoints: List of (lat, lng) tuples for waypoints
            provider: Map provider ('google' or 'mapbox')
            
        Returns:
            dict: Route information with distance, duration, polyline
        """
        provider = provider or self.default_provider
        
        if provider == 'google':
            return self._get_route_google(origin, destination, waypoints)
        elif provider == 'mapbox':
            return self._get_route_mapbox(origin, destination, waypoints)
        else:
            raise ValueError(f"Unsupported map provider: {provider}")
    
    def _get_route_google(self, origin: Tuple[Decimal, Decimal], 
                         destination: Tuple[Decimal, Decimal],
                         waypoints: List[Tuple[Decimal, Decimal]] = None) -> Optional[Dict]:
        """Get route using Google Maps API."""
        if not self.google_maps_api_key:
            raise ValueError("Google Maps API key not configured")
        
        url = "https://maps.googleapis.com/maps/api/directions/json"
        
        # Format coordinates
        origin_str = f"{origin[0]},{origin[1]}"
        destination_str = f"{destination[0]},{destination[1]}"
        
        params = {
            'origin': origin_str,
            'destination': destination_str,
            'key': self.google_maps_api_key,
            'units': 'imperial',  # Use miles
            'avoid': 'tolls'  # Avoid tolls by default
        }
        
        if waypoints:
            waypoint_str = '|'.join([f"{wp[0]},{wp[1]}" for wp in waypoints])
            params['waypoints'] = waypoint_str
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data['status'] == 'OK' and data['routes']:
                route = data['routes'][0]
                leg = route['legs'][0]
                
                return {
                    'distance_miles': Decimal(str(leg['distance']['value']) / 1609.34),  # Convert meters to miles
                    'duration_hours': Decimal(str(leg['duration']['value']) / 3600),  # Convert seconds to hours
                    'polyline': route['overview_polyline']['points'],
                    'steps': self._parse_google_steps(route['legs']),
                    'provider': 'google'
                }
            else:
                return None
                
        except requests.RequestException as e:
            raise Exception(f"Route calculation failed: {str(e)}")
    
    def _get_route_mapbox(self, origin: Tuple[Decimal, Decimal], 
                         destination: Tuple[Decimal, Decimal],
                         waypoints: List[Tuple[Decimal, Decimal]] = None) -> Optional[Dict]:
        """Get route using Mapbox API."""
        if not self.mapbox_api_key:
            raise ValueError("Mapbox API key not configured")
        
        # Format coordinates
        coordinates = f"{origin[1]},{origin[0]}"  # Mapbox uses lng,lat
        if waypoints:
            for wp in waypoints:
                coordinates += f";{wp[1]},{wp[0]}"
        coordinates += f";{destination[1]},{destination[0]}"
        
        url = f"https://api.mapbox.com/directions/v5/mapbox/driving/{coordinates}"
        params = {
            'access_token': self.mapbox_api_key,
            'geometries': 'polyline',
            'overview': 'full',
            'steps': 'true'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data['routes']:
                route = data['routes'][0]
                
                return {
                    'distance_miles': Decimal(str(route['distance']) * 0.000621371),  # Convert meters to miles
                    'duration_hours': Decimal(str(route['duration']) / 3600),  # Convert seconds to hours
                    'polyline': route['geometry'],
                    'steps': self._parse_mapbox_steps(route['legs']),
                    'provider': 'mapbox'
                }
            else:
                return None
                
        except requests.RequestException as e:
            raise Exception(f"Route calculation failed: {str(e)}")
    
    def _parse_google_steps(self, legs: List[Dict]) -> List[Dict]:
        """Parse Google Maps route steps."""
        steps = []
        for leg in legs:
            for step in leg['steps']:
                steps.append({
                    'instruction': step['html_instructions'],
                    'distance_miles': Decimal(str(step['distance']['value']) / 1609.34),
                    'duration_hours': Decimal(str(step['duration']['value']) / 3600),
                    'start_location': {
                        'lat': Decimal(str(step['start_location']['lat'])),
                        'lng': Decimal(str(step['start_location']['lng']))
                    },
                    'end_location': {
                        'lat': Decimal(str(step['end_location']['lat'])),
                        'lng': Decimal(str(step['end_location']['lng']))
                    }
                })
        return steps
    
    def _parse_mapbox_steps(self, legs: List[Dict]) -> List[Dict]:
        """Parse Mapbox route steps."""
        steps = []
        for leg in legs:
            for step in leg['steps']:
                steps.append({
                    'instruction': step['maneuver']['instruction'],
                    'distance_miles': Decimal(str(step['distance']) * 0.000621371),
                    'duration_hours': Decimal(str(step['duration']) / 3600),
                    'start_location': {
                        'lat': Decimal(str(step['maneuver']['location'][1])),
                        'lng': Decimal(str(step['maneuver']['location'][0]))
                    },
                    'end_location': {
                        'lat': Decimal(str(step['maneuver']['location'][1])),
                        'lng': Decimal(str(step['maneuver']['location'][0]))
                    }
                })
        return steps
    
    def find_nearby_places(self, location: Tuple[Decimal, Decimal], 
                          place_type: str = 'gas_station',
                          radius_miles: int = 10,
                          provider: str = None) -> List[Dict]:
        """
        Find nearby places of a specific type.
        
        Args:
            location: (lat, lng) tuple for search center
            place_type: Type of place to search for
            radius_miles: Search radius in miles
            provider: Map provider ('google' or 'mapbox')
            
        Returns:
            list: List of nearby places
        """
        provider = provider or self.default_provider
        
        if provider == 'google':
            return self._find_nearby_google(location, place_type, radius_miles)
        elif provider == 'mapbox':
            return self._find_nearby_mapbox(location, place_type, radius_miles)
        else:
            raise ValueError(f"Unsupported map provider: {provider}")
    
    def _find_nearby_google(self, location: Tuple[Decimal, Decimal], 
                           place_type: str, radius_miles: int) -> List[Dict]:
        """Find nearby places using Google Places API."""
        if not self.google_maps_api_key:
            raise ValueError("Google Maps API key not configured")
        
        url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
        params = {
            'location': f"{location[0]},{location[1]}",
            'radius': radius_miles * 1609.34,  # Convert miles to meters
            'type': place_type,
            'key': self.google_maps_api_key
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            places = []
            for place in data.get('results', []):
                places.append({
                    'name': place['name'],
                    'address': place.get('vicinity', ''),
                    'lat': Decimal(str(place['geometry']['location']['lat'])),
                    'lng': Decimal(str(place['geometry']['location']['lng'])),
                    'rating': place.get('rating', 0),
                    'place_id': place.get('place_id'),
                    'provider': 'google'
                })
            
            return places
            
        except requests.RequestException as e:
            raise Exception(f"Nearby search failed: {str(e)}")
    
    def _find_nearby_mapbox(self, location: Tuple[Decimal, Decimal], 
                           place_type: str, radius_miles: int) -> List[Dict]:
        """Find nearby places using Mapbox API."""
        if not self.mapbox_api_key:
            raise ValueError("Mapbox API key not configured")
        
        # Map place types to Mapbox categories
        category_map = {
            'gas_station': 'gas',
            'restaurant': 'restaurant',
            'lodging': 'lodging',
            'rest_area': 'rest_area'
        }
        
        category = category_map.get(place_type, 'gas')
        
        url = f"https://api.mapbox.com/geocoding/v5/mapbox.places/{category}.json"
        params = {
            'proximity': f"{location[1]},{location[0]}",  # Mapbox uses lng,lat
            'access_token': self.mapbox_api_key,
            'limit': 10
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            places = []
            for feature in data.get('features', []):
                coordinates = feature['center']
                places.append({
                    'name': feature['text'],
                    'address': feature['place_name'],
                    'lat': Decimal(str(coordinates[1])),
                    'lng': Decimal(str(coordinates[0])),
                    'rating': 0,  # Mapbox doesn't provide ratings
                    'place_id': feature.get('id'),
                    'provider': 'mapbox'
                })
            
            return places
            
        except requests.RequestException as e:
            raise Exception(f"Nearby search failed: {str(e)}")
    
    def calculate_distance_matrix(self, origins: List[Tuple[Decimal, Decimal]], 
                                destinations: List[Tuple[Decimal, Decimal]],
                                provider: str = None) -> List[List[Dict]]:
        """
        Calculate distance matrix between origins and destinations.
        
        Args:
            origins: List of (lat, lng) tuples for origins
            destinations: List of (lat, lng) tuples for destinations
            provider: Map provider ('google' or 'mapbox')
            
        Returns:
            list: Distance matrix with distances and durations
        """
        provider = provider or self.default_provider
        
        if provider == 'google':
            return self._calculate_distance_matrix_google(origins, destinations)
        else:
            raise ValueError("Distance matrix calculation only supported for Google Maps")
    
    def _calculate_distance_matrix_google(self, origins: List[Tuple[Decimal, Decimal]], 
                                        destinations: List[Tuple[Decimal, Decimal]]) -> List[List[Dict]]:
        """Calculate distance matrix using Google Distance Matrix API."""
        if not self.google_maps_api_key:
            raise ValueError("Google Maps API key not configured")
        
        url = "https://maps.googleapis.com/maps/api/distancematrix/json"
        
        # Format origins and destinations
        origins_str = '|'.join([f"{origin[0]},{origin[1]}" for origin in origins])
        destinations_str = '|'.join([f"{dest[0]},{dest[1]}" for dest in destinations])
        
        params = {
            'origins': origins_str,
            'destinations': destinations_str,
            'units': 'imperial',
            'key': self.google_maps_api_key
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            matrix = []
            for row in data['rows']:
                row_data = []
                for element in row['elements']:
                    if element['status'] == 'OK':
                        row_data.append({
                            'distance_miles': Decimal(str(element['distance']['value']) / 1609.34),
                            'duration_hours': Decimal(str(element['duration']['value']) / 3600),
                            'status': 'OK'
                        })
                    else:
                        row_data.append({
                            'distance_miles': None,
                            'duration_hours': None,
                            'status': element['status']
                        })
                matrix.append(row_data)
            
            return matrix
            
        except requests.RequestException as e:
            raise Exception(f"Distance matrix calculation failed: {str(e)}")
