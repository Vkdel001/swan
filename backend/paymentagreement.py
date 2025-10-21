#!/usr/bin/env python3
"""
SWAN Premium Payment Agreement Form Generator
Generates 2-page premium payment agreement forms in SWAN format:
1. Terms and Conditions applicable to the Premium Payment Agreement Form
2. Automatic Renewal Premium Payment Agreement Form (Individual Client)
"""

import os
import sys
import re
from datetime import datetime, timedelta
import pandas as pd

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

print("📄 SWAN Premium Payment Agreement Generator Starting...")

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

def safe_get(row, column_name, default=''):
    """Safely get and clean data from DataFrame row"""
    value = row.get(column_name, default)
    if pd.isna(value) or value is None:
        return default
    return str(value).strip()

def clean_filename(name):
    """Clean name for safe filename usage"""
    # Remove non-ASCII characters
    safe_name = re.sub(r'[^\x00-\x7F]+', '_', name)
    # Replace problematic characters
    safe_name = safe_name.replace(' ', '_').replace('/', '_').replace('\\', '_')
    # Remove multiple underscores
    safe_name = re.sub(r'_+', '_', safe_name).strip('_')
    # Truncate if too long
    return safe_name[:100] if len(safe_name) > 100 else safe_name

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
    footer_y = 60  # Moved up slightly to avoid overlap
    c.setFont("Cambria", 7)  # Smaller font size
    
    # Set light grey color for footer text
    c.setFillColor(colors.Color(0.5, 0.5, 0.5))  # Light grey color
    
    # Left side - more compact
    c.drawString(margin, footer_y, "Swan General Ltd, Swan Centre, 10 Intendance Street")
    c.drawString(margin, footer_y - 8, "Port Louis, Mauritius")
    
    # Right side - more compact
    c.drawString(width - margin - 120, footer_y, "T: (230) 207 3000  F: (230) 208 8898")
    c.drawString(width - margin - 120, footer_y - 8, "W: swan@office.com  BRN C06030062")
    
    # Reset to black color for subsequent text
    c.setFillColor(colors.black)

