"""
URL configuration for route_planning app.
"""
from django.urls import path
from .views.route_planning_views import (
    RoutePlanListCreateView, RoutePlanDetailView, RestStopListCreateView,
    FuelStopListCreateView, geocode_address, get_route_directions,
    find_nearby_places, optimize_route, find_optimal_rest_stops,
    find_optimal_fuel_stops, calculate_route_efficiency,
    route_plan_statistics, route_plan_search
)

urlpatterns = [
    # Route Plan URLs
    path('', RoutePlanListCreateView.as_view(), name='route-plan-list-create'),
    path('<int:pk>/', RoutePlanDetailView.as_view(), name='route-plan-detail'),
    path('<int:route_plan_id>/optimize/', optimize_route, name='optimize-route'),
    path('<int:route_plan_id>/efficiency/', calculate_route_efficiency, name='calculate-route-efficiency'),
    path('<int:route_plan_id>/rest-stops/', find_optimal_rest_stops, name='find-optimal-rest-stops'),
    path('<int:route_plan_id>/fuel-stops/', find_optimal_fuel_stops, name='find-optimal-fuel-stops'),
    
    # Rest Stop URLs
    path('<int:route_plan_id>/rest-stops/', RestStopListCreateView.as_view(), name='rest-stop-list-create'),
    
    # Fuel Stop URLs
    path('<int:route_plan_id>/fuel-stops/', FuelStopListCreateView.as_view(), name='fuel-stop-list-create'),
    
    # Map Service URLs
    path('geocode/', geocode_address, name='geocode-address'),
    path('directions/', get_route_directions, name='get-route-directions'),
    path('nearby-places/', find_nearby_places, name='find-nearby-places'),
    
    # Statistics and Search URLs
    path('statistics/', route_plan_statistics, name='route-plan-statistics'),
    path('search/', route_plan_search, name='route-plan-search'),
]
