#!/usr/bin/env python3
"""
SWAN Motor Insurance Renewal Notice Generator
Generates 3-page motor insurance renewal notices in SWAN format:
1. Premium Explanation Letter (with signature placeholder)
2. Renewal Notice (with policy details table)
3. Young Driver's Excess Endorsement (for all policies)
"""

import os
import sys
import re
from datetime import datetime, timedelta
import pandas as pd
import PyPDF2
import io

# ReportLab imports
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph

print(" SWAN Motor Insurance Renewal Generator Starting...")

# PDF Configuration
width, height = A4
margin = 50

def setup_fonts():
    """Setup and register Cambria fonts"""
    print("📝 Setting up fonts...")
    
    # Font file paths
    font_dir = os.path.join(os.path.dirname(__file__), 'fonts')
    cambria_regular = os.path.join(font_dir, 'cambria.ttf')
    cambria_bold = os.path.join(font_dir, 'cambriab.ttf')
    
    # Verify font files exist
    if not os.path.isfile(cambria_regular):
        raise FileNotFoundError(f"Font file not found: {cambria_regular}")
    if not os.path.isfile(cambria_bold):
        raise FileNotFoundError(f"Font file not found: {cambria_bold}")
    
    # Register fonts
    try:
        pdfmetrics.registerFont(TTFont('Cambria', cambria_regular))
        pdfmetrics.registerFont(TTFont('Cambria-Bold', cambria_bold))
        print("✅ Cambria fonts registered successfully")
    except Exception as e:
        print(f"❌ Font registration failed: {str(e)}")
        raise

def format_amount(amount_str):
    """Format amount with comma delimiters and rounding"""
    try:
        amount = float(str(amount_str).replace(',', '').strip())
        return f"{int(round(amount)):,}"
    except (ValueError, AttributeError):
        return str(amount_str)

def safe_get(row, column_name, default=''):
    """Safely get and clean data from DataFrame row"""
    value = row.get(column_name, default)
    if pd.isna(value) or value is None:
        return default
    return str(value).strip()

def parse_cover_end_date(date_str):
    """Parse Cover End Date from various formats"""
    if not date_str:
        return None
    
    date_formats = [
        '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%Y-%m-%d',
        '%d/%m/%Y %H:%M:%S', '%d/%m/%Y %H:%M', '%d/%m/%Y',
        '%d-%m-%Y %H:%M:%S', '%d-%m-%Y %H:%M', '%d-%m-%Y',
        '%d %B %Y', '%d %b %Y'
    ]
    
    for date_format in date_formats:
        try:
            return datetime.strptime(date_str, date_format)
        except ValueError:
            continue
    
    return None

def calculate_renewal_dates(cover_end_date):
    """Calculate renewal start and end dates"""
    if not cover_end_date:
        return "1st October 2025", "30th September 2026"
    
    renewal_start = cover_end_date + timedelta(days=1)
    renewal_end = renewal_start + timedelta(days=364)
    
    # Format with proper ordinals
    start_day = renewal_start.day
    end_day = renewal_end.day
    
    start_suffix = "st" if start_day == 1 else ("nd" if start_day == 2 else ("rd" if start_day == 3 else "th"))
    end_suffix = "st" if end_day == 1 else ("nd" if end_day == 2 else ("rd" if end_day == 3 else "th"))
    
    start_formatted = f"{start_day}{start_suffix} {renewal_start.strftime('%B %Y')}"
    end_formatted = f"{end_day}{end_suffix} {renewal_end.strftime('%B %Y')}"
    
    return start_formatted, end_formatted

def clean_filename(name):
    """Clean name for safe filename usage - matches email system logic exactly"""
    safe_name = name
    # Replace common problematic characters (same as email system)
    safe_name = safe_name.replace('â€"', '-')  # Replace em dash
    safe_name = safe_name.replace('–', '-')    # Replace en dash
    safe_name = safe_name.replace('—', '-')    # Replace em dash
    safe_name = safe_name.replace('"', '')     # Remove quotes
    safe_name = safe_name.replace('"', '')     # Remove smart quotes left
    safe_name = safe_name.replace('"', '')     # Remove smart quotes right
    safe_name = safe_name.replace("'", '')     # Remove smart apostrophes
    safe_name = safe_name.replace('`', '')     # Remove backticks

    # Remove any remaining non-ASCII characters and replace with underscore
    safe_name = re.sub(r'[^\x00-\x7F]+', '_', safe_name)

    # Replace spaces and path separators
    safe_name = safe_name.replace(' ', '_').replace('/', '_').replace('\\', '_')

    # Remove multiple consecutive underscores
    safe_name = re.sub(r'_+', '_', safe_name)

    # Remove leading/trailing underscores
    safe_name = safe_name.strip('_')

    # Truncate name if too long (same as email system)
    max_name_length = 100
    if len(safe_name) > max_name_length:
        safe_name = safe_name[:max_name_length]
    
    return safe_name

