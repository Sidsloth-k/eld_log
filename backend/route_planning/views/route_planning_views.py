"""
Route planning views for ELD Log Project.
"""
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q
from ..models import RoutePlan, RestStop, FuelStop, RouteOptimization
from ..serializers import (
    RoutePlanListSerializer, RoutePlanDetailSerializer, RoutePlanCreateSerializer,
    RestStopCreateSerializer, FuelStopCreateSerializer, RouteOptimizationSerializer,
    RoutePlanOptimizeSerializer
)
from ..services.map_service import MapService
from ..services.route_optimizer import RouteOptimizerService
from eld_logs.permissions import IsDriverOrFleetManager, CanManageDriver


class RoutePlanListCreateView(generics.ListCreateAPIView):
    """
    List all route plans or create a new route plan.
    """
    permission_classes = [IsDriverOrFleetManager]
    
    def get_queryset(self):
        """Filter route plans based on user role."""
        user = self.request.user
        if user.can_view_all_logs():
            return RoutePlan.objects.all()
        else:
            return RoutePlan.objects.filter(trip__driver=user)
    
    def get_serializer_class(self):
        """Return appropriate serializer based on request method."""
        if self.request.method == 'POST':
            return RoutePlanCreateSerializer
        return RoutePlanListSerializer
    
    def perform_create(self, serializer):
        """Validate trip ownership before creating route plan."""
        trip = serializer.validated_data['trip']
        if trip.driver != self.request.user:
            raise PermissionError("You can only create route plans for your own trips")
        serializer.save()


class RoutePlanDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a route plan.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = RoutePlanDetailSerializer
    
    def get_queryset(self):
        """Filter route plans by current user's trips."""
        return RoutePlan.objects.filter(trip__driver=self.request.user)


