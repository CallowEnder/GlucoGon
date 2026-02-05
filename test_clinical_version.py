#!/usr/bin/env python3
"""
Test script for the clinically enhanced version
"""

import os
import sys
import tempfile
import shutil

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from clinically_enhanced_reporter import ClinicallyEnhancedReporter
import pandas as pd
import numpy as np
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

def test_clinical_version():
    """Test the clinical version with simplified labels"""
    print("🧪 Testing Clinical Version with Simplified Labels")
    print("=" * 60)
    
    # Create test data
    print("Creating test data...")
    df = create_test_data()
    print(f"Created test data with {len(df)} readings")
    
    # Test 1: Test simplified dose labels
    print("\n1️⃣ Testing simplified dose labels...")
    reporter = ClinicallyEnhancedReporter()
    
    print("Dose labels:")
    for dose, label in reporter.dose_labels.items():
        print(f"  {dose}: {label}")
    
    # Test 2: Test output directory control
    print("\n2️⃣ Testing output directory control...")
    with tempfile.TemporaryDirectory() as temp_dir:
        print(f"Temp directory: {temp_dir}")
        
        # Set custom directory
        if reporter.set_output_directory(temp_dir):
            print(f"✅ Output directory set to: {reporter.get_output_directory()}")
            
            # Generate report in custom directory
            try:
                report_path = reporter.generate_clinical_report(df)
                print(f"✅ Clinical report generated: {report_path}")
                
                # Check if file exists
                if os.path.exists(report_path):
                    print("✅ Report file exists in custom directory")
                    file_size = os.path.getsize(report_path)
                    print(f"✅ Report file size: {file_size} bytes")
                else:
                    print("❌ Report file not found in custom directory")
                    
            except Exception as e:
                print(f"❌ Error generating report in custom directory: {e}")
        else:
            print("❌ Failed to set custom directory")
    
    # Test 3: Test individual graph export
    print("\n3️⃣ Testing individual graph export...")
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
    
    # Test 4: Test simplified table structure
    print("\n4️⃣ Testing simplified table structure...")
    
    # Prepare data
    df_prepared = reporter.prepare_data(df)
    
    # Check dose distribution
    dose_counts = df_prepared['Daily_Dose'].value_counts().sort_index()
    print("Dose distribution:")
    for dose, count in dose_counts.items():
        label = reporter.dose_labels[dose]
        print(f"  {dose} ({label}): {count} readings")
    
    print("\n" + "=" * 60)
    print("✅ Clinical version testing completed!")

if __name__ == "__main__":
    test_clinical_version()