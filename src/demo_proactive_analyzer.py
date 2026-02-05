#!/usr/bin/env python3
"""
Simple demonstration of the proactive CSV analyzer
"""

import tempfile
import os
from proactive_csv_analyzer import ProactiveCSVAnalyzer

def main():
    print("🩸 Proactive CSV Analyzer Demo")
    print("=" * 60)
    
    # Create sample data similar to your "Glucose Date _NOTIME_Rose.csv" format
    sample_data = """Date,Glucose
2024-01-01,120
2024-01-02,135
2024-01-03,118
2024-01-04,142
2024-01-05,128
2024-01-06,155
2024-01-07,132
2024-01-08,145
2024-01-09,138
2024-01-10,125"""
    
    # Create temporary CSV file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write(sample_data)
        temp_file = f.name
    
    try:
        print(f"📁 Analyzing sample file: Date + Glucose (no time)")
        print("📊 This demonstrates what your CSV format can generate")
        print()
        
        # Analyze the file
        analyzer = ProactiveCSVAnalyzer()
        result = analyzer.analyze_csv_file(temp_file)
        
        # Display user-friendly report
        report = analyzer.get_user_friendly_report(result)
        print(report)
        
        print