def create_page1_terms_conditions(c, data):
    """Create Page 1 - Terms and Conditions applicable to the Premium Payment Agreement Form"""
    y_pos = height - margin
    
    # SWAN Logo
    y_pos = draw_swan_logo(c, y_pos)
    
    # Title
    c.setFont("Cambria-Bold", 12)
    title_text = 'Terms and Conditions applicable to the Premium Payment Agreement Form ("PPA Form")'
    title_width = c.stringWidth(title_text, "Cambria-Bold", 12)
    c.drawString((width - title_width) / 2, y_pos, title_text)
    y_pos -= 30
    
    # Create justified paragraph style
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
    
    # Terms and conditions content
    terms_sections = [
        {
            "number": "1.",
            "text": "The Client agrees to be contractually bound by the terms of the PPA Form which is a credit arrangement in which Swan General Ltd grants the Client credit facilities for the payment of premiums in full or by instalments and the Client indicates his or his preferred mode of payment of premiums from a choice of payment in full in cash, cheque, debit or credit card or by bank transfer or by instalments through direct debit."
        },
        {
            "number": "2.",
            "title": "Payment in full",
            "text": "The Client who elects to pay the full premium by cash, cheque, debit or credit card or bank transfer shall do so not later than 15 days from receipt of invoice."
        },
        {
            "number": "3.",
            "title": "Payment by instalments",
            "text": "Should the Client elect to pay premiums in instalments by direct debit, the Client agrees that it is at his or his sole responsibility to ensure that his or his bank account holds sufficient funds on premium payment date."
        },
        {
            "number": "3.1",
            "text": "Should the Client fail to pay any premium instalment on the due date by direct debit, Swan General Ltd reserves the right to immediately terminate the PPA Form and all outstanding premiums shall immediately become due and demandable and payable in cash only. No indulgence or grant of time by Swan General Ltd shall be deemed as a waiver of its rights."
        },
        {
            "number": "4.",
            "title": "Premium payment on policy renewal",
            "text": ""
        },
        {
            "number": "4.1",
            "text": "Upon renewal of its or his policy (ies), the Client agrees that the modalities and terms and conditions of this PPA Form shall continue to apply to any subsequent policy renewals unless:"
        },
        {
            "number": "4.1.1",
            "text": "Swan General Ltd decides, based on its assessment of the Client's compliance to the terms of this PPA Form over the expired insurance period, to amend the modalities of the said PPA Form; or"
        },
        {
            "number": "4.1.2",
            "text": "The Client informs Swan General Ltd in writing of his/its desire to bring changes to the modalities of the said PPA Form."
        },
        {
            "number": "4.2",
            "text": "At renewal, the Client may wish to terminate the PPA Form but to continue with its insurance. In this circumstance, the Client shall give written notice of this to Swan General Ltd together with a cheque or payment in cash, direct or bank transfer of the total premium within 15 days from the receipt of the invoice."
        },
        {
            "number": "5.",
            "title": "Cancellation or non-renewal of policy",
            "text": "Should the Client cancel or decide not to renew its or his policy (ies), the PPA Form shall be deemed to have expired and the Client shall promptly take all the necessary steps to instruct its or his bank to cancel any direct debit instructions."
        },
        {
            "number": "6.",
            "title": "Alteration",
            "text": "Should the Client wish to vary the manner in which premiums are to be paid, the Client shall inform Swan General Ltd in writing one month prior to the payment date of any premium."
        }
    ]
    
    # Draw terms and conditions with professional spacing
    for section in terms_sections:
        # Determine indentation and spacing based on section number
        dots_count = section["number"].count('.')
        
        if dots_count == 0:  # Main sections (1., 2., etc.)
            number_margin = margin
            text_margin = margin + 30
            section_spacing = 18  # Extra space after main sections
        elif dots_count == 1:  # Sub-sections (3.1, 4.1, etc.)
            number_margin = margin + 20
            text_margin = margin + 50
            section_spacing = 12
        else:  # Sub-sub-sections (4.1.1, 4.1.2, etc.)
            number_margin = margin + 40
            text_margin = margin + 70
            section_spacing = 10
        
        # Handle sections with titles
        if "title" in section and section["title"]:
            c.setFont("Cambria-Bold", 10)
            section_header = f"{section['number']} {section['title']}"
            c.drawString(number_margin, y_pos, section_header)
            y_pos -= 14
            
            # Section text (if any) - indented under the title
            if section["text"]:
                # Create paragraph style for subsection text
                subsection_style = ParagraphStyle(
                    'SubsectionJustified',
                    fontName='Cambria',
                    fontSize=10,
                    alignment=TA_JUSTIFY,
                    leftIndent=0,
                    rightIndent=0,
                    spaceAfter=4,
                    leading=12
                )
                
                para = Paragraph(section["text"], subsection_style)
                para.wrapOn(c, width - text_margin - margin, 100)
                para.drawOn(c, text_margin, y_pos - para.height)
                y_pos -= para.height + section_spacing
            else:
                y_pos -= section_spacing
                
        elif section["text"]:  # Sections with only number and text
            c.setFont("Cambria-Bold", 10)
            
            # Draw section number
            c.drawString(number_margin, y_pos, section["number"])
            
            # Calculate text position with proper spacing
            number_width = c.stringWidth(section["number"], "Cambria-Bold", 10)
            text_x = number_margin + number_width + 8
            
            # Create paragraph for the text content
            para_style = ParagraphStyle(
                'NumberedJustified',
                fontName='Cambria',
                fontSize=10,
                alignment=TA_JUSTIFY,
                leftIndent=0,
                rightIndent=0,
                spaceAfter=4,
                leading=12
            )
            
            para = Paragraph(section["text"], para_style)
            available_width = width - text_x - margin
            para.wrapOn(c, available_width, 100)
            
            # Align text with the baseline of the section number
            para.drawOn(c, text_x, y_pos - para.height + 10)
            y_pos -= para.height + section_spacing
        else:
            # Empty section (like section 4 with just title)
            y_pos -= 8
    
    # Signature section with proper spacing
    y_pos -= 30  # More space before signature section
    c.setFont("Cambria", 10)
    
    # Draw signature line
    signature_text = "Authorised Signature:"
    c.drawString(margin, y_pos, signature_text)
    
    # Draw signature line
    sig_line_start = margin + c.stringWidth(signature_text, "Cambria", 10) + 10
    sig_line_end = width - margin - 150  # Leave space for date
    c.line(sig_line_start, y_pos - 2, sig_line_end, y_pos - 2)
    
    # Date field (right side) with proper alignment
    date_text = "Date:"
    date_x = width - margin - 120
    c.drawString(date_x, y_pos, date_text)
    
    # Draw date line
    date_line_start = date_x + c.stringWidth(date_text, "Cambria", 10) + 10
    date_line_end = width - margin
    c.line(date_line_start, y_pos - 2, date_line_end, y_pos - 2)
    
    # Draw footer contact info
    draw_footer_contact(c)