def draw_swan_logo(c, y_pos):
    """Draw SWAN logo or text fallback"""
    logo_files = ["swan_logo.png", "swan_logo.jpg", "SWAN_logo.png", "SWAN_logo.jpg"]
    
    for logo_file in logo_files:
        if os.path.exists(logo_file):
            try:
                logo = ImageReader(logo_file)
                logo_width = 120
                logo_height = logo_width * (logo.getSize()[1] / logo.getSize()[0])
                c.drawImage(logo, margin, y_pos - logo_height, width=logo_width, height=logo_height)
                return y_pos - logo_height - 20
            except Exception as e:
                print(f"⚠️ Could not load logo {logo_file}: {str(e)}")
                continue
    
    # Fallback to text
    c.setFont("Cambria-Bold", 24)
    c.setFillColor(colors.Color(0, 0, 0.5))  # Dark blue color
    c.drawString(margin, y_pos - 30, "SWAN")
    c.setFillColor(colors.black)
    return y_pos - 50

def draw_footer_contact(c):
    """Draw standard SWAN footer contact information"""
    footer_y = 50
    c.setFont("Cambria", 8)
    
    # Set light grey color for footer text
    c.setFillColor(colors.Color(0.5, 0.5, 0.5))  # Light grey color
    
    # Left side
    c.drawString(margin, footer_y, "Swan General Ltd")
    c.drawString(margin, footer_y - 10, "Swan Centre")
    c.drawString(margin, footer_y - 20, "10 Intendance Street")
    c.drawString(margin, footer_y - 30, "Port Louis, Mauritius")
    
    # Right side
    c.drawString(width - margin - 150, footer_y, "T: (230) 207 3000")
    c.drawString(width - margin - 150, footer_y - 10, "F: (230) 208 8898")
    c.drawString(width - margin - 150, footer_y - 20, "W: swan@office.com")
    c.drawString(width - margin - 150, footer_y - 30, "BRN C06030062")  # Aligned with email line
    
    # Reset to black color for subsequent text
    c.setFillColor(colors.black)

