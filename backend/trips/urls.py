"""
URL configuration for trips app.
"""
from django.urls import path
from .views.trip_views import (
    TripListCreateView, TripDetailView, TripStopListCreateView,
    RouteSegmentListCreateView, trip_calculations, update_trip_status,
    trip_search, trip_statistics, duplicate_trip
)

urlpatterns = [
    # Trip URLs
    path('', TripListCreateView.as_view(), name='trip-list-create'),
    path('<int:pk>/', TripDetailView.as_view(), name='trip-detail'),
    path('<int:trip_id>/calculations/', trip_calculations, name='trip-calculations'),
    path('<int:trip_id>/status/', update_trip_status, name='trip-update-status'),
    path('<int:trip_id>/duplicate/', duplicate_trip, name='trip-duplicate'),
    
    # Trip Stop URLs
    path('<int:trip_id>/stops/', TripStopListCreateView.as_view(), name='trip-stop-list-create'),
    
    # Route Segment URLs
    path('<int:trip_id>/segments/', RouteSegmentListCreateView.as_view(), name='route-segment-list-create'),
    
    # Search and Statistics URLs
    path('search/', trip_search, name='trip-search'),
    path('statistics/', trip_statistics, name='trip-statistics'),
]