def create_page2_client_form(c, data):
    """Create Page 2 - Automatic Renewal Premium Payment Agreement Form (Individual Client)"""
    y_pos = height - margin
    
    # SWAN Logo
    y_pos = draw_swan_logo(c, y_pos)
    
    # Title
    c.setFont("Cambria-Bold", 12)
    title_text = "AUTOMATIC RENEWAL PREMIUM PAYMENT AGREEMENT FORM (INDIVIDUAL CLIENT)"
    title_width = c.stringWidth(title_text, "Cambria-Bold", 12)
    c.drawString((width - title_width) / 2, y_pos, title_text)
    y_pos -= 30
    
    # Client Details Section
    c.setFont("Cambria-Bold", 10)
    c.drawString(margin, y_pos, "CLIENT DETAILS")
    y_pos -= 20
    
    # Set line width for table borders
    c.setLineWidth(1)
    
    # Client details table
    table_width = width - 2 * margin
    row_height = 25
    
    # Client Name row
    c.setFillColor(colors.white)
    c.rect(margin, y_pos - row_height, table_width * 0.2, row_height, fill=1, stroke=1)
    c.rect(margin + table_width * 0.2, y_pos - row_height, table_width * 0.8, row_height, fill=1, stroke=1)
    
    c.setFillColor(colors.black)
    c.setFont("Cambria-Bold", 9)
    c.drawString(margin + 5, y_pos - 15, "Client Name")
    c.setFont("Cambria", 9)
    c.drawString(margin + table_width * 0.2 + 5, y_pos - 15, data.get('name', ''))
    y_pos -= row_height
    
    # NIC Number row
    c.setFillColor(colors.white)
    c.rect(margin, y_pos - row_height, table_width * 0.2, row_height, fill=1, stroke=1)
    c.rect(margin + table_width * 0.2, y_pos - row_height, table_width * 0.8, row_height, fill=1, stroke=1)
    
    c.setFillColor(colors.black)
    c.setFont("Cambria-Bold", 9)
    c.drawString(margin + 5, y_pos - 15, "NIC Number")
    c.setFont("Cambria", 9)
    c.drawString(margin + table_width * 0.2 + 5, y_pos - 15, data.get('nic', ''))
    y_pos -= row_height
    
    # Address rows
    address_lines = [data.get('address1', ''), data.get('address2', ''), data.get('address3', '')]
    for i, addr_line in enumerate(address_lines):
        if addr_line.strip():
            c.setFillColor(colors.white)
            c.rect(margin, y_pos - row_height, table_width * 0.2, row_height, fill=1, stroke=1)
            c.rect(margin + table_width * 0.2, y_pos - row_height, table_width * 0.8, row_height, fill=1, stroke=1)
            
            c.setFillColor(colors.black)
            c.setFont("Cambria-Bold", 9)
            if i == 0:
                c.drawString(margin + 5, y_pos - 15, "Address")
            c.setFont("Cambria", 9)
            c.drawString(margin + table_width * 0.2 + 5, y_pos - 15, addr_line)
            y_pos -= row_height
    
    # Telephone and Mobile row
    c.setFillColor(colors.white)
    c.rect(margin, y_pos - row_height, table_width * 0.2, row_height, fill=1, stroke=1)
    c.rect(margin + table_width * 0.2, y_pos - row_height, table_width * 0.3, row_height, fill=1, stroke=1)
    c.rect(margin + table_width * 0.5, y_pos - row_height, table_width * 0.2, row_height, fill=1, stroke=1)
    c.rect(margin + table_width * 0.7, y_pos - row_height, table_width * 0.3, row_height, fill=1, stroke=1)
    
    c.setFillColor(colors.black)
    c.setFont("Cambria-Bold", 9)
    c.drawString(margin + 5, y_pos - 15, "Telephone Nos.")
    c.drawString(margin + table_width * 0.5 + 5, y_pos - 15, "Mobile")
    c.setFont("Cambria", 9)
    c.drawString(margin + table_width * 0.7 + 5, y_pos - 15, data.get('mobile_no', ''))
    y_pos -= row_height
    
    # Swan Client No. and Email row
    c.setFillColor(colors.white)
    c.rect(margin, y_pos - row_height, table_width * 0.2, row_height, fill=1, stroke=1)
    c.rect(margin + table_width * 0.2, y_pos - row_height, table_width * 0.3, row_height, fill=1, stroke=1)
    c.rect(margin + table_width * 0.5, y_pos - row_height, table_width * 0.2, row_height, fill=1, stroke=1)
    c.rect(margin + table_width * 0.7, y_pos - row_height, table_width * 0.3, row_height, fill=1, stroke=1)
    
    c.setFillColor(colors.black)
    c.setFont("Cambria-Bold", 9)
    c.drawString(margin + 5, y_pos - 15, "Swan Client No.")
    c.drawString(margin + table_width * 0.5 + 5, y_pos - 15, "E-mail Address")
    c.setFont("Cambria", 9)
    c.drawString(margin + table_width * 0.2 + 5, y_pos - 15, data.get('account_number', ''))
    c.drawString(margin + table_width * 0.7 + 5, y_pos - 15, data.get('email_id', ''))
    y_pos -= row_height
    
    # Policy Number row
    c.setFillColor(colors.white)
    c.rect(margin, y_pos - row_height, table_width * 0.2, row_height, fill=1, stroke=1)
    c.rect(margin + table_width * 0.2, y_pos - row_height, table_width * 0.8, row_height, fill=1, stroke=1)
    
    c.setFillColor(colors.black)
    c.setFont("Cambria-Bold", 9)
    c.drawString(margin + 5, y_pos - 15, "Policy Number")
    c.setFont("Cambria", 9)
    c.drawString(margin + table_width * 0.2 + 5, y_pos - 15, data.get('policy_no', ''))
    y_pos -= row_height + 20
    
    # Agreement text
    c.setFont("Cambria", 10)
    agreement_text = "It is agreed and understood that I/We hereby undertake to settle all premiums due under the above account relating to any Individual Lines insurance policies contracted with SWAN GENERAL LTD as follows:-"
    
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
    
    para = Paragraph(agreement_text, justified_style)
    para.wrapOn(c, width - 2 * margin, 100)
    para.drawOn(c, margin, y_pos - para.height)
    y_pos -= para.height + 20
    
    # Credit facility note
    c.setFillColor(colors.lightgrey)
    note_height = 20
    c.rect(margin, y_pos - note_height, width - 2 * margin, note_height, fill=1, stroke=1)
    c.setFillColor(colors.black)
    c.setFont("Cambria-Bold", 9)
    note_text = "Please note that there is no credit facility for transactions under Rs 5,000."
    note_width = c.stringWidth(note_text, "Cambria-Bold", 9)
    c.drawString((width - note_width) / 2, y_pos - 12, note_text)
    y_pos -= note_height + 15
    
    # Payment options table
    payment_table_headers = ["Mode of Payment", "Please Tick"]
    payment_options = [
        ("Alternative 1*", "Cash payment/Cheque/Cards/Bank Transfer not exceeding 15 days on receipt of invoice."),
        ("Alternative 2**", "Direct Debit (within 1 to 10 months from inception)"),
        ("Remarks/Other", "")
    ]
    
    # Payment table header
    col_widths = [150, 350]
    c.setFillColor(colors.lightgrey)
    x_pos = margin
    for i, header in enumerate(payment_table_headers):
        c.rect(x_pos, y_pos - 25, col_widths[i], 25, fill=1, stroke=1)
        c.setFillColor(colors.black)
        c.setFont("Cambria-Bold", 9)
        c.drawString(x_pos + 5, y_pos - 15, header)
        c.setFillColor(colors.lightgrey)
        x_pos += col_widths[i]
    
    y_pos -= 25
    
    # Payment options rows
    for option, description in payment_options:
        c.setFillColor(colors.white)
        c.rect(margin, y_pos - 25, col_widths[0], 25, fill=1, stroke=1)
        c.rect(margin + col_widths[0], y_pos - 25, col_widths[1], 25, fill=1, stroke=1)
        
        c.setFillColor(colors.black)
        c.setFont("Cambria-Bold", 9)
        c.drawString(margin + 5, y_pos - 15, option)
        c.setFont("Cambria", 8)
        c.drawString(margin + col_widths[0] + 5, y_pos - 15, description)
        y_pos -= 25
    
    y_pos -= 15
    
    # Bank details section
    c.setFont("Cambria", 9)
    c.drawString(margin, y_pos, "* Swan General Ltd bank details:")
    y_pos -= 15
    
    # Bank details table
    bank_headers = ["Mauritius Commercial Bank Ltd.", "Account No.", "0000247032513"]
    bank_col_widths = [200, 100, 200]
    
    c.setFillColor(colors.white)
    x_pos = margin
    for i, header in enumerate(bank_headers):
        c.rect(x_pos, y_pos - 20, bank_col_widths[i], 20, fill=1, stroke=1)
        c.setFillColor(colors.black)
        c.setFont("Cambria", 8)
        c.drawString(x_pos + 5, y_pos - 12, header)
        c.setFillColor(colors.white)
        x_pos += bank_col_widths[i]
    
    y_pos -= 35
    
    # Financial institutions table
    c.setFont("Cambria", 9)
    c.drawString(margin, y_pos, "** The Direct debit facility is presently available with the following Financial Institutions:")
    y_pos -= 20
    
    institutions = [
        "1. Bank One Ltd",
        "2. ABSA Bank (Mauritius) Ltd.",
        "3. HSBC Bank (Mauritius) Ltd",
        "4. The Mauritius Commercial Bank Ltd.",
        "5. State Bank Of Mauritius Ltd"
    ]
    
    # Institutions table
    inst_col_widths = [250, 100, 150]
    inst_headers = ["FINANCIAL INSTITUTIONS", "Please tick", "CLIENT BANK ACCOUNT NUMBER"]
    
    c.setFillColor(colors.lightgrey)
    x_pos = margin
    for i, header in enumerate(inst_headers):
        c.rect(x_pos, y_pos - 20, inst_col_widths[i], 20, fill=1, stroke=1)
        c.setFillColor(colors.black)
        c.setFont("Cambria-Bold", 8)
        c.drawString(x_pos + 5, y_pos - 12, header)
        c.setFillColor(colors.lightgrey)
        x_pos += inst_col_widths[i]
    
    y_pos -= 20
    
    # Institution rows
    for institution in institutions:
        c.setFillColor(colors.white)
        x_pos = margin
        for i in range(3):
            c.rect(x_pos, y_pos - 20, inst_col_widths[i], 20, fill=1, stroke=1)
            if i == 0:
                c.setFillColor(colors.black)
                c.setFont("Cambria", 8)
                c.drawString(x_pos + 5, y_pos - 12, institution)
                c.setFillColor(colors.white)
            x_pos += inst_col_widths[i]
        y_pos -= 20
    
    y_pos -= 15
    
    # Signature section
    c.setFont("Cambria", 10)
    c.drawString(margin, y_pos, "Authorised Signature: ________________________________")
    
    # Date field (right side)
    date_text = "Date: ________________"
    date_width = c.stringWidth(date_text, "Cambria", 10)
    c.drawString(width - margin - date_width, y_pos, date_text)
    y_pos -= 20
    
    # Important note
    c.setFont("Cambria-Bold", 9)
    note_text = "PLEASE READ & SIGN AT THE BACK OF THIS PPA FORM THAT YOU AGREE TO THE TERMS AND CONDITIONS."
    c.drawString(margin, y_pos, note_text)
    y_pos -= 15
    
    # Check if there's enough space for office section (need at least 120px for office section + footer)
    footer_space = 120  # Space needed for footer (80px) + office section (40px minimum)
    if y_pos > footer_space:
        # Office use section
        c.setFont("Cambria-Bold", 9)
        c.drawString(margin, y_pos, "FOR OFFICE USE ONLY")
        y_pos -= 12
        
        # Office use table - make it more compact
        office_headers = ["PREPARED BY:", "APPROVED BY:"]
        office_fields = ["SIGNATURE:", "DATE:"]
        
        office_col_width = (width - 2 * margin) / 2
        office_row_height = 18  # Reduced from 25 to 18
        office_total_height = office_row_height * 2.5  # Reduced total height
        
        # Ensure we don't overlap with footer
        if y_pos - office_total_height > 100:  # 100px minimum for footer
            c.setFillColor(colors.white)
            c.rect(margin, y_pos - office_total_height, office_col_width, office_total_height, fill=1, stroke=1)
            c.rect(margin + office_col_width, y_pos - office_total_height, office_col_width, office_total_height, fill=1, stroke=1)
            
            # Draw office use content
            c.setFillColor(colors.black)
            c.setFont("Cambria-Bold", 8)  # Smaller font
            c.drawString(margin + 3, y_pos - 12, office_headers[0])
            c.drawString(margin + office_col_width + 3, y_pos - 12, office_headers[1])
            
            # Draw signature and date fields
            c.setFont("Cambria", 7)  # Even smaller font for fields
            c.drawString(margin + 3, y_pos - 25, "SIGNATURE:")
            c.drawString(margin + office_col_width + 3, y_pos - 25, "SIGNATURE:")
            c.drawString(margin + 3, y_pos - 35, "DATE:")
            c.drawString(margin + office_col_width + 3, y_pos - 35, "DATE:")
            
            # Add REMARKS field if space allows
            if y_pos - office_total_height > 110:
                c.drawString(margin + 3, y_pos - office_total_height + 5, "REMARKS:")
    else:
        # If not enough space, just add a minimal office section
        c.setFont("Cambria-Bold", 8)
        c.drawString(margin, y_pos, "FOR OFFICE USE ONLY - PREPARED BY: _____________ APPROVED BY: _____________")
    
    # Draw footer contact info
    draw_footer_contact(c)