def create_page1_premium_letter(c, data):
    """Create Page 1 - Premium Explanation Letter with signature placeholder"""
    y_pos = height - margin
    
    # SWAN Logo
    y_pos = draw_swan_logo(c, y_pos)
    
    # Date (top right)
    c.setFont("Cambria", 10)
    date_text = f"Date: {data['current_date']}"
    date_width = c.stringWidth(date_text, "Cambria", 10)
    c.drawString(width - margin - date_width, height - margin - 20, date_text)
    
    # Greeting
    c.setFont("Cambria", 11)
    c.drawString(margin, y_pos, "Dear Esteemed Client,")
    y_pos -= 30
    
    # Subject line
    c.setFont("Cambria-Bold", 11)
    c.drawString(margin, y_pos, "Re: Your motor insurance premium")
    y_pos -= 25
    
    # Justified paragraph style
    justified_style = ParagraphStyle(
        'Justified',
        fontName='Cambria',
        fontSize=10,
        alignment=TA_JUSTIFY,
        leftIndent=0,
        rightIndent=0,
        spaceAfter=12,
        leading=14
    )
    
    # First paragraph
    para1_text = "We take pleasure in submitting to you the terms for your forthcoming renewal, and in order to continue to provide you with our customary high level of service, it is our responsibility to ensure that your cover is carefully aligned with the current market conditions, including the realistic cost of repairs and other related services."
    para1 = Paragraph(para1_text, justified_style)
    para1.wrapOn(c, width - 2 * margin, 100)
    para1.drawOn(c, margin, y_pos - para1.height)
    y_pos -= para1.height + 10
    
    # Second paragraph
    para2_text = "We outline, hereunder, some of the major factors impacting motor insurance premium to enable you to better understand the dynamics and its impact on the performance of the Motor insurance portfolio:"
    para2 = Paragraph(para2_text, justified_style)
    para2.wrapOn(c, width - 2 * margin, 100)
    para2.drawOn(c, margin, y_pos - para2.height)
    y_pos -= para2.height + 15
    
    # Bullet points
    bullet_points = [
        {
            "title": "Inflation:",
            "text": "Inflation affects all sectors of the economy, not only the car insurance industry. The cost of living has been rising continually in Mauritius, since the past few years, and this has also led to an inordinate increase in the cost of labour in our service providers, including but not limited to repairers, garages, spare parts providers, etc. As a result, there is a need to account for those increased costs in claims payouts through the premium."
        },
        {
            "title": "Repair and replacement costs:",
            "text": "Following the Covid-19 pandemic, the global supply chain cycle has experienced significant strain, leading to a surge in the cost of spare parts, labour and specialised equipment required for repairs, resulting in higher claim costs. Additionally, cars are also becoming more sophisticated with the increased use of innovative and expensive technology, which, in consequence, leads to higher repair costs."
        },
        {
            "title": "Frequency and severity of accidents:",
            "text": "Over the past few years, there has also been a significant rise in the frequency and severity of accidents. More accidents translate into more claims and, as a result insurance premiums are required to be adjusted to reflect the increased risk associated with insuring vehicles."
        },
        {
            "title": "Economic factors and current market conditions:",
            "text": "There are numerous other macro- and micro-economic factors which play a significant role in shaping our insurance premiums, affecting both the supply and demand dynamics in the insurance industry, such as, the depreciation of our local currency, the increase in cost of freight, amongst others."
        },
        {
            "title": "Reinsurance:",
            "text": "The frequency and severity of natural catastrophe events, like floods, flash floods, storm surge, cyclones, etc. have caused substantial rate increases in the global reinsurance market. This rise in reinsurance costs has ultimately led to an increase in the insurance premium as well."
        }
    ]
    
    for bullet in bullet_points:
        # Bullet point title
        c.setFont("Cambria-Bold", 10)
        c.drawString(margin + 10, y_pos, f"• {bullet['title']}")
        
        # Bullet point text
        bullet_text = Paragraph(bullet['text'], justified_style)
        bullet_text.wrapOn(c, width - 2 * margin - 20, 200)
        bullet_text.drawOn(c, margin + 20, y_pos - bullet_text.height - 5)
        y_pos -= bullet_text.height + 20
    
    # Closing paragraphs
    y_pos -= 10
    
    closing1_text = "We trust the above will clarify any query you may have in respect of your renewal terms."
    closing1 = Paragraph(closing1_text, justified_style)
    closing1.wrapOn(c, width - 2 * margin, 100)
    closing1.drawOn(c, margin, y_pos - closing1.height)
    y_pos -= closing1.height + 10
    
    closing2_text = "Our colleagues at SWAN Head office and Branches or your agent remain available, and you may reach out to them for any further clarification."
    closing2 = Paragraph(closing2_text, justified_style)
    closing2.wrapOn(c, width - 2 * margin, 100)
    closing2.drawOn(c, margin, y_pos - closing2.height)
    y_pos -= closing2.height + 20
    
    # Sign off
    c.setFont("Cambria", 10)
    c.drawString(margin, y_pos, "Yours sincerely,")
    y_pos -= 20  # Much closer to "Yours sincerely,"
    
    # Signature image - 60% of original size
    if os.path.exists("signature.png"):
        try:
            signature_img = ImageReader("signature.png")
            signature_width = 72  # 60% of 120px = 72px
            signature_height = signature_width * (signature_img.getSize()[1] / signature_img.getSize()[0])
            c.drawImage(signature_img, margin, y_pos - signature_height, width=signature_width, height=signature_height)
            y_pos -= signature_height + 10  # Minimal spacing after signature
            print("✅ Signature image added successfully")
        except Exception as e:
            print(f"⚠️ Could not load signature image: {str(e)}")
            # Fallback to placeholder text
            c.setFont("Cambria", 9)
            c.setFillColor(colors.grey)
            c.drawString(margin, y_pos, "[Signature image not found]")
            c.setFillColor(colors.black)
            y_pos -= 30
    else:
        # Fallback if signature.png doesn't exist
        c.setFont("Cambria", 9)
        c.setFillColor(colors.grey)
        c.drawString(margin, y_pos, "[signature.png not found]")
        c.setFillColor(colors.black)
        y_pos -= 30
    
    # Department info - moved up closer to signature
    c.setFont("Cambria", 10)
    c.drawString(margin, y_pos, "Motor Underwriting dept")
    y_pos -= 12
    c.drawString(margin, y_pos, "SWAN General Ltd")
    
    # Draw footer contact info
    draw_footer_contact(c)

