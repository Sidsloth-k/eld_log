"""
ELD Log views for ELD Log Project.
"""
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from django.utils import timezone
from datetime import date, timedelta
from ..models import ELDLog, DutyStatusEntry, HoursOfServiceCalculation, User
from ..serializers import (
    ELDLogListSerializer, ELDLogDetailSerializer, ELDLogCreateSerializer,
    DutyStatusEntryCreateSerializer, ELDLogCertifySerializer,
    HoursOfServiceCalculationCreateSerializer, ELDLogPDFSerializer
)
from ..services.hos_calculator import HOSCalculatorService
from ..services.eld_log_generator import ELDLogGeneratorService
from ..permissions import IsDriverOrFleetManager, IsFleetManagerOrAdmin, CanViewAllLogs, CanManageDriver, CanEditELDLog
from django.http import FileResponse, Http404
from pathlib import Path
import os


class ELDLogListCreateView(generics.ListCreateAPIView):
    """
    List all ELD logs or create a new ELD log.
    """
    permission_classes = [IsDriverOrFleetManager]
    
    def get_queryset(self):
        """Filter ELD logs based on user role."""
        user = self.request.user
        
        if user.role == 'admin':
            # Admin sees all logs
            return ELDLog.objects.all()
        elif user.role == 'fleet_manager':
            # Fleet manager sees logs from assigned drivers
            assigned_drivers = user.managed_drivers.all()
            return ELDLog.objects.filter(driver__in=assigned_drivers)
        else:
            # Driver sees only their own logs
            return ELDLog.objects.filter(driver=user)
    
    def get_serializer_class(self):
        """Return appropriate serializer based on request method."""
        if self.request.method == 'POST':
            return ELDLogCreateSerializer
        return ELDLogListSerializer
    
    def perform_create(self, serializer):
        """Set the driver to the current user."""
        serializer.save(driver=self.request.user)


class ELDLogDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete an ELD log.
    """
    serializer_class = ELDLogDetailSerializer
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.request.method == 'GET':
            permission_classes = [IsDriverOrFleetManager, CanManageDriver]
        elif self.request.method in ['PUT', 'PATCH']:
            permission_classes = [IsDriverOrFleetManager, CanEditELDLog]
        else:  # DELETE
            permission_classes = [IsFleetManagerOrAdmin]
        
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        """Filter ELD logs based on user role."""
        user = self.request.user
        if user.can_view_all_logs():
            return ELDLog.objects.all()
        else:
            return ELDLog.objects.filter(driver=user)


class DutyStatusEntryListCreateView(generics.ListCreateAPIView):
    """
    List all duty status entries for an ELD log or create a new entry.
    """
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.request.method == 'GET':
            permission_classes = [IsDriverOrFleetManager, CanManageDriver]
        else:  # POST
            permission_classes = [IsDriverOrFleetManager, CanEditELDLog]
        
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        """Filter entries by ELD log and user role."""
        eld_log_id = self.kwargs['eld_log_id']
        user = self.request.user
        
        # Get the ELD log based on user role
        if user.can_view_all_logs():
            eld_log = get_object_or_404(ELDLog, id=eld_log_id)
        else:
            eld_log = get_object_or_404(ELDLog, id=eld_log_id, driver=user)
        
        return DutyStatusEntry.objects.filter(eld_log=eld_log)
    
    def get_serializer_class(self):
        """Return appropriate serializer based on request method."""
        if self.request.method == 'POST':
            return DutyStatusEntryCreateSerializer
        from ..serializers import DutyStatusEntrySerializer
        return DutyStatusEntrySerializer
    
    def perform_create(self, serializer):
        """Set the ELD log for the entry."""
        eld_log_id = self.kwargs['eld_log_id']
        user = self.request.user
        
        # Get the ELD log based on user role
        if user.can_view_all_logs():
            eld_log = get_object_or_404(ELDLog, id=eld_log_id)
        else:
            eld_log = get_object_or_404(ELDLog, id=eld_log_id, driver=user)
        
        serializer.save(eld_log=eld_log)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def calculate_hos_compliance(request, eld_log_id):
    """
    Calculate HOS compliance for an ELD log.
    """
    eld_log = get_object_or_404(ELDLog, id=eld_log_id, driver=request.user)
    
    hos_calculator = HOSCalculatorService()
    hos_calculation = hos_calculator.calculate_hos_compliance(eld_log)
    
    from ..serializers import HoursOfServiceCalculationSerializer
    serializer = HoursOfServiceCalculationSerializer(hos_calculation)
    
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsFleetManagerOrAdmin])
def certify_eld_log(request, eld_log_id):
    """
    Certify an ELD log.
    """
    user = request.user
    
    # Get the ELD log based on user role
    if user.can_view_all_logs():
        eld_log = get_object_or_404(ELDLog, id=eld_log_id)
    else:
        eld_log = get_object_or_404(ELDLog, id=eld_log_id, driver=user)
    
    serializer = ELDLogCertifySerializer(data=request.data)
    if serializer.is_valid():
        eld_log.is_certified = serializer.validated_data['is_certified']
        eld_log.certified_at = timezone.now()
        eld_log.certified_by = user
        eld_log.certifier_name = f"{user.first_name} {user.last_name}".strip()
        eld_log.certifier_title = "Fleet Manager" if user.is_fleet_manager else "Administrator"
        eld_log.save()
        
        return Response({'message': 'ELD log certified successfully'})
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsDriverOrFleetManager])
def generate_eld_log_pdf(request, eld_log_id):
    """
    Generate PDF for an ELD log with role-based access.
    """
    user = request.user
    
    # Get ELD log based on user role
    if user.can_view_all_logs():
        # Fleet managers and admins can access any log
        eld_log = get_object_or_404(ELDLog, id=eld_log_id)
    else:
        # Drivers can only access their own logs
        eld_log = get_object_or_404(ELDLog, id=eld_log_id, driver=user)
        
        # Drivers can only download certified logs
        if not eld_log.is_certified:
            return Response(
                {'error': 'Only certified ELD logs can be downloaded by drivers'}, 
                status=status.HTTP_403_FORBIDDEN
            )
    
    # Get PDF generation options
    pdf_serializer = ELDLogPDFSerializer(data=request.query_params)
    if pdf_serializer.is_valid():
        include_signature = pdf_serializer.validated_data['include_signature']
        format_type = pdf_serializer.validated_data['format']
    else:
        include_signature = True
        format_type = 'pdf'
    
    if format_type == 'pdf':
        from ..services.pdf_generator import ELDPDFGenerator
        pdf_generator = ELDPDFGenerator()
        response = pdf_generator.generate_eld_log_pdf(eld_log, include_signature, save_to_file=True)
        return response
    else:
        # Return HTML format (for preview)
        return Response({'message': 'HTML format not implemented yet'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def generate_trip_eld_logs(request, trip_id):
    """
    Generate ELD logs for all days of a trip.
    """
    from trips.models import Trip
    trip = get_object_or_404(Trip, id=trip_id, driver=request.user)
    
    # Get date range
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    
    if not start_date or not end_date:
        return Response(
            {'error': 'start_date and end_date parameters are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        start_date = date.fromisoformat(start_date)
        end_date = date.fromisoformat(end_date)
    except ValueError:
        return Response(
            {'error': 'Invalid date format. Use YYYY-MM-DD'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    generator = ELDLogGeneratorService()
    logs = generator.generate_multiple_day_logs(trip, start_date, end_date)
    
    # Return list of generated logs
    log_data = []
    for log in logs:
        log_data.append({
            'date': log['date'],
            'eld_log_id': log['eld_log'].id,
            'driver_name': log['eld_log'].driver_name,
            'is_certified': log['eld_log'].is_certified
        })
    
    return Response({
        'trip_id': trip_id,
        'start_date': start_date,
        'end_date': end_date,
        'logs_generated': len(logs),
        'logs': log_data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def driver_availability(request):
    """
    Get driver availability for a date range.
    """
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    
    if not start_date or not end_date:
        return Response(
            {'error': 'start_date and end_date parameters are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        start_date = date.fromisoformat(start_date)
        end_date = date.fromisoformat(end_date)
    except ValueError:
        return Response(
            {'error': 'Invalid date format. Use YYYY-MM-DD'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    hos_calculator = HOSCalculatorService()
    availability = hos_calculator.get_driver_availability(
        request.user, start_date, end_date
    )
    
    return Response(availability)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def eld_log_summary(request, eld_log_id):
    """
    Get summary of an ELD log.
    """
    eld_log = get_object_or_404(ELDLog, id=eld_log_id, driver=request.user)
    
    generator = ELDLogGeneratorService()
    summary = generator.generate_eld_log_summary(eld_log)
    
    return Response(summary)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_duty_status_entry(request, eld_log_id):
    """
    Create a duty status entry for an ELD log.
    """
    eld_log = get_object_or_404(ELDLog, id=eld_log_id, driver=request.user)
    
    generator = ELDLogGeneratorService()
    
    # Get entry data from request
    duty_status = request.data.get('duty_status')
    start_time = request.data.get('start_time')
    end_time = request.data.get('end_time')
    location = request.data.get('location', '')
    remarks = request.data.get('remarks', '')
    
    if not all([duty_status, start_time, end_time]):
        return Response(
            {'error': 'duty_status, start_time, and end_time are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Parse datetime strings
        from datetime import datetime
        start_time = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
        end_time = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
        
        # Create duty status entry
        entry = generator.create_duty_status_entry(
            eld_log=eld_log,
            duty_status=duty_status,
            start_time=start_time,
            end_time=end_time,
            location=location,
            remarks=remarks
        )
        
        from ..serializers import DutyStatusEntrySerializer
        serializer = DutyStatusEntrySerializer(entry)
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)
        
    except ValueError as e:
        return Response(
            {'error': f'Invalid datetime format: {str(e)}'},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def eld_log_statistics(request):
    """
    Get ELD log statistics based on user role.
    """
    user = request.user
    
    # Filter logs based on user role
    if user.role == 'admin':
        # Admin sees all logs
        user_logs = ELDLog.objects.all()
    elif user.role == 'fleet_manager':
        # Fleet manager sees logs from assigned drivers
        managed_drivers = user.managed_drivers.all()
        user_logs = ELDLog.objects.filter(driver__in=managed_drivers)
    else:
        # Driver sees only their own logs
        user_logs = ELDLog.objects.filter(driver=user)
    
    # Basic statistics
    total_logs = user_logs.count()
    certified_logs = user_logs.filter(is_certified=True).count()
    
    # Count unique drivers
    if user.role == 'admin':
        total_drivers = User.objects.filter(role='driver').count()
    elif user.role == 'fleet_manager':
        total_drivers = user.managed_drivers.count()
    else:
        total_drivers = 1  # Driver sees only themselves
    
    # Date range filter
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    
    if start_date:
        try:
            start_date = date.fromisoformat(start_date)
            user_logs = user_logs.filter(log_date__gte=start_date)
        except ValueError:
            pass
    
    if end_date:
        try:
            end_date = date.fromisoformat(end_date)
            user_logs = user_logs.filter(log_date__lte=end_date)
        except ValueError:
            pass
    
    # Calculate total hours
    total_driving_hours = sum(
        log.total_driving_hours for log in user_logs
    )
    total_on_duty_hours = sum(
        log.total_on_duty_hours for log in user_logs
    )
    
    # Calculate violations
    hos_calculator = HOSCalculatorService()
    violations_count = 0
    
    for log in user_logs:
        try:
            hos_calc = log.hos_calculation
            if hos_calc.has_daily_violation or hos_calc.has_weekly_violation:
                violations_count += 1
        except HoursOfServiceCalculation.DoesNotExist:
            pass
    
    # Calculate compliance rate
    compliance_rate = ((total_logs - violations_count) / total_logs * 100) if total_logs > 0 else 0
    
    return Response({
        'total_logs': total_logs,
        'certified_logs': certified_logs,
        'total_drivers': total_drivers,
        'total_driving_hours': float(total_driving_hours),
        'total_on_duty_hours': float(total_on_duty_hours),
        'violations_count': violations_count,
        'compliance_rate': round(compliance_rate, 2),
        'certification_rate': round((certified_logs / total_logs * 100) if total_logs > 0 else 0, 2)
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def recent_eld_logs(request):
    """
    Get recent ELD logs based on user role.
    """
    user = request.user
    days = int(request.query_params.get('days', 7))
    end_date = timezone.now().date() + timedelta(days=1)  # Include tomorrow
    start_date = end_date - timedelta(days=days)  # Include past days
    
    # Filter logs based on user role
    if user.role == 'admin':
        # Admin sees all logs
        logs = ELDLog.objects.filter(
            log_date__range=[start_date, end_date]
        ).order_by('-log_date')
    elif user.role == 'fleet_manager':
        # Fleet manager sees logs from assigned drivers
        managed_drivers = user.managed_drivers.all()
        logs = ELDLog.objects.filter(
            driver__in=managed_drivers,
            log_date__range=[start_date, end_date]
        ).order_by('-log_date')
    else:
        # Driver sees only their own logs
        logs = ELDLog.objects.filter(
            driver=user,
            log_date__range=[start_date, end_date]
        ).order_by('-log_date')
    
    serializer = ELDLogListSerializer(logs, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def driver_eld_logs(request, driver_id):
    """
    Get ELD logs for a specific driver based on user role.
    """
    user = request.user
    
    # Check if user can view this driver's logs
    if user.role == 'admin':
        # Admin can view any driver's logs
        driver_logs = ELDLog.objects.filter(driver_id=driver_id)
    elif user.role == 'fleet_manager':
        # Fleet manager can only view assigned drivers' logs
        if user.managed_drivers.filter(id=driver_id).exists():
            driver_logs = ELDLog.objects.filter(driver_id=driver_id)
        else:
            return Response(
                {'error': 'You can only view logs for your assigned drivers'},
                status=status.HTTP_403_FORBIDDEN
            )
    else:
        # Driver can only view their own logs
        if user.id == driver_id:
            driver_logs = ELDLog.objects.filter(driver_id=driver_id)
        else:
            return Response(
                {'error': 'You can only view your own logs'},
                status=status.HTTP_403_FORBIDDEN
            )
    
    # Apply filters
    search = request.GET.get('search', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    status_filter = request.GET.get('status', '')
    
    if search:
        driver_logs = driver_logs.filter(
            Q(driver_name__icontains=search) |
            Q(carrier_name__icontains=search) |
            Q(remarks__icontains=search)
        )
    
    if date_from:
        driver_logs = driver_logs.filter(log_date__gte=date_from)
    
    if date_to:
        driver_logs = driver_logs.filter(log_date__lte=date_to)
    
    if status_filter:
        if status_filter == 'certified':
            driver_logs = driver_logs.filter(is_certified=True)
        elif status_filter == 'pending':
            driver_logs = driver_logs.filter(is_certified=False)
    
    # Order by most recent first
    driver_logs = driver_logs.order_by('-log_date')
    
    serializer = ELDLogListSerializer(driver_logs, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsFleetManagerOrAdmin])
def download_multiple_eld_logs_pdf(request):
    """
    Download multiple ELD logs as PDFs (for fleet managers and admins).
    """
    # Get log IDs from query parameters
    log_ids = request.query_params.getlist('log_ids')
    if not log_ids:
        return Response(
            {'error': 'log_ids parameter is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        log_ids = [int(id) for id in log_ids]
    except ValueError:
        return Response(
            {'error': 'Invalid log ID format'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Get ELD logs
    eld_logs = ELDLog.objects.filter(id__in=log_ids)
    
    if not eld_logs.exists():
        return Response(
            {'error': 'No ELD logs found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Generate PDFs for each log
    from ..services.pdf_generator import ELDPDFGenerator
    pdf_generator = ELDPDFGenerator()
    pdf_responses = []
    
    for eld_log in eld_logs:
        try:
            pdf_response = pdf_generator.generate_eld_log_pdf(eld_log, include_signature=True, save_to_file=True)
            pdf_responses.append({
                'log_id': eld_log.id,
                'driver_name': eld_log.driver_name,
                'log_date': eld_log.log_date,
                'status': 'success'
            })
        except Exception as e:
            pdf_responses.append({
                'log_id': eld_log.id,
                'driver_name': eld_log.driver_name,
                'log_date': eld_log.log_date,
                'status': 'error',
                'error': str(e)
            })
    
    return Response({
        'message': f'Generated PDFs for {len(pdf_responses)} ELD logs',
        'results': pdf_responses
    })


@api_view(['GET'])
@permission_classes([IsFleetManagerOrAdmin])
def download_driver_eld_logs_pdf(request, driver_id):
    """
    Download all ELD logs for a specific driver as PDFs.
    """
    from eld_logs.models import User
    
    # Get driver
    driver = get_object_or_404(User, id=driver_id, role='driver')
    
    # Check if current user can access this driver's logs
    if not request.user.can_manage_driver(driver):
        return Response(
            {'error': 'You do not have permission to access this driver\'s logs'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Get date range
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    
    # Filter logs
    logs = ELDLog.objects.filter(driver=driver)
    
    if start_date:
        try:
            start_date = date.fromisoformat(start_date)
            logs = logs.filter(log_date__gte=start_date)
        except ValueError:
            return Response(
                {'error': 'Invalid start_date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    if end_date:
        try:
            end_date = date.fromisoformat(end_date)
            logs = logs.filter(log_date__lte=end_date)
        except ValueError:
            return Response(
                {'error': 'Invalid end_date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    logs = logs.order_by('-log_date')
    
    if not logs.exists():
        return Response(
            {'error': 'No ELD logs found for the specified criteria'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Generate PDFs
    from ..services.pdf_generator import ELDPDFGenerator
    pdf_generator = ELDPDFGenerator()
    pdf_responses = []
    
    for eld_log in logs:
        try:
            pdf_response = pdf_generator.generate_eld_log_pdf(eld_log, include_signature=True, save_to_file=True)
            pdf_responses.append({
                'log_id': eld_log.id,
                'log_date': eld_log.log_date,
                'status': 'success'
            })
        except Exception as e:
            pdf_responses.append({
                'log_id': eld_log.id,
                'log_date': eld_log.log_date,
                'status': 'error',
                'error': str(e)
            })
    
    return Response({
        'driver_name': driver.get_full_name(),
        'driver_id': driver.id,
        'total_logs': len(pdf_responses),
        'successful_downloads': len([r for r in pdf_responses if r['status'] == 'success']),
        'results': pdf_responses
    })


@api_view(['GET'])
@permission_classes([IsDriverOrFleetManager])
def view_eld_log_pdf(request, pk):
    """
    View a generated ELD log PDF in the browser.
    """
    try:
        eld_log = ELDLog.objects.get(pk=pk)
        
        # Check permissions
        if not request.user.can_view_all_logs() and eld_log.driver != request.user:
            return Response({'error': 'Permission denied'}, status=403)
        
        # Get PDF file path
        from ..services.pdf_generator import ELDPDFGenerator
        pdf_generator = ELDPDFGenerator()
        pdf_path = pdf_generator.get_pdf_file_path(eld_log, include_signature=True)
        
        if not os.path.exists(pdf_path):
            # Generate PDF if it doesn't exist
            pdf_generator.generate_eld_log_pdf(eld_log, include_signature=True, save_to_file=True)
        
        # Return PDF file for viewing
        return FileResponse(
            open(pdf_path, 'rb'),
            content_type='application/pdf',
            filename=f'eld_log_{eld_log.id}_{eld_log.log_date}.pdf'
        )
        
    except ELDLog.DoesNotExist:
        return Response({'error': 'ELD log not found'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


@api_view(['GET'])
@permission_classes([IsDriverOrFleetManager])
def list_generated_pdfs(request):
    """
    List all generated PDF files.
    """
    try:
        from ..services.pdf_generator import ELDPDFGenerator
        pdf_generator = ELDPDFGenerator()
        pdf_files = pdf_generator.list_generated_pdfs()
        
        # Filter PDFs based on user permissions
        if not request.user.can_view_all_logs():
            # For drivers, only show their own PDFs
            user_pdf_files = []
            for pdf_file in pdf_files:
                # Extract ELD log ID from filename
                filename = pdf_file['filename']
                if filename.startswith('eld_log_'):
                    try:
                        eld_log_id = int(filename.split('_')[2])
                        eld_log = ELDLog.objects.get(id=eld_log_id)
                        if eld_log.driver == request.user:
                            user_pdf_files.append(pdf_file)
                    except (ValueError, ELDLog.DoesNotExist):
                        continue
            pdf_files = user_pdf_files
        
        return Response({
            'pdf_files': pdf_files,
            'total_count': len(pdf_files)
        })
        
    except Exception as e:
        return Response({'error': str(e)}, status=500)


@api_view(['GET'])
@permission_classes([IsDriverOrFleetManager])
def download_pdf_file(request, filename):
    """
    Download a specific PDF file by filename.
    """
    try:
        # Security check - ensure filename is safe
        if not filename.endswith('.pdf') or '..' in filename or '/' in filename:
            return Response({'error': 'Invalid filename'}, status=400)
        
        # Get PDF file path
        pdf_dir = Path(__file__).resolve().parent.parent.parent / 'pdfgenerated'
        pdf_path = pdf_dir / filename
        
        if not os.path.exists(pdf_path):
            return Response({'error': 'PDF file not found'}, status=404)
        
        # Check permissions for specific PDF
        if not request.user.can_view_all_logs():
            # Extract ELD log ID from filename
            if filename.startswith('eld_log_'):
                try:
                    eld_log_id = int(filename.split('_')[2])
                    eld_log = ELDLog.objects.get(id=eld_log_id)
                    if eld_log.driver != request.user:
                        return Response({'error': 'Permission denied'}, status=403)
                except (ValueError, ELDLog.DoesNotExist):
                    return Response({'error': 'Invalid PDF file'}, status=400)
        
        # Return PDF file for download
        return FileResponse(
            open(pdf_path, 'rb'),
            content_type='application/pdf',
            as_attachment=True,
            filename=filename
        )
        
    except Exception as e:
        return Response({'error': str(e)}, status=500)