class RestStopListCreateView(generics.ListCreateAPIView):
    """
    List all rest stops for a route plan or create a new rest stop.
    """
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter rest stops by route plan and user."""
        route_plan_id = self.kwargs['route_plan_id']
        route_plan = get_object_or_404(RoutePlan, id=route_plan_id, trip__driver=self.request.user)
        return RestStop.objects.filter(route_plan=route_plan)
    
    def get_serializer_class(self):
        """Return appropriate serializer based on request method."""
        if self.request.method == 'POST':
            return RestStopCreateSerializer
        from ..serializers import RestStopSerializer
        return RestStopSerializer
    
    def perform_create(self, serializer):
        """Set the route plan for the rest stop."""
        route_plan_id = self.kwargs['route_plan_id']
        route_plan = get_object_or_404(RoutePlan, id=route_plan_id, trip__driver=self.request.user)
        serializer.save(route_plan=route_plan)


class FuelStopListCreateView(generics.ListCreateAPIView):
    """
    List all fuel stops for a route plan or create a new fuel stop.
    """
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter fuel stops by route plan and user."""
        route_plan_id = self.kwargs['route_plan_id']
        route_plan = get_object_or_404(RoutePlan, id=route_plan_id, trip__driver=self.request.user)
        return FuelStop.objects.filter(route_plan=route_plan)
    
    def get_serializer_class(self):
        """Return appropriate serializer based on request method."""
        if self.request.method == 'POST':
            return FuelStopCreateSerializer
        from ..serializers import FuelStopSerializer
        return FuelStopSerializer
    
    def perform_create(self, serializer):
        """Set the route plan for the fuel stop."""
        route_plan_id = self.kwargs['route_plan_id']
        route_plan = get_object_or_404(RoutePlan, id=route_plan_id, trip__driver=self.request.user)
        serializer.save(route_plan=route_plan)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def geocode_address(request):
    """
    Geocode an address to get coordinates.
    """
    address = request.data.get('address')
    provider = request.data.get('provider', 'google')
    
    if not address:
        return Response(
            {'error': 'address parameter is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        map_service = MapService()
        result = map_service.geocode_address(address, provider)
        
        if result:
            return Response(result)
        else:
            return Response(
                {'error': 'Address not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def get_route_directions(request):
    """
    Get route directions between two points.
    """
    origin_lat = request.data.get('origin_lat')
    origin_lng = request.data.get('origin_lng')
    destination_lat = request.data.get('destination_lat')
    destination_lng = request.data.get('destination_lng')
    waypoints = request.data.get('waypoints', [])
    provider = request.data.get('provider', 'google')
    
    if not all([origin_lat, origin_lng, destination_lat, destination_lng]):
        return Response(
            {'error': 'origin and destination coordinates are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        from decimal import Decimal
        origin = (Decimal(str(origin_lat)), Decimal(str(origin_lng)))
        destination = (Decimal(str(destination_lat)), Decimal(str(destination_lng)))
        
        # Convert waypoints
        waypoint_coords = []
        for wp in waypoints:
            if 'lat' in wp and 'lng' in wp:
                waypoint_coords.append((Decimal(str(wp['lat'])), Decimal(str(wp['lng']))))
        
        map_service = MapService()
        result = map_service.get_route_directions(
            origin=origin,
            destination=destination,
            waypoints=waypoint_coords if waypoint_coords else None,
            provider=provider
        )
        
        if result:
            return Response(result)
        else:
            return Response(
                {'error': 'Route not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def find_nearby_places(request):
    """
    Find nearby places of a specific type.
    """
    lat = request.query_params.get('lat')
    lng = request.query_params.get('lng')
    place_type = request.query_params.get('place_type', 'gas_station')
    radius = int(request.query_params.get('radius', 10))
    provider = request.query_params.get('provider', 'google')
    
    if not lat or not lng:
        return Response(
            {'error': 'lat and lng parameters are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        from decimal import Decimal
        location = (Decimal(str(lat)), Decimal(str(lng)))
        
        map_service = MapService()
        places = map_service.find_nearby_places(
            location=location,
            place_type=place_type,
            radius_miles=radius,
            provider=provider
        )
        
        return Response(places)
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def optimize_route(request, route_plan_id):
    """
    Optimize a route plan.
    """
    route_plan = get_object_or_404(RoutePlan, id=route_plan_id, trip__driver=request.user)
    
    serializer = RoutePlanOptimizeSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        optimizer = RouteOptimizerService()
        optimization = optimizer.optimize_route(
            route_plan=route_plan,
            optimization_type=serializer.validated_data['optimization_type']
        )
        
        # Update route plan with optimized data
        route_plan.total_distance_miles = optimization.optimized_distance_miles
        route_plan.total_duration_hours = optimization.optimized_duration_hours
        route_plan.save()
        
        optimization_serializer = RouteOptimizationSerializer(optimization)
        return Response(optimization_serializer.data)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def find_optimal_rest_stops(request, route_plan_id):
    """
    Find optimal rest stops for a route plan.
    """
    route_plan = get_object_or_404(RoutePlan, id=route_plan_id, trip__driver=request.user)
    max_distance = int(request.query_params.get('max_distance', 5))
    
    try:
        optimizer = RouteOptimizerService()
        rest_stops = optimizer.find_optimal_rest_stops(route_plan, max_distance)
        
        return Response(rest_stops)
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def find_optimal_fuel_stops(request, route_plan_id):
    """
    Find optimal fuel stops for a route plan.
    """
    route_plan = get_object_or_404(RoutePlan, id=route_plan_id, trip__driver=request.user)
    max_distance = int(request.query_params.get('max_distance', 2))
    
    try:
        optimizer = RouteOptimizerService()
        fuel_stops = optimizer.find_optimal_fuel_stops(route_plan, max_distance)
        
        return Response(fuel_stops)
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def calculate_route_efficiency(request, route_plan_id):
    """
    Calculate efficiency metrics for a route plan.
    """
    route_plan = get_object_or_404(RoutePlan, id=route_plan_id, trip__driver=request.user)
    
    try:
        optimizer = RouteOptimizerService()
        efficiency = optimizer.calculate_route_efficiency(route_plan)
        
        return Response(efficiency)
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def route_plan_statistics(request):
    """
    Get route planning statistics for the current user.
    """
    user_route_plans = RoutePlan.objects.filter(trip__driver=request.user)
    
    # Basic statistics
    total_plans = user_route_plans.count()
    active_plans = user_route_plans.filter(status='active').count()
    completed_plans = user_route_plans.filter(status='completed').count()
    
    # Distance and duration statistics
    total_distance = sum(
        plan.total_distance_miles for plan in user_route_plans
    )
    total_duration = sum(
        plan.total_duration_hours for plan in user_route_plans
    )
    
    # Optimization statistics
    optimizations = RouteOptimization.objects.filter(route_plan__trip__driver=request.user)
    total_optimizations = optimizations.count()
    successful_optimizations = optimizations.filter(is_hos_compliant=True).count()
    
    # Calculate average efficiency
    efficiency_scores = []
    for plan in user_route_plans:
        try:
            optimizer = RouteOptimizerService()
            efficiency = optimizer.calculate_route_efficiency(plan)
            efficiency_scores.append(efficiency['efficiency_score'])
        except:
            pass
    
    average_efficiency = sum(efficiency_scores) / len(efficiency_scores) if efficiency_scores else 0
    
    return Response({
        'total_plans': total_plans,
        'active_plans': active_plans,
        'completed_plans': completed_plans,
        'total_distance_miles': float(total_distance),
        'total_duration_hours': float(total_duration),
        'total_optimizations': total_optimizations,
        'successful_optimizations': successful_optimizations,
        'average_efficiency_score': round(average_efficiency, 2),
        'optimization_success_rate': round(
            (successful_optimizations / total_optimizations * 100) if total_optimizations > 0 else 0, 2
        )
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def route_plan_search(request):
    """
    Search route plans by various criteria.
    """
    queryset = RoutePlan.objects.filter(trip__driver=request.user)
    
    # Filter by status
    status_filter = request.query_params.get('status')
    if status_filter:
        queryset = queryset.filter(status=status_filter)
    
    # Filter by distance range
    min_distance = request.query_params.get('min_distance')
    max_distance = request.query_params.get('max_distance')
    if min_distance:
        queryset = queryset.filter(total_distance_miles__gte=min_distance)
    if max_distance:
        queryset = queryset.filter(total_distance_miles__lte=max_distance)
    
    # Filter by duration range
    min_duration = request.query_params.get('min_duration')
    max_duration = request.query_params.get('max_duration')
    if min_duration:
        queryset = queryset.filter(total_duration_hours__gte=min_duration)
    if max_duration:
        queryset = queryset.filter(total_duration_hours__lte=max_duration)
    
    # Filter by trip location
    location = request.query_params.get('location')
    if location:
        queryset = queryset.filter(
            Q(trip__current_location__icontains=location) |
            Q(trip__pickup_location__icontains=location) |
            Q(trip__dropoff_location__icontains=location)
        )
    
    # Order by creation date (newest first)
    queryset = queryset.order_by('-created_at')
    
    serializer = RoutePlanListSerializer(queryset, many=True)
    return Response(serializer.data)