def create_page2_renewal_notice(c, data):
    """Create Page 2 - Renewal Notice with policy details table"""
    y_pos = height - margin
    
    # SWAN Logo
    y_pos = draw_swan_logo(c, y_pos)
    
    # Header - RENEWAL NOTICE
    c.setFont("Cambria-Bold", 14)
    header_text = "RENEWAL NOTICE"
    header_width = c.stringWidth(header_text, "Cambria-Bold", 14)
    c.drawString((width - header_width) / 2, y_pos, header_text)
    y_pos -= 30
    
    # Account and Date info
    c.setFont("Cambria", 10)
    c.drawString(margin, y_pos, f"Account No: {data['account_number']}")
    date_text = f"DATE: {data['current_date']}"
    date_width = c.stringWidth(date_text, "Cambria", 10)
    c.drawString(width - margin - date_width, y_pos, date_text)
    y_pos -= 20
    
    # Client name
    c.setFont("Cambria-Bold", 10)
    c.drawString(margin, y_pos, data['name'])
    y_pos -= 15
    
    # Address
    c.setFont("Cambria", 10)
    c.drawString(margin, y_pos, data['address1'])
    y_pos -= 12
    if data['address2']:
        c.drawString(margin, y_pos, data['address2'])
        y_pos -= 12
    if data['address3']:
        c.drawString(margin, y_pos, data['address3'])
        y_pos -= 12
    y_pos -= 10
    
    # Greeting
    c.drawString(margin, y_pos, "Dear Client,")
    y_pos -= 20
    
    # Policy reference
    c.setFont("Cambria-Bold", 10)
    c.drawString(margin, y_pos, f"Re: Motor Insurance Policy No. {data['policy_no']}")
    y_pos -= 20
    
    # Main text
    justified_style = ParagraphStyle(
        'Justified',
        fontName='Cambria',
        fontSize=10,
        alignment=TA_JUSTIFY,
        leftIndent=0,
        rightIndent=0,
        spaceAfter=6,
        leading=12
    )
    
    main_text = f"We wish to inform you that the above numbered Policy will fall due for renewal on the 1st October 2025 and are pleased to invite renewal on the following terms below:"
    para_main = Paragraph(main_text, justified_style)
    para_main.wrapOn(c, width - 2 * margin, 100)
    para_main.drawOn(c, margin, y_pos - para_main.height)
    y_pos -= para_main.height + 20
    
    # Renewal Period
    c.setFont("Cambria-Bold", 10)
    c.drawString(margin, y_pos, f"Renewal Period: {data['renewal_start']} to {data['renewal_end']}")
    y_pos -= 15  # Reduced spacing
    
    # Policy details table - optimized to fit page width exactly
    table_headers = [
        "Description", 
        "Sum Insured (Rs)", 
        "Existing Sum Insured (Rs)", 
        "Renewal Premium Including Policy Fee & Charges", 
        "Pay Instantly and receive 5%", 
        "Pay by Installments*"
    ]
    
    # Table data
    vehicle_desc = f"PRIVATE CAR COMPREHENSIVE\n{data['make']} {data['model']}\n{data['vehicle_no']}"
    
    table_data = [
        vehicle_desc,
        format_amount(data['idv']),
        format_amount(data['idv']),
        f"Rs. {format_amount(data['new_net_premium'])}",
        data['discount_amount'],
        "Please contact representative of our office"
    ]
    
    # Professional table layout - use available space efficiently
    available_width = width - 2 * margin  # Total available width
    col_widths = [120, 65, 65, 80, 70, 95]  # Total = 495 (fits within ~495 available width)
    row_height = 50  # Optimized height for professional appearance
    
    # Set line width for crisp table borders
    c.setLineWidth(1)  # Ensure crisp 1-point borders
    
    # Table header with professional text placement - use available space properly
    c.setFillColor(colors.lightgrey)
    x_pos = margin
    for i, header in enumerate(table_headers):
        c.rect(x_pos, y_pos - row_height, col_widths[i], row_height, fill=1, stroke=1)
        c.setFillColor(colors.black)
        c.setFont("Cambria-Bold", 8)  # Slightly larger font for better readability
        
        # Professional header layout - use horizontal space efficiently
        if header == "Description":
            # Center the text in the column
            text_width = c.stringWidth("Description", "Cambria-Bold", 8)
            text_x = x_pos + (col_widths[i] - text_width) / 2
            c.drawString(text_x, y_pos - 25, "Description")
            
        elif header == "Sum Insured (Rs)":
            # Use 2 lines efficiently
            c.drawString(x_pos + 8, y_pos - 18, "Sum Insured")
            c.drawString(x_pos + 20, y_pos - 32, "(Rs)")
            
        elif header == "Existing Sum Insured (Rs)":
            # Use 2 lines efficiently
            c.drawString(x_pos + 5, y_pos - 18, "Existing Sum")
            c.drawString(x_pos + 5, y_pos - 32, "Insured (Rs)")
            
        elif header == "Renewal Premium Including Policy Fee & Charges":
            # Use available width - 2 lines
            c.drawString(x_pos + 2, y_pos - 18, "Renewal Premium")
            c.drawString(x_pos + 2, y_pos - 32, "Including Policy")
            c.drawString(x_pos + 2, y_pos - 42, "Fee & Charges")
            
        elif header == "Pay Instantly and receive 5%":
            # Use available width - 2 lines
            c.drawString(x_pos + 5, y_pos - 18, "Pay Instantly")
            c.drawString(x_pos + 5, y_pos - 32, "and receive 5%")
            
        elif header == "Pay by Installments*":
            # Use available width - 2 lines
            c.drawString(x_pos + 15, y_pos - 18, "Pay by")
            c.drawString(x_pos + 5, y_pos - 32, "Installments*")
        
        c.setFillColor(colors.lightgrey)
        x_pos += col_widths[i]
    
    y_pos -= row_height
    
    # Table data row - professional layout with proper spacing
    c.setFillColor(colors.white)
    c.setLineWidth(1)  # Ensure crisp borders for data row
    x_pos = margin
    for i, cell_data in enumerate(table_data):
        c.rect(x_pos, y_pos - row_height, col_widths[i], row_height, fill=1, stroke=1)
        c.setFillColor(colors.black)
        
        if i == 0:  # Vehicle description - clean multi-line layout
            c.setFont("Cambria", 8)
            lines = cell_data.split('\n')
            line_y = y_pos - 10
            for line in lines:
                if line.strip():
                    # Clean text layout for vehicle description
                    if len(line) > 18:  # Wrap only if really necessary
                        words = line.split()
                        current_line = ""
                        for word in words:
                            if len(current_line + word) < 17:
                                current_line += word + " "
                            else:
                                if current_line:
                                    c.drawString(x_pos + 3, line_y, current_line.strip())
                                    line_y -= 8
                                current_line = word + " "
                        if current_line:
                            c.drawString(x_pos + 3, line_y, current_line.strip())
                            line_y -= 8
                    else:
                        c.drawString(x_pos + 3, line_y, line)
                        line_y -= 8
        else:
            # Other columns - clean centered alignment
            c.setFont("Cambria", 8)
            cell_text = str(cell_data)
            
            # Handle long text in last column professionally
            if i == 5:  # "Pay by Installments" column
                c.setFont("Cambria", 7)  # Readable font size
                words = cell_text.split()
                lines = []
                current_line = ""
                for word in words:
                    if len(current_line + word) < 16:  # Use available width better
                        current_line += word + " "
                    else:
                        if current_line:
                            lines.append(current_line.strip())
                        current_line = word + " "
                if current_line:
                    lines.append(current_line.strip())
                
                # Draw wrapped text - properly centered
                start_y = y_pos - 15
                for j, line in enumerate(lines[:2]):  # Limit to 2 lines for cleaner look
                    text_width = c.stringWidth(line, "Cambria", 7)
                    text_x = x_pos + (col_widths[i] - text_width) / 2
                    c.drawString(text_x, start_y - (j * 10), line)
            else:
                # Center other data properly
                text_width = c.stringWidth(cell_text, "Cambria", 8)
                text_x = x_pos + (col_widths[i] - text_width) / 2
                c.drawString(text_x, y_pos - 25, cell_text)
        
        c.setFillColor(colors.white)
        x_pos += col_widths[i]
    
    y_pos -= row_height + 5  # Reduced spacing after table (move text up)
    
    # Additional notes
    c.setFont("Cambria", 9)
    c.drawString(margin, y_pos, "Go Paperless and save Rs.225/-")
    y_pos -= 15
    c.drawString(margin, y_pos, "* Administrative Fee / Loading may apply on payment by installments")
    y_pos -= 15  # Reduced spacing
    
    # Additional paragraphs
    para_texts = [
        "The rating mentioned above is only an estimate of the current value of your vehicle, considering the persistent depreciation of the Mauritian rupee vis-à-vis major currencies, and might not represent the correct market value of your vehicle.",
        "We therefore strongly recommend that you insure your vehicle for its current market value by taking into consideration all the factors which determine its market value including but not limited to its age, mileage, condition as well as the prevailing fiscal measures. If therefore, you wish to amend the above Sum Insured to reflect the true market value.",
        "It is important for you to note that should your vehicle be treated as a total loss following an insured peril, you will be compensated only for a sum equivalent to the actual market value of your vehicle at the time of the loss which can prove to be a lesser amount than the Sum Insured. Also note that under no circumstances, we shall pay a sum which is greater than the sum insured.",
        "We wish to inform you that a 'Young Driver's Excess', as per attachment, will be endorsed to your policy as from renewal date.",
        "We look forward to hearing from you prior to the 21st September 2025, should you wish to bring any alteration, otherwise your policy will be renewed automatically on the above basis.",
        "We would request you to return the enclosed premium payment agreement form indicating your mode of payment for the coming period of insurance and in the meantime updating the information on your file where applicable.",
        "Should you require assistance, do not hesitate to contact the Individual Business Unit on the 2073000."
    ]
    
    for para_text in para_texts:
        para = Paragraph(para_text, justified_style)
        para.wrapOn(c, width - 2 * margin, 100)
        para.drawOn(c, margin, y_pos - para.height)
        y_pos -= para.height + 6  # Reduced spacing between paragraphs
    
    # Company signature with proper spacing
    y_pos -= 5
    c.setFont("Cambria-Bold", 10)
    c.drawString(margin, y_pos, "SWAN GENERAL LTD")
    y_pos -= 20
    
    # Computer generated note
    c.setFont("Cambria-Bold", 9)
    comp_note = "THIS COMPUTER GENERATED DOCUMENT REQUIRES NO SIGNATURE"
    comp_width = c.stringWidth(comp_note, "Cambria-Bold", 9)
    c.drawString((width - comp_width) / 2, y_pos, comp_note)
    y_pos -= 70  # Much larger spacing to ensure no overlap
    
    # Renewal Instructions box - ensure it fits on page
    box_height = 35  # Reduced height to prevent overflow
    if y_pos - box_height < 80:  # If too close to bottom, adjust more conservatively
        y_pos = 120  # Move up to ensure it fits but not too high
    
    c.setFillColor(colors.lightgrey)
    c.rect(margin, y_pos - box_height, width - 2 * margin, box_height, fill=1, stroke=1)
    
    c.setFillColor(colors.black)
    c.setFont("Cambria-Bold", 9)
    c.drawString(margin + 10, y_pos - 12, "Renewal Instructions / Remarks")
    
    # Checkboxes with better positioning
    c.setFont("Cambria", 8)
    checkbox_y = y_pos - 25
    c.rect(margin + 20, checkbox_y - 3, 6, 6, fill=0, stroke=1)
    c.drawString(margin + 30, checkbox_y, "Renew as invited")
    
    c.rect(margin + 150, checkbox_y - 3, 6, 6, fill=0, stroke=1)
    c.drawString(margin + 160, checkbox_y, "Renew with the following alteration(s):")
    
    # Date and Signature fields - properly positioned
    c.drawString(width - margin - 140, y_pos - 12, "Date: ________________")
    c.drawString(width - margin - 140, y_pos - 25, "Signature: ________________")
    
    # Draw footer contact info
    draw_footer_contact(c)

