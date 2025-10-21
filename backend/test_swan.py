#!/usr/bin/env python3

print("🚀 Test script starting...")

import os
import sys
from datetime import datetime, timedelta
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

print("✅ Imports successful")

# Test font registration
cambria_regular_path = os.path.join(os.path.dirname(__file__), 'fonts', 'cambria.ttf')
cambria_bold_path = os.path.join(os.path.dirname(__file__), 'fonts', 'cambriab.ttf')

print(f"📁 Font paths:")
print(f"   Regular: {cambria_regular_path} - Exists: {os.path.isfile(cambria_regular_path)}")
print(f"   Bold: {cambria_bold_path} - Exists: {os.path.isfile(cambria_bold_path)}")

try:
    pdfmetrics.registerFont(TTFont('Cambria', cambria_regular_path))
    pdfmetrics.registerFont(TTFont('Cambria-Bold', cambria_bold_path))
    print("✅ Fonts registered successfully")
except Exception as e:
    print(f"❌ Font registration failed: {str(e)}")
    sys.exit(1)

print("🎉 Test completed successfully!")