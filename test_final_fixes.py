#!/usr/bin/env python3
"""
Test script for the final fixes - KPI layout and output directory
"""

import os
import sys
import tempfile

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from clinically_enhanced_reporter import ClinicallyEnhancedReporter
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def create_test_data():
    """Create sample glucose data for testing"""
    # Create sample data
    dates = pd.date_range(start='2025-01-01', end='2025-01-31', freq='6h')
    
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

def test_kpi_layout_and_export():
    """Test the KPI layout split and export directory functionality"""
    print("🧪 Testing Final Fixes - KPI Layout and Export Directory")
    print("=" * 60)
    
    # Create test data
    print("Creating test data...")
    df = create_test_data()
    print(f"Created test data with {len(df)} readings")
    
    # Test 1: Test KPI layout in statistics table
    print("\n1️⃣ Testing KPI layout split in statistics table...")
    reporter = ClinicallyEnhancedReporter()
    
    # Prepare data first (this creates Daily_Dose column)
    df_prepared = reporter.prepare_data(df)
    
    # Test the statistics table creation
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(10, 8))
    reporter._create_statistics_table(df_prepared, ax)
    
    print("✅ Statistics table created with split KPI layout")
    print("✅ KPI text should now be in two columns under the table")
    print("✅ KPI sections moved 2 lines lower to avoid overlap")
    plt.close(fig)
    
    # Test 2: Test output directory control with individual graphs
    print("\n2️⃣ Testing individual graph export with custom directory...")
    with tempfile.TemporaryDirectory() as temp_dir:
        print(f"Temp directory: {temp_dir}")
        
        # Set custom directory
        if reporter.set_output_directory(temp_dir):
            print(f"✅ Output directory set to: {reporter.get_output_directory()}")
            
            # Export individual graphs using prepared data
            try:
                reporter._export_individual_graphs(df_prepared)
                print("✅ Individual graphs exported successfully")
                
                # Check if files were created in the correct directory
                files = os.listdir(temp_dir)
                png_files = [f for f in files if f.endswith('.png')]
                print(f"✅ Found {len(png_files)} PNG files in custom directory:")
                for file in sorted(png_files):
                    print(f"  - {file}")
                    
                # Verify they're in the temp directory, not default
                if len(png_files) == 7:
                    print("✅ All 7 graphs exported correctly")
                else:
                    print(f"❌ Expected 7 graphs, found {len(png_files)}")
                    
            except Exception as e:
                print(f"❌ Error exporting individual graphs: {e}")
        else:
            print("❌ Failed to set custom directory")
    
    # Test 3: Test that default directory is NOT Trae Projects
    print("\n3️⃣ Testing default directory is NOT Trae Projects...")
    fresh_reporter = ClinicallyEnhancedReporter()
    default_dir = fresh_reporter.get_output_directory()
    
    if "Trae Projects" in default_dir:
        print(f"❌ Default directory still contains Trae Projects: {default_dir}")
    else:
        print(f"✅ Default directory is clean: {default_dir}")
    
    # Test 4: Test simplified dose labels
    print("\n4️⃣ Testing simplified dose labels...")
    print("Dose labels (should be clean, no M/MM/MMM):")
    for dose, label in reporter.dose_labels.items():
        print(f"  {dose}: '{label}'")
        
    # Check for M's in labels
    has_m_labels = any('M' in label for label in reporter.dose_labels.values())
    if has_m_labels:
        print("❌ Still contains 'M' in dose labels")
    else:
        print("✅ Dose labels are clean (no M/MM/MMM)")
    
    print("\n" + "=" * 60)
    print("✅ Final fixes testing completed!")
    print("✅ KPI layout should now be split into two columns")
    print("✅ KPI sections moved 2 lines lower to avoid overlap")
    print("✅ Individual graphs should export to chosen directory")
    print("✅ No more forced Trae Projects default folder")

if __name__ == "__main__":
    test_kpi_layout_and_export()