def create_page3_young_driver_excess(c, data):
    """Create Page 3 - Young Driver's Excess Endorsement (for all policies)"""
    y_pos = height - margin
    
    # SWAN Logo
    y_pos = draw_swan_logo(c, y_pos)
    
    # Date (top right)
    c.setFont("Cambria", 10)
    date_text = f"Date: {data['current_date']}"
    date_width = c.stringWidth(date_text, "Cambria", 10)
    c.drawString(width - margin - date_width, height - margin - 20, date_text)
    
    # Endorsement details
    c.setFont("Cambria", 11)
    c.drawString(margin, y_pos, f"ENDORSEMENT attaching to and forming part of Policy Number {data['policy_no']} in the name of")
    y_pos -= 15
    c.setFont("Cambria-Bold", 11)
    c.drawString(margin, y_pos, data['name'])
    y_pos -= 40
    
    # Young Driver's Excess header
    c.setFont("Cambria-Bold", 12)
    header_text = "YOUNG DRIVER'S EXCESS"
    header_width = c.stringWidth(header_text, "Cambria-Bold", 12)
    c.drawString((width - header_width) / 2, y_pos, header_text)
    y_pos -= 30
    
    # Justified paragraph style
    justified_style = ParagraphStyle(
        'Justified',
        fontName='Cambria',
        fontSize=10,
        alignment=TA_JUSTIFY,
        leftIndent=0,
        rightIndent=0,
        spaceAfter=6,
        leading=12
    )
    
    # Main paragraph
    main_text = f"It is hereby understood and agreed that, with effect from the 01 April 2023 the indemnity granted under Section 1 - LOSS OR DAMAGE TO YOUR CAR of this Policy shall be subject to an excess of Rs. 5,000 in respect of each and every claim whilst Your Car is being driven by any person who:"
    
    para_main = Paragraph(main_text, justified_style)
    para_main.wrapOn(c, width - 2 * margin, 100)
    para_main.drawOn(c, margin, y_pos - para_main.height)
    y_pos -= para_main.height + 15
    
    # Conditions list
    conditions = [
        "(1) is under the age of 25;",
        "(2) holds a provisional driving licence;",
        "(3) has not held for a period of 5 years a driving licence other than a provisional driving licence."
    ]
    
    c.setFont("Cambria", 10)
    for condition in conditions:
        c.drawString(margin + 20, y_pos, condition)
        y_pos -= 15
    
    y_pos -= 10
    
    # Additional clause
    additional_text = "The Young Driver's Excess shall apply in addition to any other excess applicable."
    para_additional = Paragraph(additional_text, justified_style)
    para_additional.wrapOn(c, width - 2 * margin, 100)
    para_additional.drawOn(c, margin, y_pos - para_additional.height)
    y_pos -= para_additional.height + 15
    
    # Terms and conditions
    terms_text = "All the terms and conditions of this Policy remain otherwise unaltered."
    para_terms = Paragraph(terms_text, justified_style)
    para_terms.wrapOn(c, width - 2 * margin, 100)
    para_terms.drawOn(c, margin, y_pos - para_terms.height)
    y_pos -= para_terms.height + 30
    
    # For and on behalf
    c.drawString(margin, y_pos, "For and on behalf")
    y_pos -= 30
    
    # Company name
    c.setFont("Cambria-Bold", 11)
    c.drawString(margin, y_pos, "SWAN GENERAL LTD")
    y_pos -= 15
    
    # Computer generated note
    c.setFont("Cambria", 9)
    comp_note = "THIS COMPUTER GENERATED DOCUMENT REQUIRES NO SIGNATURE"
    comp_width = c.stringWidth(comp_note, "Cambria", 9)
    c.drawString((width - comp_width) / 2, y_pos, comp_note)
    
    # Draw footer contact info
    draw_footer_contact(c)

