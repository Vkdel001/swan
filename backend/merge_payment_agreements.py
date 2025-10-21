#!/usr/bin/env python3
"""
Payment Agreement PDFs Merger
Merges all SWAN payment agreement PDFs into a single file
"""

import os
import sys
import glob
from datetime import datetime

try:
    # Try newer pypdf first
    from pypdf import PdfWriter, PdfReader
    print("Using pypdf library")
except ImportError:
    try:
        # Try modern PyPDF2 (3.0.0+) with correct imports
        from PyPDF2 import PdfWriter, PdfReader
        print("Using PyPDF2 library")
    except ImportError:
        try:
            # Fall back to PyPDF4
            from PyPDF4 import PdfFileWriter as PdfWriter, PdfFileReader as PdfReader
            print("Using PyPDF4 library")
        except ImportError:
            # Last resort - old PyPDF2 (should not reach here)
            from PyPDF2 import PdfFileWriter as PdfWriter, PdfFileReader as PdfReader
            print("Using old PyPDF2 library")

def merge_payment_agreement_pdfs():
    """Merge all payment agreement PDFs into a single file"""
    
    print("🔄 Starting Payment Agreement PDF merge process...")
    
    # Define directories
    input_folder = "output_motor"
    output_folder = "merged_motor_policies"
    
    # Create output directory if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"📁 Created output directory: {output_folder}")
    
    # Find all payment agreement PDF files
    pattern = os.path.join(input_folder, "*Payment_Agreement*.pdf")
    pdf_files = glob.glob(pattern)
    
    if not pdf_files:
        print("❌ No payment agreement PDF files found in output_motor directory")
        return False
    
    # Sort files for consistent ordering
    pdf_files.sort()
    
    print(f"📊 Found {len(pdf_files)} payment agreement PDF files to merge")
    
    # Create PDF writer object
    pdf_writer = PdfWriter()
    
    try:
        # Add each PDF to the writer
        for i, pdf_file in enumerate(pdf_files):
            try:
                print(f"📄 Adding file {i+1}/{len(pdf_files)}: {os.path.basename(pdf_file)}")
                
                with open(pdf_file, 'rb') as file:
                    pdf_reader = PdfReader(file)
                    
                    # Add all pages from this PDF
                    for page_num in range(len(pdf_reader.pages)):
                        page = pdf_reader.pages[page_num]
                        pdf_writer.add_page(page)
                        
            except Exception as e:
                print(f"⚠️ Warning: Could not add {pdf_file}: {str(e)}")
                continue
        
        # Generate output filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"SWAN_Payment_Agreements_Merged_{timestamp}.pdf"
        output_path = os.path.join(output_folder, output_filename)
        
        # Write merged PDF
        print(f"💾 Writing merged PDF: {output_filename}")
        with open(output_path, 'wb') as output_file:
            pdf_writer.write(output_file)
        
        print(f"✅ Successfully merged {len(pdf_files)} payment agreement PDFs")
        print(f"📁 Output file: {output_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during merge process: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main entry point"""
    try:
        print("📄 SWAN Payment Agreement PDF Merger")
        print("=" * 50)
        
        # Check current working directory
        print(f"📁 Current working directory: {os.getcwd()}")
        
        # Check if required directories exist
        if not os.path.exists("output_motor"):
            print("❌ Error: output_motor directory not found!")
            print("   Make sure you're running this script from the correct directory.")
            return 1
        
        success = merge_payment_agreement_pdfs()
        
        if success:
            print("\n✅ Payment agreement merge completed successfully!")
            return 0
        else:
            print("\n❌ Payment agreement merge failed!")
            return 1
            
    except Exception as e:
        print(f"\n❌ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)