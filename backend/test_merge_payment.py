#!/usr/bin/env python3
"""
Test script to check if payment agreement merge dependencies work
"""

import sys
import os

print("🔍 Testing payment agreement merge dependencies...")

# Test 1: Check if we can import PDF libraries
try:
    from pypdf import PdfWriter, PdfReader
    print("✅ pypdf library available")
    pdf_lib = "pypdf"
except ImportError:
    try:
        from PyPDF2 import PdfWriter, PdfReader
        print("✅ PyPDF2 library available")
        pdf_lib = "PyPDF2"
    except ImportError:
        try:
            from PyPDF4 import PdfFileWriter as PdfWriter, PdfFileReader as PdfReader
            print("✅ PyPDF4 library available")
            pdf_lib = "PyPDF4"
        except ImportError:
            try:
                from PyPDF2 import PdfFileWriter as PdfWriter, PdfFileReader as PdfReader
                print("✅ Old PyPDF2 library available")
                pdf_lib = "old PyPDF2"
            except ImportError:
                print("❌ No PDF library available! Please install: pip install PyPDF2")
                sys.exit(1)

# Test 2: Check if output_motor directory exists
output_dir = "output_motor"
if os.path.exists(output_dir):
    print(f"✅ {output_dir} directory exists")
    
    # Check for payment agreement files
    files = os.listdir(output_dir)
    payment_files = [f for f in files if 'Payment_Agreement' in f and f.endswith('.pdf')]
    
    if payment_files:
        print(f"✅ Found {len(payment_files)} payment agreement PDF files:")
        for f in payment_files[:3]:  # Show first 3
            print(f"   - {f}")
        if len(payment_files) > 3:
            print(f"   ... and {len(payment_files) - 3} more")
    else:
        print("⚠️ No payment agreement PDF files found")
        print("Available files:")
        for f in files[:5]:
            print(f"   - {f}")
else:
    print(f"❌ {output_dir} directory does not exist")

# Test 3: Check if merged directory exists or can be created
merged_dir = "merged_motor_policies"
if os.path.exists(merged_dir):
    print(f"✅ {merged_dir} directory exists")
else:
    try:
        os.makedirs(merged_dir)
        print(f"✅ Created {merged_dir} directory")
    except Exception as e:
        print(f"❌ Cannot create {merged_dir} directory: {e}")

print(f"\n🎯 Using PDF library: {pdf_lib}")
print("✅ All dependency checks completed!")