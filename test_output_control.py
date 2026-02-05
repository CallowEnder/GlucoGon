#!/usr/bin/env python3
"""
Test script for output directory control functionality
"""

import os
import sys
import tempfile
import shutil

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from enhanced_reporter_with_output_control import EnhancedClinicalReporterWithOutputControl
import pandas as pd
from datetime import datetime, timedelta

def create_test_data():
    """Create sample glucose data for testing"""
    # Create sample data
    dates = pd.date_range(start='2025-01-01', end='2025-01-31', freq='6H')
    
    # Create glucose readings with some variation
    np.random.seed(42)  # For reproducible results
    glucose_values = np.random.normal(8.5, 2.5, len(dates))
    glucose_values = np.clip(glucose_values, 3.0, 20.0)  # Keep in reasonable range
    
    # Create dose data (0-3 doses per day)
    doses = np.random.choice([0, 1, 2, 3], len(dates))
    
    # Add some food/fasting notes
    notes = np.random.choice(['food', 'fast', None], len(dates), p=[0.3, 0.4, 0.3])
    
    df = pd.DataFrame({
        'DateTime': dates,
        'GlucoseA': glucose_values,
        'Dose': doses,
        'Note': notes
    })
    
    return df

def test_output_directory_control():
    """Test output directory control functionality"""
    print("🧪 Testing Output Directory Control Functionality")
    print("=" * 60)
    
    # Create test data
    print("Creating test data...")
    df = create_test_data()
    print(f"Created test data with {len(df)} readings")
    
    # Test 1: Default directory (current working directory)
    print("\n1️⃣ Testing default directory (current working directory)...")
    reporter = EnhancedClinicalReporterWithOutputControl()
    print(f"Default output directory: {reporter.get_output_directory()}")
    
    # Generate a report with default directory
    try:
        report_path = reporter.generate_enhanced_clinical_report(df)
        print(f"✅ Report generated successfully: {report_path}")
        if os.path.exists(report_path):
            print("✅ Report file exists and is accessible")
            os.remove(report_path)  # Clean up
            print("✅ Cleaned up test file")
        else:
            print("❌ Report file not found")
    except Exception as e:
        print(f"❌ Error generating report: {e}")
    
    # Test 2: Custom directory (temp directory)
    print("\n2️⃣ Testing custom directory (temp directory)...")
    with tempfile.TemporaryDirectory() as temp_dir:
        print(f"Temp directory: {temp_dir}")
        
        # Set custom directory
        if reporter.set_output_directory(temp_dir):
            print(f"✅ Output directory set to: {reporter.get_output_directory()}")
            
            # Generate report in custom directory
            try:
                report_path = reporter.generate_enhanced_clinical_report(df)
                print(f"✅ Report generated successfully: {report_path}")
                if os.path.exists(report_path):
                    print("✅ Report file exists in custom directory")
                    # Don't clean up temp files - they'll be auto-cleaned
                else:
                    print("❌ Report file not found in custom directory")
            except Exception as e:
                print(f"❌ Error generating report in custom directory: {e}")
        else:
            print("❌ Failed to set custom directory")
    
    # Test 3: Relative path directory
    print("\n3️⃣ Testing relative path directory...")
    test_dir = "test_output_reports"
    try:
        if reporter.set_output_directory(test_dir):
            print(f"✅ Relative path directory set: {reporter.get_output_directory()}")
            print(f"Full path: {os.path.abspath(reporter.get_output_directory())}")
            
            # Generate report
            report_path = reporter.generate_enhanced_clinical_report(df)
            print(f"✅ Report generated: {report_path}")
            
            # Clean up
            if os.path.exists(test_dir):
                shutil.rmtree(test_dir)
                print("✅ Cleaned up test directory")
        else:
            print("❌ Failed to set relative path directory")
    except Exception as e:
        print(f"❌ Error with relative path: {e}")
    
    # Test 4: Invalid directory
    print("\n4️⃣ Testing invalid directory...")
    invalid_dir = "/invalid/path/that/does/not/exist"
    result = reporter.set_output_directory(invalid_dir)
    if not result:
        print("✅ Correctly rejected invalid directory")
    else:
        print("❌ Should have rejected invalid directory")
    
    # Test 5: Individual graph export with custom directory
    print("\n5️⃣ Testing individual graph export with custom directory...")
    with tempfile.TemporaryDirectory() as temp_dir:
        reporter.set_output_directory(temp_dir)
        
        try:
            reporter._export_individual_graphs(df)
            print("✅ Individual graphs exported successfully")
            
            # Check if files were created
            files = os.listdir(temp_dir)
            png_files = [f for f in files if f.endswith('.png')]
            print(f"✅ Found {len(png_files)} PNG files in output directory:")
            for file in png_files:
                print(f"  - {file}")
                
        except Exception as e:
            print(f"❌ Error exporting individual graphs: {e}")
    
    print("\n" + "=" * 60)
    print("✅ Output directory control testing completed!")

if __name__ == "__main__":
    import numpy as np
    test_output_directory_control()