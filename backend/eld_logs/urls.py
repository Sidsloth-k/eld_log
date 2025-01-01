"""
URL configuration for eld_logs app.
"""
from django.urls import path
from .views.eld_log_views import (
    ELDLogListCreateView, ELDLogDetailView, DutyStatusEntryListCreateView,
    calculate_hos_compliance, certify_eld_log, generate_eld_log_pdf,
    generate_trip_eld_logs, driver_availability, eld_log_summary,
    create_duty_status_entry, eld_log_statistics, recent_eld_logs, driver_eld_logs,
    download_multiple_eld_logs_pdf, download_driver_eld_logs_pdf,
    view_eld_log_pdf, list_generated_pdfs, download_pdf_file
)
from .views.user_views import (
    UserRegistrationView, UserLoginView, UserProfileView, DriverListView,
    FleetManagerDashboardView, assign_driver_to_fleet_manager,
    unassign_driver_from_fleet_manager, driver_eld_logs, driver_statistics,
    TokenRefreshView, LogoutView
)

urlpatterns = [
    # ELD Log URLs
    path('', ELDLogListCreateView.as_view(), name='eld-log-list-create'),
    path('<int:pk>/', ELDLogDetailView.as_view(), name='eld-log-detail'),
    path('<int:eld_log_id>/calculate-hos/', calculate_hos_compliance, name='calculate-hos-compliance'),
    path('<int:eld_log_id>/certify/', certify_eld_log, name='certify-eld-log'),
    path('<int:eld_log_id>/pdf/', generate_eld_log_pdf, name='generate-eld-log-pdf'),
    path('<int:eld_log_id>/summary/', eld_log_summary, name='eld-log-summary'),
    
    # Duty Status Entry URLs
    path('<int:eld_log_id>/entries/', DutyStatusEntryListCreateView.as_view(), name='duty-status-entry-list-create'),
    path('<int:eld_log_id>/entries/create/', create_duty_status_entry, name='create-duty-status-entry'),
    
    # Trip ELD Logs URLs
    path('trip/<int:trip_id>/generate/', generate_trip_eld_logs, name='generate-trip-eld-logs'),
    
    # Driver Availability URLs
    path('driver/availability/', driver_availability, name='driver-availability'),
    
    # Statistics and Search URLs
    path('statistics/', eld_log_statistics, name='eld-log-statistics'),
    path('recent/', recent_eld_logs, name='recent-eld-logs'),
    path('driver/<int:driver_id>/', driver_eld_logs, name='driver-eld-logs'),
    
    # PDF Download URLs
    path('download-multiple-pdf/', download_multiple_eld_logs_pdf, name='download-multiple-eld-logs-pdf'),
    path('driver/<int:driver_id>/download-pdf/', download_driver_eld_logs_pdf, name='download-driver-eld-logs-pdf'),
    
    # PDF Viewing and Management URLs
    path('<int:pk>/view-pdf/', view_eld_log_pdf, name='view-eld-log-pdf'),
    path('pdfs/', list_generated_pdfs, name='list-generated-pdfs'),
    path('pdfs/<str:filename>/', download_pdf_file, name='download-pdf-file'),
    
    # User Management URLs
    path('auth/register/', UserRegistrationView.as_view(), name='user-registration'),
    path('auth/login/', UserLoginView.as_view(), name='user-login'),
    path('auth/logout/', LogoutView.as_view(), name='user-logout'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('auth/profile/', UserProfileView.as_view(), name='user-profile'),
    path('auth/drivers/', DriverListView.as_view(), name='driver-list'),
    
    # Fleet Manager URLs
    path('fleet-manager/dashboard/', FleetManagerDashboardView.as_view(), name='fleet-manager-dashboard'),
    path('fleet-manager/drivers/', DriverListView.as_view(), name='driver-list'),
    path('fleet-manager/drivers/<int:driver_id>/assign/', assign_driver_to_fleet_manager, name='assign-driver'),
    path('fleet-manager/drivers/<int:driver_id>/unassign/', unassign_driver_from_fleet_manager, name='unassign-driver'),
    path('fleet-manager/drivers/<int:driver_id>/logs/', driver_eld_logs, name='driver-eld-logs'),
    path('fleet-manager/drivers/<int:driver_id>/statistics/', driver_statistics, name='driver-statistics'),
]