def create_swan_motor_renewal_pdf():
    """Main function to create SWAN Motor Insurance Renewal Notice PDFs from Excel data"""
    
    print("📊 Reading Excel file...")
    
    # Create output directory
    output_dir = "output_motor"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📁 Created output directory: {output_dir}")
    
    # Read Excel file
    try:
        df = pd.read_excel('output_motor_renewal.xlsx')
        print(f"✅ Loaded {len(df)} records from output_motor_renewal.xlsx")
        print(f"📋 Available columns: {list(df.columns)}")
    except FileNotFoundError:
        print("❌ Error: output_motor_renewal.xlsx not found!")
        return
    except Exception as e:
        print(f"❌ Error reading Excel file: {str(e)}")
        return
    
    # Process each row
    successful_count = 0
    for index, row in df.iterrows():
        print(f"\n🔄 Processing record {index+1}/{len(df)}...")
        
        try:
            # Validate New Net Premium
            new_net_premium_raw = safe_get(row, 'New Net Premium')
            try:
                float(new_net_premium_raw.replace(',', ''))
                is_numeric_premium = True
            except (ValueError, AttributeError):
                is_numeric_premium = False
            
            if not is_numeric_premium or not new_net_premium_raw.strip():
                print(f"⚠️ Skipping record {index+1}: Invalid 'New Net Premium' value: '{new_net_premium_raw}'")
                continue
            
            # Extract and prepare policy data
            policy_data = {
                'current_date': datetime.now().strftime('%d %B %Y'),
                'title': safe_get(row, 'Title'),
                'firstname': safe_get(row, 'Firstname'),
                'surname': safe_get(row, 'Surname'),
                'name': f"{safe_get(row, 'Title')} {safe_get(row, 'Firstname')} {safe_get(row, 'Surname')}".strip(),
                'address1': safe_get(row, 'Address1'),
                'address2': safe_get(row, 'Address2'),
                'address3': safe_get(row, 'Address3'),
                'account_number': safe_get(row, 'AccountNumber'),
                'policy_no': safe_get(row, 'Policy No'),
                'cover_end_dt': safe_get(row, 'Cover End Dt'),
                'make': safe_get(row, 'Make'),
                'model': safe_get(row, 'Model'),
                'vehicle_no': safe_get(row, 'Vehicle No'),
                'chassis_no': safe_get(row, 'Chassis No'),
                'compulsory_excess': safe_get(row, 'Compulsory Excess'),
                'idv': safe_get(row, 'IDV'),
                'new_net_premium': new_net_premium_raw,
                'nic': safe_get(row, 'NIC Number'),
                'business_type': safe_get(row, 'Business Type'),
                'old_policy_no': safe_get(row, 'Old Policy No')
            }
            
            # Calculate renewal dates
            cover_end_date = parse_cover_end_date(policy_data['cover_end_dt'])
            if cover_end_date:
                renewal_start, renewal_end = calculate_renewal_dates(cover_end_date)
                policy_data['renewal_start'] = renewal_start
                policy_data['renewal_end'] = renewal_end
                print(f"📅 Renewal period: {renewal_start} to {renewal_end}")
            else:
                print(f"⚠️ Could not parse Cover End Date: '{policy_data['cover_end_dt']}', using defaults")
                policy_data['renewal_start'] = "1st October 2025"
                policy_data['renewal_end'] = "30th September 2026"
            
            # Calculate discounted amount (95% of premium after 5% discount)
            try:
                premium_amount = float(policy_data['new_net_premium'].replace(',', ''))
                discounted_amount = premium_amount * 0.95  # 95% of original (after 5% discount)
                policy_data['discount_amount'] = f"Rs. {format_amount(str(discounted_amount))}"
            except:
                policy_data['discount_amount'] = "Rs. 0"
            
            # Generate PDF filename
            safe_name = clean_filename(policy_data['name'])
            safe_policy = policy_data['policy_no'].replace('/', '_').replace('\\', '_')
            pdf_filename = os.path.join(output_dir, f"SWAN_Motor_Renewal_{safe_name}_{safe_policy}.pdf")
            
            print(f"📄 Creating PDF: {os.path.basename(pdf_filename)}")
            
            # Create PDF with 3 pages
            c = canvas.Canvas(pdf_filename, pagesize=A4)
            
            # PAGE 1 - Premium Explanation Letter
            create_page1_premium_letter(c, policy_data)
            
            # PAGE 2 - Renewal Notice
            c.showPage()
            create_page2_renewal_notice(c, policy_data)
            
            # PAGE 3 - Young Driver's Excess Endorsement
            c.showPage()
            create_page3_young_driver_excess(c, policy_data)
            
            # Save the 3-page PDF
            c.save()
            
            # Merge with annex1.pdf to create final 6-page PDF
            try:
                if os.path.exists("annex1.pdf"):
                    # Create temporary filename for the 3-page PDF
                    temp_filename = pdf_filename.replace('.pdf', '_temp.pdf')
                    
                    # Remove temp file if it exists
                    if os.path.exists(temp_filename):
                        os.remove(temp_filename)
                    
                    os.rename(pdf_filename, temp_filename)
                    
                    # Merge the 3-page PDF with annex1.pdf (using older PyPDF2 syntax)
                    merger = PyPDF2.PdfFileMerger()
                    
                    # Add the 3-page policy PDF
                    merger.append(temp_filename)
                    
                    # Add the 3-page annex PDF
                    merger.append("annex1.pdf")
                    
                    # Write the final 6-page PDF
                    with open(pdf_filename, 'wb') as output_file:
                        merger.write(output_file)
                    
                    merger.close()
                    
                    # Clean up temporary file
                    os.remove(temp_filename)
                    
                    print(f"📎 Merged with annex1.pdf - Final PDF: 6 pages")
                else:
                    print(f"⚠️ annex1.pdf not found - PDF contains only 3 pages")
                    
            except Exception as e:
                print(f"⚠️ Error merging annex: {str(e)} - PDF contains only 3 pages")
            
            successful_count += 1
            print(f"✅ Successfully generated PDF for {policy_data['name']}")
            
        except Exception as e:
            print(f"❌ Error processing record {index+1}: {str(e)}")
            continue
    
    print(f"\n🎉 Processing completed!")
    print(f"📊 Successfully generated {successful_count} out of {len(df)} PDFs")

def main():
    """Main entry point"""
    try:
        print("🦢 SWAN Motor Insurance Renewal Generator")
        print("=" * 50)
        
        # Setup fonts
        setup_fonts()
        
        # Generate PDFs
        create_swan_motor_renewal_pdf()
        
        print("\n✅ All done!")
        
    except Exception as e:
        print(f"\n❌ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)