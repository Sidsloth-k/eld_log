"""
Trip views for ELD Log Project.
"""
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q
from ..models import Trip, TripStop, RouteSegment
from ..serializers import (
    TripListSerializer, TripDetailSerializer, TripCreateSerializer,
    TripUpdateSerializer, TripStopCreateSerializer, RouteSegmentCreateSerializer
)
from ..services.trip_calculation import TripCalculationService
from eld_logs.permissions import IsDriverOrFleetManager, CanManageDriver


class TripListCreateView(generics.ListCreateAPIView):
    """
    List all trips or create a new trip.
    """
    permission_classes = [IsDriverOrFleetManager]
    
    def get_queryset(self):
        """Filter trips based on user role."""
        user = self.request.user
        if user.can_view_all_logs():
            # Fleet managers and admins can see all trips
            return Trip.objects.all()
        else:
            # Drivers can only see their own trips
            return Trip.objects.filter(driver=user)
    
    def get_serializer_class(self):
        """Return appropriate serializer based on request method."""
        if self.request.method == 'POST':
            return TripCreateSerializer
        return TripListSerializer
    
    def perform_create(self, serializer):
        """Set the driver to the current user."""
        serializer.save(driver=self.request.user)


class TripDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a trip.
    """
    permission_classes = [IsDriverOrFleetManager, CanManageDriver]
    serializer_class = TripDetailSerializer
    
    def get_queryset(self):
        """Filter trips based on user role."""
        user = self.request.user
        if user.can_view_all_logs():
            return Trip.objects.all()
        else:
            return Trip.objects.filter(driver=user)


class TripStopListCreateView(generics.ListCreateAPIView):
    """
    List all stops for a trip or create a new stop.
    """
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter stops by trip and user."""
        trip_id = self.kwargs['trip_id']
        trip = get_object_or_404(Trip, id=trip_id, driver=self.request.user)
        return TripStop.objects.filter(trip=trip)
    
    def get_serializer_class(self):
        """Return appropriate serializer based on request method."""
        if self.request.method == 'POST':
            return TripStopCreateSerializer
        from ..serializers import TripStopSerializer
        return TripStopSerializer
    
    def perform_create(self, serializer):
        """Set the trip for the stop."""
        trip_id = self.kwargs['trip_id']
        trip = get_object_or_404(Trip, id=trip_id, driver=self.request.user)
        serializer.save(trip=trip)


