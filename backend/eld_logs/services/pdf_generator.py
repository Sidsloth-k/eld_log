"""
PDF generation service for ELD logs.
"""
from io import BytesIO
from decimal import Decimal
from datetime import datetime, time, timedelta
from django.http import HttpResponse
from django.utils import timezone
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib import colors
from reportlab.lib.colors import black, white, lightgrey, darkgrey, red
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from ..models import ELDLog, DutyStatusEntry


class ELDPDFGenerator:
    """
    Service for generating ELD log PDFs.
    """
    
    def __init__(self):
        self.page_width, self.page_height = letter
        self.margin = 0.5 * inch
        self.content_width = self.page_width - (2 * self.margin)
        self.content_height = self.page_height - (2 * self.margin)
        
    def generate_eld_log_pdf(self, eld_log: ELDLog, include_signature: bool = True, save_to_file: bool = True) -> HttpResponse:
        """
        Generate a complete ELD log PDF in the standard DOT format.
        
        Args:
            eld_log: ELD log instance
            include_signature: Whether to include signature line
            save_to_file: Whether to save PDF to pdfgenerated folder
            
        Returns:
            HttpResponse with PDF content
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=0.5 * inch,
            leftMargin=0.5 * inch,
            topMargin=0.5 * inch,
            bottomMargin=0.5 * inch
        )
        
        # Build PDF content
        story = []
        
        # Add header with DOT format
        story.extend(self._create_dot_header(eld_log))
        story.append(Spacer(1, 0.1 * inch))
        
        # Add driver and carrier information
        story.extend(self._create_driver_carrier_info(eld_log))
        story.append(Spacer(1, 0.1 * inch))
        
        # Add vehicle information
        story.extend(self._create_vehicle_info(eld_log))
        story.append(Spacer(1, 0.1 * inch))
        
        # Add 24-hour duty status grid
        story.extend(self._create_24_hour_grid(eld_log))
        story.append(Spacer(1, 0.1 * inch))
        
        # Add totals and certification
        story.extend(self._create_totals_section(eld_log))
        story.append(Spacer(1, 0.1 * inch))
        
        # Add signature section
        if include_signature:
            story.extend(self._create_signature_section(eld_log))
        
        # Build PDF
        doc.build(story)
        
        # Get PDF content
        buffer.seek(0)
        pdf_content = buffer.getvalue()
        buffer.close()
        
        # Save to file if requested
        if save_to_file:
            self._save_pdf_to_file(eld_log, pdf_content, include_signature)
        
        # Create HTTP response
        response = HttpResponse(pdf_content, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="eld_log_{eld_log.id}_{eld_log.log_date}.pdf"'
        
        return response
    
    def _create_dot_header(self, eld_log: ELDLog) -> list:
        """Create the DOT standard header section matching the blank form."""
        # Create header table with proper constraints
        header_data = [
            ['Drivers Daily Log', '', 'Original - File at home terminal.'],
            ['(24 hours)', '', 'Duplicate - Driver retains in his/her possession for 8 days.'],
            ['', '', ''],
            ['(month)', '(day)', '(year)'],
            [eld_log.log_date.strftime('%m'), eld_log.log_date.strftime('%d'), eld_log.log_date.strftime('%Y')]
        ]
        
        # Use precise column widths to fit page
        header_table = Table(header_data, colWidths=[2.2*inch, 1.6*inch, 2.2*inch])
        header_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, 0), 'LEFT'),
            ('ALIGN', (2, 0), (2, 1), 'RIGHT'),
            ('ALIGN', (0, 3), (2, 3), 'CENTER'),
            ('ALIGN', (0, 4), (2, 4), 'CENTER'),
            ('FONTNAME', (0, 0), (0, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (0, 1), 'Helvetica'),
            ('FONTNAME', (2, 0), (2, 1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (0, 1), 11),
            ('FONTSIZE', (2, 0), (2, 1), 7),
            ('FONTSIZE', (0, 3), (2, 4), 9),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 2),
            ('RIGHTPADDING', (0, 0), (-1, -1), 2),
            ('TOPPADDING', (0, 0), (-1, -1), 2),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ]))
        
        return [header_table, Spacer(1, 0.1 * inch)]
    
    def _create_driver_carrier_info(self, eld_log: ELDLog) -> list:
        """Create driver and carrier information section matching the blank form."""
        from reportlab.platypus import Paragraph
        from reportlab.lib.styles import getSampleStyleSheet
        
        styles = getSampleStyleSheet()
        
        # Create text wrapping styles with better spacing
        wrap_style = ParagraphStyle(
            'TextWrap',
            parent=styles['Normal'],
            fontSize=8,
            fontName='Helvetica',
            leading=10,
            leftIndent=0,
            rightIndent=5,  # Add right indent for spacing from column edge
            spaceBefore=0,
            spaceAfter=0,
            wordWrap='LTR'  # Enable word wrapping
        )
        
        # Create wrapped text paragraphs using real driver data from database
        driver_name = Paragraph(eld_log.driver.get_full_name(), wrap_style)
        carrier_name = Paragraph(eld_log.driver.carrier_name or '', wrap_style)
        carrier_address = Paragraph(eld_log.driver.carrier_address or '', wrap_style)
        home_terminal = Paragraph(eld_log.driver.home_terminal_address or '', wrap_style)
        
        # From/To section with proper column widths and text wrapping
        from_to_data = [
            ['From:', driver_name, 'Name of Carrier or Carriers:', carrier_name],
            ['To:', '', 'Main Office Address:', carrier_address],
            ['', '', 'Home Terminal Address:', home_terminal]
        ]
        
        # Adjust column widths to fit page properly with more space for carrier name
        from_to_table = Table(from_to_data, colWidths=[0.5*inch, 1.3*inch, 1.5*inch, 2.7*inch])
        from_to_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, 0), 'Helvetica-Bold'),
            ('FONTNAME', (2, 0), (2, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (0, 0), 8),
            ('FONTSIZE', (2, 0), (2, 0), 8),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('LEFTPADDING', (0, 0), (-1, -1), 2),
            ('RIGHTPADDING', (0, 0), (-1, -1), 2),
            ('TOPPADDING', (0, 0), (-1, -1), 2),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ]))
        
        return [from_to_table, Spacer(1, 0.1 * inch)]
    
    def _create_vehicle_info(self, eld_log: ELDLog) -> list:
        """Create vehicle information section matching the blank form."""
        # Mileage boxes using real trip data
        trip = eld_log.trip
        # Use actual driving hours to calculate estimated miles
        driving_hours = eld_log.total_driving_hours or 0
        estimated_miles = float(driving_hours) * 50  # Assume 50 mph average
        mileage_data = [
            ['Total Miles Driving Today', 'Total Mileage Today'],
            [f"{estimated_miles:.0f}", f"{estimated_miles:.0f}"]  # Both should be the same
        ]
        
        mileage_table = Table(mileage_data, colWidths=[2.5*inch, 2.5*inch])
        mileage_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('LEFTPADDING', (0, 0), (-1, -1), 3),
            ('RIGHTPADDING', (0, 0), (-1, -1), 3),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        
        # Vehicle identification using real driver vehicle data
        driver = eld_log.driver
        vehicle_id = f"License: {driver.license_number or 'N/A'} State: {driver.license_state or 'N/A'}"
        if len(vehicle_id) > 50:
            vehicle_id = vehicle_id[:50]
        
        vehicle_data = [
            ['Truck/Tractor and Trailer Numbers or License Plate[s]/State (show each unit)'],
            [vehicle_id]
        ]
        
        vehicle_table = Table(vehicle_data, colWidths=[5*inch])
        vehicle_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (0, 0), 9),
            ('FONTSIZE', (0, 1), (0, 1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('LEFTPADDING', (0, 0), (-1, -1), 1),
            ('RIGHTPADDING', (0, 0), (-1, -1), 1),
            ('TOPPADDING', (0, 0), (-1, -1), 1),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
        ]))
        
        return [mileage_table, Spacer(1, 0.1 * inch), vehicle_table, Spacer(1, 0.1 * inch)]
    
    def _create_24_hour_grid(self, eld_log: ELDLog) -> list:
        """Create the 24-hour duty status grid matching the blank form exactly."""
        from reportlab.platypus import KeepTogether
        from reportlab.lib import colors
        
        # Get duty entries for the day
        duty_entries = DutyStatusEntry.objects.filter(eld_log=eld_log).order_by('start_time')
        
        # Create a more precise grid structure
        # Time scale header with proper spacing
        time_scale = ['Mid-night', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', 
                      'Noon', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', 'Mid-night']
        
        # Create grid data with duty status rows
        grid_data = []
        
        # Add time scale header
        grid_data.append(time_scale)
        
        # Add duty status rows with proper labels
        duty_statuses = [
            '1. Off Duty',
            '2. Sleeper Berth', 
            '3. Driving',
            '4. On Duty (not driving)'
        ]
        
        for status in duty_statuses:
            row = [status] + [''] * 24  # 24 hours + status label
            grid_data.append(row)
        
        # Fill in duty entries with precise time markings
        for entry in duty_entries:
            start_hour = entry.start_time.hour
            start_minute = entry.start_time.minute
            end_hour = entry.end_time.hour
            end_minute = entry.end_time.minute
            
            # Map duty status to row index
            status_map = {
                'off_duty': 1,  # Row 1: Off Duty
                'sleeper_berth': 2,  # Row 2: Sleeper Berth
                'driving': 3,  # Row 3: Driving
                'on_duty_not_driving': 4  # Row 4: On Duty (not driving)
            }
            
            row_idx = status_map.get(entry.duty_status, 1)
            
            # Mark start time at exact position
            if start_hour < 24 and row_idx < len(grid_data):
                start_col = start_hour + 1
                if start_col < len(grid_data[row_idx]):
                    if start_minute == 0:
                        # Exact hour - mark with X
                        grid_data[row_idx][start_col] = 'X'
                    elif start_minute == 30:
                        # Half hour - mark with special character at column line
                        grid_data[row_idx][start_col] = '●'
                    else:
                        # Other time - mark with X
                        grid_data[row_idx][start_col] = 'X'
            
            # Mark end time at exact position
            if end_hour < 24 and row_idx < len(grid_data):
                end_col = end_hour + 1
                if end_col < len(grid_data[row_idx]):
                    if end_minute == 0:
                        # Exact hour - mark with X
                        grid_data[row_idx][end_col] = 'X'
                    elif end_minute == 30:
                        # Half hour - mark with special character at column line
                        grid_data[row_idx][end_col] = '●'
                    else:
                        # Other time - mark with X
                        grid_data[row_idx][end_col] = 'X'
            
            # Fill in ALL continuous periods between start and end (inclusive)
            current_hour = start_hour
            while current_hour <= end_hour:
                if current_hour < 24 and row_idx < len(grid_data):
                    col = current_hour + 1
                    if col < len(grid_data[row_idx]):
                        # Mark continuous period with X
                        grid_data[row_idx][col] = 'X'
                current_hour += 1
        
        # Calculate totals for each status using real database data
        totals = [0, 0, 0, 0]  # Off duty, Sleeper berth, Driving, On duty
        for entry in duty_entries:
            status_map = {
                'off_duty': 0,
                'sleeper_berth': 1,
                'driving': 2,
                'on_duty_not_driving': 3
            }
            idx = status_map.get(entry.duty_status, 0)
            totals[idx] += float(entry.duration_hours)
        
        # Create totals table for the right side with better formatting
        totals_data = [
            ['Total Hours', 'Off Duty', 'Sleeper Berth', 'Driving', 'On Duty'],
            ['', f"{totals[0]:.1f}", f"{totals[1]:.1f}", f"{totals[2]:.1f}", f"{totals[3]:.1f}"]
        ]
        
        # Create table with precise DOT formatting
        # Calculate column widths to fit the page properly
        status_col_width = 1.0 * inch
        hour_col_width = 0.2 * inch
        col_widths = [status_col_width] + [hour_col_width] * 24
        
        grid_table = Table(grid_data, colWidths=col_widths)
        
        # Create comprehensive table style for proper DOT formatting
        table_style = [
            # Basic alignment
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            
            # Font settings
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),  # Time scale header
            ('FONTNAME', (0, 1), (0, 4), 'Helvetica-Bold'),   # Status labels
            ('FONTSIZE', (0, 0), (-1, -1), 7),
            
            # Grid lines - create proper DOT grid
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            
            # Background colors
            ('BACKGROUND', (0, 0), (-1, 0), darkgrey),  # Time scale header
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            
            # Padding for better appearance
            ('LEFTPADDING', (0, 0), (-1, -1), 2),
            ('RIGHTPADDING', (0, 0), (-1, -1), 2),
            ('TOPPADDING', (0, 0), (-1, -1), 2),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
            
            # Specific styling for status rows
            ('ROWBACKGROUNDS', (0, 1), (-1, 4), [white, lightgrey, white, lightgrey]),
        ]
        
        grid_table.setStyle(TableStyle(table_style))
        
        # Create totals table positioned on the right with better column widths and text wrapping
        totals_table = Table(totals_data, colWidths=[1.2*inch, 0.6*inch, 0.6*inch, 0.6*inch, 0.6*inch])
        totals_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 7),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('BACKGROUND', (0, 0), (-1, 0), lightgrey),
            ('LEFTPADDING', (0, 0), (-1, -1), 3),
            ('RIGHTPADDING', (0, 0), (-1, -1), 3),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        
        return [grid_table, Spacer(1, 0.1 * inch), totals_table, Spacer(1, 0.1 * inch)]
    
    def _create_totals_section(self, eld_log: ELDLog) -> list:
        """Create totals and certification section matching the blank form."""
        # Calculate totals
        total_driving = eld_log.total_driving_hours
        total_on_duty = eld_log.total_on_duty_hours
        
        # Calculate off-duty and sleeper berth hours
        duty_entries = DutyStatusEntry.objects.filter(eld_log=eld_log)
        total_off_duty = sum(entry.duration_hours for entry in duty_entries if entry.duty_status == 'off_duty')
        total_sleeper_berth = sum(entry.duration_hours for entry in duty_entries if entry.duty_status == 'sleeper_berth')
        
        # Remarks section - leave blank for driver to fill
        remarks_text = ""
        remarks_data = [
            ['Remarks'],
            [remarks_text]
        ]
        
        remarks_table = Table(remarks_data, colWidths=[5*inch])
        remarks_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (0, 0), 9),
            ('FONTSIZE', (0, 1), (0, 1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('LEFTPADDING', (0, 0), (-1, -1), 1),
            ('RIGHTPADDING', (0, 0), (-1, -1), 1),
            ('TOPPADDING', (0, 0), (-1, -1), 1),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
        ]))
        
        # Shipping documents section - leave blank for driver to fill
        dvl_text = ""
        commodity_text = ""
        
        shipping_data = [
            ['DVL or Manifest No.', 'or', 'Shipper & Commodity'],
            [dvl_text, '', commodity_text]
        ]
        
        shipping_table = Table(shipping_data, colWidths=[1.5*inch, 0.5*inch, 3*inch])
        shipping_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (0, 0), 'Helvetica-Bold'),
            ('FONTNAME', (2, 0), (2, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('LEFTPADDING', (0, 0), (-1, -1), 1),
            ('RIGHTPADDING', (0, 0), (-1, -1), 1),
            ('TOPPADDING', (0, 0), (-1, -1), 1),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
        ]))
        
        # Duty status change log with text wrapping
        from reportlab.platypus import Paragraph
        from reportlab.lib.styles import getSampleStyleSheet
        
        styles = getSampleStyleSheet()
        
        # Create text wrapping style for long text
        long_text_style = ParagraphStyle(
            'LongTextWrap',
            parent=styles['Normal'],
            fontSize=7,
            fontName='Helvetica',
            leading=9,
            leftIndent=0,
            rightIndent=0,
            spaceBefore=0,
            spaceAfter=0
        )
        
        # Create wrapped paragraphs for long text
        instruction_text = Paragraph('Enter name of place you reported and where released from work and when and where each change of duty occurred.', long_text_style)
        terminal_text = Paragraph('Use time standard of home terminal.', long_text_style)
        
        change_log_data = [
            [instruction_text],
            [''],
            [terminal_text],
            ['']
        ]
        
        change_log_table = Table(change_log_data, colWidths=[5*inch])
        change_log_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, 1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (0, 1), 7),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('LEFTPADDING', (0, 0), (-1, -1), 2),
            ('RIGHTPADDING', (0, 0), (-1, -1), 2),
            ('TOPPADDING', (0, 0), (-1, -1), 2),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ]))
        
        # Recap section with text wrapping
        recap_text_style = ParagraphStyle(
            'RecapTextWrap',
            parent=styles['Normal'],
            fontSize=6,
            fontName='Helvetica',
            leading=8,
            leftIndent=0,
            rightIndent=0,
            spaceBefore=0,
            spaceAfter=0
        )
        
        # Create wrapped paragraphs for recap text
        recap_title = Paragraph('Recap: Complete at end of day', recap_text_style)
        duty_hours_title = Paragraph('On duty hours today, Total lines 3 & 4', recap_text_style)
        drivers_70_title = Paragraph('70 Hour/8 Day Drivers', recap_text_style)
        drivers_60_title = Paragraph('60 Hour/7 Day Drivers', recap_text_style)
        
        duty_hours_value = Paragraph(f"{total_on_duty:.1f}", recap_text_style)
        text_a_70 = Paragraph('A. Total hours on duty last 7 days including today.', recap_text_style)
        text_a_60 = Paragraph('A. Total hours on duty last 7 days including today.', recap_text_style)
        text_b_70 = Paragraph('B. Total hours available tomorrow 70 hr. minus A***', recap_text_style)
        text_b_60 = Paragraph('B. Total hours available tomorrow 60 hr. minus A***', recap_text_style)
        text_c_70 = Paragraph('C. Total hours on duty last 5 days including today.', recap_text_style)
        text_c_60 = Paragraph('C. Total hours on duty last 7 days including today.', recap_text_style)
        note_text = Paragraph('If you took 34 consecutive hours off duty you have 60/70 hours available', recap_text_style)
        
        recap_data = [
            [recap_title, duty_hours_title, drivers_70_title, drivers_60_title],
            ['', duty_hours_value, text_a_70, text_a_60],
            ['', '', text_b_70, text_b_60],
            ['', '', text_c_70, text_c_60],
            ['', '', '', note_text]
        ]
        
        # Adjust column widths to better fit content
        recap_table = Table(recap_data, colWidths=[1.0*inch, 1.3*inch, 1.3*inch, 1.4*inch])
        recap_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 6),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('LEFTPADDING', (0, 0), (-1, -1), 1),
            ('RIGHTPADDING', (0, 0), (-1, -1), 1),
            ('TOPPADDING', (0, 0), (-1, -1), 1),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
        ]))
        
        return [remarks_table, Spacer(1, 0.1 * inch), shipping_table, Spacer(1, 0.1 * inch), 
                change_log_table, Spacer(1, 0.1 * inch), recap_table]
    
    
    def _create_signature_section(self, eld_log: ELDLog) -> list:
        """Create signature section matching the blank form."""
        # Use real driver name from database
        driver_name = eld_log.driver.get_full_name()
        driver_name = driver_name[:25] if len(driver_name) > 25 else driver_name
        
        # Format certification date
        cert_date = ''
        if eld_log.certified_at:
            cert_date = eld_log.certified_at.strftime('%m/%d/%Y')
        
        # Driver signature section
        signature_data = [
            ['Driver Signature:', '_________________________', 'Date:', '_______________'],
            ['Print Name:', driver_name, '', ''],
            ['', '', '', ''],
            ['I certify that the entries on this record are true and correct.', '', '', ''],
            ['', '', '', ''],
        ]
        
        # Add certification section if certified
        if eld_log.is_certified and eld_log.certifier_name:
            certifier_name = eld_log.certifier_name[:25] if len(eld_log.certifier_name) > 25 else eld_log.certifier_name
            signature_data.append([f'{eld_log.certifier_title}\'s Signature:', certifier_name, 'Date:', cert_date])
        else:
            signature_data.append(['Fleet Manager\'s Signature:', '_________________________', 'Date:', '_______________'])
        
        signature_table = Table(signature_data, colWidths=[1.2*inch, 1.8*inch, 0.7*inch, 1.3*inch])
        signature_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (2, 0), (2, 0), 'LEFT'),
            ('ALIGN', (2, 5), (2, 5), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTNAME', (0, 0), (0, 0), 'Helvetica-Bold'),
            ('FONTNAME', (2, 0), (2, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 5), (0, 5), 'Helvetica-Bold'),
            ('FONTNAME', (2, 5), (2, 5), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('LEFTPADDING', (0, 0), (-1, -1), 1),
            ('RIGHTPADDING', (0, 0), (-1, -1), 1),
            ('TOPPADDING', (0, 0), (-1, -1), 1),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
        ]))
        
        return [Spacer(1, 0.2 * inch), signature_table]
    
    def _save_pdf_to_file(self, eld_log: ELDLog, pdf_content: bytes, include_signature: bool = True):
        """Save PDF to the pdfgenerated folder."""
        import os
        from pathlib import Path
        from datetime import datetime
        
        # Create pdfgenerated directory if it doesn't exist
        pdf_dir = Path(__file__).resolve().parent.parent.parent / 'pdfgenerated'
        pdf_dir.mkdir(exist_ok=True)
        
        # Generate filename with timestamp for uniqueness
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        signature_suffix = "_signed" if include_signature else "_unsigned"
        filename = f"eld_log_{eld_log.id}_{eld_log.log_date}_{timestamp}{signature_suffix}.pdf"
        file_path = pdf_dir / filename
        
        # Save PDF to file
        with open(file_path, 'wb') as f:
            f.write(pdf_content)
        
        print(f"[INFO] PDF saved to: {file_path}")
    
    def get_pdf_file_path(self, eld_log: ELDLog, include_signature: bool = True) -> str:
        """Get the file path for a saved PDF."""
        from pathlib import Path
        from datetime import datetime
        
        pdf_dir = Path(__file__).resolve().parent.parent.parent / 'pdfgenerated'
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        signature_suffix = "_signed" if include_signature else "_unsigned"
        filename = f"eld_log_{eld_log.id}_{eld_log.log_date}_{timestamp}{signature_suffix}.pdf"
        return str(pdf_dir / filename)
    
    def list_generated_pdfs(self) -> list:
        """List all generated PDF files."""
        from pathlib import Path
        import os
        
        pdf_dir = Path(__file__).resolve().parent.parent.parent / 'pdfgenerated'
        
        if not pdf_dir.exists():
            return []
        
        pdf_files = []
        for file_path in pdf_dir.glob("*.pdf"):
            stat = file_path.stat()
            pdf_files.append({
                'filename': file_path.name,
                'file_path': str(file_path),
                'size_bytes': stat.st_size,
                'created_at': stat.st_ctime,
                'modified_at': stat.st_mtime
            })
        
        return sorted(pdf_files, key=lambda x: x['created_at'], reverse=True)
