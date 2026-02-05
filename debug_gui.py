#!/usr/bin/env python3
"""
Debug script to test GUI functionality without launching the full interface
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from validator import GlucoseDataValidator
from analyzer import GlucoseDataAnalyzer
from reporter import ClinicalReporter

def test_core_functionality():
    """Test the core functionality that the GUI depends on"""
    print("🧪 Testing Core Functionality...")
    print("=" * 50)
    
    # Test data path
    test_data_path = "Glucose Date _Rose2.csv"
    
    if not os.path.exists(test_data_path):
        print(f"❌ Test data file '{test_data_path}' not found")
        return False
    
    try:
        # Step 1: Test data validation
        print("1. Testing Data Validation...")
        validator = GlucoseDataValidator()
        df = validator.validate_file(test_data_path)
        
        if df is not None:
            print("✅ Data validation successful!")
            
            # Get validation summary
            summary = validator.get_validation_summary()
            print(f"   - Validation Status: {'✅ Valid' if summary['is_valid'] else '❌ Invalid'}")
            print(f"   - Errors: {summary['error_count']}")
            print(f"   - Warnings: {summary['warning_count']}")
            print(f"   - Info: {summary['info_count']}")
            print(f"   - Total rows: {len(df)}")
            
            # Step 2: Test analysis
            print("\n2. Testing Data Analysis...")
            analyzer = GlucoseDataAnalyzer()
            
            # Quick analysis
            print("   Running Quick Analysis...")
            quick_results = analyzer.quick_analysis(df)
            print("   ✅ Quick analysis completed")
            
            # Check if we have dose statistics
            if 'dose_statistics' in quick_results:
                print("   Dose Statistics Available:")
                for dose, stats in quick_results['dose_statistics'].items():
                    if isinstance(stats, dict) and 'Mean' in stats:
                        print(f"     - {dose}: Mean={stats['Mean']:.1f}, Count={stats['Count']}")
            
            # Spike analysis
            print("   Running Spike Analysis...")
            spike_results = analyzer.create_spike_analysis(df)
            print("   ✅ Spike analysis completed")
            
            # Step 3: Test report generation
            print("\n3. Testing Report Generation...")
            reporter = ClinicalReporter()
            
            # Generate clinical report
            print("   Generating Clinical Report...")
            report_path = reporter.generate_clinical_report(df)
            print(f"   ✅ Clinical report generated: {report_path}")
            
            # Step 4: Test clinical KPIs
            print("\n4. Testing Clinical KPIs...")
            clinical_kpis = analyzer._calculate_clinical_kpis(df)
            print(f"   ✅ Clinical KPIs calculated:")
            print(f"     - Time in Range (4-10 mmol/L): {clinical_kpis['time_in_range_4_10_mmol']:.1f}%")
            print(f"     - Average Glucose: {clinical_kpis['average_glucose_mmol']:.1f} mmol/L")
            print(f"     - Best Performing Dose: {clinical_kpis['best_performing_dose']}")
            
            print("\n" + "=" * 50)
            print("✅ ALL CORE FUNCTIONALITY TESTS PASSED!")
            print("The application core is working correctly.")
            print("\n🎯 GUI should work with these functions:")
            print("   - File loading and validation")
            print("   - Quick analysis with dose statistics")
            print("   - Spike analysis with food vs fasting")
            print("   - Clinical report generation")
            print("   - Export functionality")
            
            return True
            
        else:
            print("❌ Data validation failed!")
            validator.print_validation_report()
            return False
            
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_gui_components():
    """Test GUI-specific components"""
    print("\n🖥️  Testing GUI Components...")
    print("=" * 50)
    
    try:
        # Test tkinter availability
        import tkinter as tk
        from tkinter import ttk, filedialog, messagebox
        
        print("✅ tkinter modules imported successfully")
        
        # Test matplotlib backend
        import matplotlib
        matplotlib.use('TkAgg')  # Use TkAgg backend for GUI
        import matplotlib.pyplot as plt
        
        print("✅ matplotlib with TkAgg backend configured")
        
        # Test if we can create a simple window (without showing it)
        root = tk.Tk()
        root.withdraw()  # Hide the window
        
        # Test progress bar creation
        progress_var = tk.DoubleVar()
        print("✅ Progress bar variable created")
        
        # Test status variable
        status_var = tk.StringVar()
        status_var.set("Test status")
        print("✅ Status variable created")
        
        root.destroy()
        
        print("✅ GUI components test passed!")
        return True
        
    except Exception as e:
        print(f"❌ GUI components test failed: {str(e)}")
        return False

if __name__ == "__main__":
    print("🔍 Debugging Glucose Monitoring Application")
    print("=" * 60)
    
    # Test core functionality
    core_test_passed = test_core_functionality()
    
    # Test GUI components
    gui_test_passed = test_gui_components()
    
    print("\n" + "=" * 60)
    print("🔍 DEBUG SUMMARY")
    print("=" * 60)
    
    if core_test_passed and gui_test_passed:
        print("✅ ALL TESTS PASSED - Application should work correctly!")
        print("\n💡 If GUI still has issues, try:")
        print("   1. Run: python main.py from the GlucoseMonitoringApp directory")
        print("   2. Check if any error messages appear in the console")
        print("   3. Try selecting a CSV file and click 'Load & Validate'")
        print("   4. The progress bar should animate and buttons should enable")
    else:
        print("❌ Some tests failed - please check the error messages above")
        
    print("\n🚀 Ready to test the full GUI? Run: python main.py")