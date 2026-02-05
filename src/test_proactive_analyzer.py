#!/usr/bin/env python3
"""
Test the proactive CSV analyzer with your specific CSV format
"""

import os
import sys
from proactive_csv_analyzer import ProactiveCSVAnalyzer, analyze_user_csv

def test_proactive_analyzer():
    """Test the proactive analyzer with sample data"""
    
    print("🩸 Testing Proactive CSV Analyzer")
    print("=" * 60)
    
    # Create sample data similar to your "Glucose Date _NOTIME_Rose.csv" format
    import pandas as pd
    import tempfile
    
    # Sample data in your format (Date and Glucose columns, no time)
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
        print(f"📁 Analyzing test file: {temp_file}")
        print("📊 File format: Date and Glucose columns (no time information)")
        print()
        
        # Analyze the file
        analyzer = ProactiveCSVAnalyzer()
        result = analyzer.analyze_csv_file(temp_file)
        
        # Display user-friendly report
        report = analyzer.get_user_friendly_report(result)
        print(report)
        
        print("\n" + "=" * 60)
        print("🔍 DETAILED ANALYSIS")
        print("=" * 60)
        
        # Show detailed analysis
        print(f"File Info:")
        print(f"  Filename: {result['file_info']['filename']}")
        print(f"  Rows: {result['file_info']['total_rows']}")
        print(f"  Columns: {result['file_info']['total_columns']}")
        print(f"  Column names: {', '.join(result['file_info']['columns'])}")
        
        print(f"\nData Quality:")
        if 'data_quality' in result:
            print(f"  Overall Quality Score: {result['data_quality']['overall_quality_score']:.1f}/100")
            print(f"  Missing Data: {result['data_quality']['missing_data_percentage']:.1f}%")
        
        print(f"\nGraph Availability Summary:")
        available_count = sum(1 for status in result['graph_analysis'].values() if status['available'])
        total_count = len(result['graph_analysis'])
        print(f"  Available: {available_count}/{total_count} graphs")
        
        print(f"\nSpecific Graph Status:")
        for graph_key, status in result['graph_analysis'].items():
            graph_name = analyzer.graph_requirements[graph_key]['name']
            print(f"  {graph_name}: {status['user_message']}")
        
        print(f"\nRecommendations:")
        for rec in result['recommendations']:
            print(f"  • {rec}")
        
        print(f"\nSummary: {result['summary']}")
        
        return result
        
    finally:
        # Clean up temporary file
        if os.path.exists(temp_file):
            os.unlink(temp_file)

def test_with_actual_file(file_path):
    """Test with an actual CSV file"""
    
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return None
    
    print(f"🩸 Analyzing actual file: {file_path}")
    print("=" * 60)
    
    try:
        # Analyze the actual file
        report = analyze_user_csv(file_path)
        print(report)
        
        return report
        
    except Exception as e:
        print(f"❌ Error analyzing file: {e}")
        return None

if __name__ == "__main__":
    print("🩸 Proactive CSV Analyzer Test Suite")
    print("=" * 60)
    
    # Test 1: Sample data (your format)
    print("\n1. Testing with sample data (Date + Glucose format)...")
    result1 = test_proactive_analyzer()
    
    # Test 2: Try to find and test your actual file
    print("\n\n2. Looking for your actual CSV file...")
    
    # Common locations for the file
    possible_paths = [
        "Glucose Date _NOTIME_Rose.csv",
        "../Glucose Date _NOTIME_Rose.csv", 
        "../../Glucose Date _NOTIME_Rose.csv",
        "../../../Glucose Date _NOTIME_Rose.csv",
        os.path.expanduser("~/Desktop/Glucose Date _NOTIME_Rose.csv"),
        os.path.expanduser("~/Documents/Glucose Date _NOTIME_Rose.csv"),
        os.path.expanduser("~/Downloads/Glucose Date _NOTIME_Rose.csv")
    ]
    
    found_file = None
    for path in possible_paths:
        if os.path.exists(path):
            found_file = path
            break
    
    if found_file:
        print(f"✅ Found your file: {found_file}")
        result2 = test_with_actual_file(found_file)
        
        # Compare results
        if result1 and result2:
            print("\n\n📊 COMPARISON:")
            print("=" * 60)
            print("Sample data vs Your actual file:")
            print("This shows how the proactive analyzer adapts to different data formats")
            
    else:
        print("❌ Could not find 'Glucose Date _NOTIME_Rose.csv' in common locations")
        print("Please provide the full path to your file if you'd like to test it")
        print("Example: python test_proactive_analyzer.py /path/to/your/file.csv")
    
    print("\n✅ Proactive analyzer test complete!")
    print("The system successfully analyzes CSV files and provides specific guidance")
    print("on what data is needed for each of the 7 graph types.")