class RouteSegmentListCreateView(generics.ListCreateAPIView):
    """
    List all route segments for a trip or create a new segment.
    """
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter segments by trip and user."""
        trip_id = self.kwargs['trip_id']
        trip = get_object_or_404(Trip, id=trip_id, driver=self.request.user)
        return RouteSegment.objects.filter(trip=trip)
    
    def get_serializer_class(self):
        """Return appropriate serializer based on request method."""
        if self.request.method == 'POST':
            return RouteSegmentCreateSerializer
        from ..serializers import RouteSegmentSerializer
        return RouteSegmentSerializer
    
    def perform_create(self, serializer):
        """Set the trip for the segment."""
        trip_id = self.kwargs['trip_id']
        trip = get_object_or_404(Trip, id=trip_id, driver=self.request.user)
        serializer.save(trip=trip)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def trip_calculations(request, trip_id):
    """
    Get trip calculations including HOS impact and efficiency metrics.
    """
    trip = get_object_or_404(Trip, id=trip_id, driver=request.user)
    
    calculation_service = TripCalculationService()
    
    # Calculate trip duration
    trip_duration = calculation_service.calculate_trip_duration(
        trip.total_distance_miles or 0
    )
    
    # Calculate fuel stops needed
    fuel_stops = calculation_service.calculate_fuel_stops_needed(
        trip.total_distance_miles or 0
    )
    
    # Calculate rest stops needed
    rest_stops = calculation_service.calculate_rest_stops_needed(trip_duration)
    
    # Calculate HOS impact
    hos_impact = calculation_service.calculate_hours_of_service_impact(
        trip_duration, trip.current_cycle_hours
    )
    
    # Calculate optimal start time
    optimal_start = calculation_service.calculate_optimal_start_time(
        trip_duration, trip.current_cycle_hours, trip.planned_start_time
    )
    
    # Calculate efficiency score
    efficiency = calculation_service.calculate_trip_efficiency_score(
        trip.total_distance_miles or 0, trip_duration, fuel_stops, rest_stops['total_rest_stops']
    )
    
    return Response({
        'trip_id': trip.id,
        'trip_duration_hours': float(trip_duration),
        'fuel_stops_needed': fuel_stops,
        'rest_stops_needed': rest_stops,
        'hos_impact': hos_impact,
        'optimal_start_time': optimal_start,
        'efficiency_metrics': efficiency
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_trip_status(request, trip_id):
    """
    Update trip status with validation.
    """
    trip = get_object_or_404(Trip, id=trip_id, driver=request.user)
    
    serializer = TripUpdateSerializer(trip, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def trip_search(request):
    """
    Search trips by various criteria.
    """
    queryset = Trip.objects.filter(driver=request.user)
    
    # Filter by status
    status_filter = request.query_params.get('status')
    if status_filter:
        queryset = queryset.filter(status=status_filter)
    
    # Filter by date range
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    if start_date:
        queryset = queryset.filter(created_at__date__gte=start_date)
    if end_date:
        queryset = queryset.filter(created_at__date__lte=end_date)
    
    # Filter by location
    location = request.query_params.get('location')
    if location:
        queryset = queryset.filter(
            Q(current_location__icontains=location) |
            Q(pickup_location__icontains=location) |
            Q(dropoff_location__icontains=location)
        )
    
    # Order by creation date (newest first)
    queryset = queryset.order_by('-created_at')
    
    serializer = TripListSerializer(queryset, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def trip_statistics(request):
    """
    Get trip statistics for the current user.
    """
    user_trips = Trip.objects.filter(driver=request.user)
    
    # Basic statistics
    total_trips = user_trips.count()
    completed_trips = user_trips.filter(status='completed').count()
    in_progress_trips = user_trips.filter(status='in_progress').count()
    planned_trips = user_trips.filter(status='planned').count()
    
    # Distance statistics
    total_distance = sum(
        trip.total_distance_miles or 0 for trip in user_trips
    )
    average_distance = total_distance / total_trips if total_trips > 0 else 0
    
    # Duration statistics
    total_duration = sum(
        trip.estimated_duration_hours or 0 for trip in user_trips
    )
    average_duration = total_duration / total_trips if total_trips > 0 else 0
    
    # Status breakdown
    status_breakdown = {}
    for status_choice in Trip.TRIP_STATUS_CHOICES:
        status_breakdown[status_choice[0]] = user_trips.filter(
            status=status_choice[0]
        ).count()
    
    return Response({
        'total_trips': total_trips,
        'completed_trips': completed_trips,
        'in_progress_trips': in_progress_trips,
        'planned_trips': planned_trips,
        'total_distance_miles': float(total_distance),
        'average_distance_miles': float(average_distance),
        'total_duration_hours': float(total_duration),
        'average_duration_hours': float(average_duration),
        'status_breakdown': status_breakdown,
        'completion_rate': (completed_trips / total_trips * 100) if total_trips > 0 else 0
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def duplicate_trip(request, trip_id):
    """
    Duplicate an existing trip.
    """
    original_trip = get_object_or_404(Trip, id=trip_id, driver=request.user)
    
    # Create new trip based on original
    new_trip = Trip.objects.create(
        driver=original_trip.driver,
        current_location=original_trip.current_location,
        pickup_location=original_trip.pickup_location,
        dropoff_location=original_trip.dropoff_location,
        current_lat=original_trip.current_lat,
        current_lng=original_trip.current_lng,
        pickup_lat=original_trip.pickup_lat,
        pickup_lng=original_trip.pickup_lng,
        dropoff_lat=original_trip.dropoff_lat,
        dropoff_lng=original_trip.dropoff_lng,
        current_cycle_hours=original_trip.current_cycle_hours,
        status='planned'  # Reset status to planned
    )
    
    # Copy stops
    for stop in original_trip.stops.all():
        TripStop.objects.create(
            trip=new_trip,
            stop_type=stop.stop_type,
            name=stop.name,
            address=stop.address,
            lat=stop.lat,
            lng=stop.lng,
            planned_arrival=stop.planned_arrival,
            planned_departure=stop.planned_departure,
            duration_minutes=stop.duration_minutes,
            notes=stop.notes,
            sequence_order=stop.sequence_order
        )
    
    # Copy route segments
    for segment in original_trip.route_segments.all():
        RouteSegment.objects.create(
            trip=new_trip,
            from_stop=None,  # Will need to be updated based on new stops
            to_stop=None,    # Will need to be updated based on new stops
            distance_miles=segment.distance_miles,
            estimated_duration_hours=segment.estimated_duration_hours,
            route_instructions=segment.route_instructions,
            route_polyline=segment.route_polyline,
            sequence_order=segment.sequence_order
        )
    
    serializer = TripDetailSerializer(new_trip)
    return Response(serializer.data, status=status.HTTP_201_CREATED)
