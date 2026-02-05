#!/usr/bin/env python3
"""
Test script for the Glucose Monitoring Application
Tests the core functionality without launching the GUI
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from validator import GlucoseDataValidator
from analyzer import GlucoseDataAnalyzer
from reporter import ClinicalReporter

def test_application():
    """Test the complete application workflow"""
    print("Testing Glucose Monitoring Application...")
    print("=" * 50)
    
    # Test with sample data
    test_data_path = "Glucose Date _Rose2.csv"
    
    if not os.path.exists(test_data_path):
        print(f"Test data file '{test_data_path}' not found in current directory.")
        print("Please ensure the test CSV file is available.")
        return
    
    try:
        # Step 1: Validate data
        print("1. Testing Data Validation...")
        validator = GlucoseDataValidator()
        df = validator.validate_file(test_data_path)
        
        if df is not None:
            print("✅ Data validation successful!")
            
            # Print validation summary
            summary = validator.get_validation_summary()
            print(f"   - Validation Status: {'✅ Valid' if summary['is_valid'] else '❌ Invalid'}")
            print(f"   - Errors: {summary['error_count']}")
            print(f"   - Warnings: {summary['warning_count']}")
            print(f"   - Info: {summary['info_count']}")
            
            # Step 2: Test analysis
            print("\n2. Testing Data Analysis...")
            analyzer = GlucoseDataAnalyzer()
            
            # Quick analysis
            print("   Running Quick Analysis...")
            quick_results = analyzer.quick_analysis(df)
            print("   ✅ Quick analysis completed")
            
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
            
            # Step 4: Display key results
            print("\n4. Key Analysis Results:")
            print("-" * 30)
            
            # Display dose statistics
            if 'dose_statistics' in quick_results:
                print("Dose Statistics:")
                for dose, stats in quick_results['dose_statistics'].items():
                    print(f"  {dose}: Mean={stats['Mean']:.1f}, Count={stats['Count']}")
            
            # Display spike analysis
            if 'spike_analysis' in spike_results and 'overall' in spike_results['spike_analysis']:
                overall_spikes = spike_results['spike_analysis']['overall']
                print(f"\nSpike Analysis:")
                print(f"  Average spike magnitude: {overall_spikes.get('avg_spike_magnitude', 0):.1f} mmol/L")
                print(f"  Spikes >4 mmol/L: {overall_spikes.get('spikes_over_4mmol', 0)}")
                print(f"  Average recovery time: {overall_spikes.get('avg_recovery_time_hours', 0):.1f} hours")
            
            # Display clinical KPIs
            clinical_kpis = analyzer._calculate_clinical_kpis(df)
            print(f"\nClinical KPIs:")
            print(f"  Time in Range (4-10 mmol/L): {clinical_kpis['time_in_range_4_10_mmol']:.1f}%")
            print(f"  Hypoglycemia Rate: {clinical_kpis['hypoglycemia_rate_percent']:.1f}%")
            print(f"  Hyperglycemia Rate: {clinical_kpis['hyperglycemia_rate_percent']:.1f}%")
            print(f"  Average Glucose: {clinical_kpis['average_glucose_mmol']:.1f} mmol/L")
            
            print("\n" + "=" * 50)
            print("✅ All tests completed successfully!")
            print("The application is ready for use.")
            print("Run 'python main.py' to launch the GUI.")
            
        else:
            print("❌ Data validation failed!")
            validator.print_validation_report()
            
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_application()