def create_payment_agreement_pdf():
    """Main function to create SWAN Payment Agreement PDFs from Excel data"""
    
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
                'nic': safe_get(row, 'NIC Number'),
                'mobile_no': safe_get(row, 'Mobile No'),
                'email_id': safe_get(row, 'Email ID')
            }
            
            # Generate PDF filename
            safe_name = clean_filename(policy_data['name'])
            safe_policy = clean_filename(policy_data['policy_no'])
            pdf_filename = os.path.join(output_dir, f"SWAN_Payment_Agreement_{safe_name}_{safe_policy}.pdf")
            
            print(f"📄 Creating Payment Agreement PDF: {os.path.basename(pdf_filename)}")
            
            # Create PDF with 2 pages
            c = canvas.Canvas(pdf_filename, pagesize=A4)
            
            # PAGE 1 - Client Form
            create_page2_client_form(c, policy_data)
            
            # PAGE 2 - Terms and Conditions
            c.showPage()
            create_page1_terms_conditions(c, policy_data)
            
            # Save the PDF
            c.save()
            
            successful_count += 1
            print(f"✅ Successfully generated Payment Agreement PDF for {policy_data['name']}")
            
        except Exception as e:
            print(f"❌ Error processing record {index+1}: {str(e)}")
            continue
    
    print(f"\n🎉 Processing completed!")
    print(f"📊 Successfully generated {successful_count} out of {len(df)} Payment Agreement PDFs")

def main():
    """Main entry point"""
    try:
        print("📄 SWAN Premium Payment Agreement Generator")
        print("=" * 50)
        
        # Setup fonts
        setup_fonts()
        
        # Generate PDFs
        create_payment_agreement_pdf()
        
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