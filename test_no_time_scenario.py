#!/usr/bin/env python3
"""
Test validation with CSV files that have no time data (just dates)
This simulates the user's "Glucose Date _NOTIME_Rose.csv" scenario
"""

import pandas as pd
import tempfile
import os
from validator import GlucoseDataValidator

def test_no_time_scenario():
    """Test validation with date-only data (no time component)"""
    
    print("🧪 Testing No-Time Scenario (Date-Only CSV)")
    print("=" * 60)
    
    # Create test scenarios based on filename "Glucose Date _NOTIME_Rose.csv"
    test_scenarios = [
        {
            "name": "no_time_basic.csv",
            "description": "Basic: Date and Glucose only",
            "data": {
                'Date': ['2024-01-01', '2024-01-02', '2024-01-03'],
                'Glucose': [120, 140, 110]
            }
        },
        {
            "name": "no_time_with_dose.csv", 
            "description": "Date, Glucose, and Dose",
            "data": {
                'Date': ['2024-01-01', '2024-01-02', '2024-01-03'],
                'Glucose': [120, 140, 110],
                'Dose': [10, 0, 15]
            }
        },
        {
            "name": "no_time_complete.csv",
            "description": "Date, Glucose, Dose, and Notes",
            "data": {
                'Date': ['2024-01-01', '2024-01-02', '2024-01-03'],
                'Glucose': [120, 140, 110],
                'Dose': [10, 0, 15],
                'Note': ['fasting', 'food lunch', 'food dinner']
            }
        },
        {
            "name": "no_time_minimal.csv",
            "description": "Minimal: Just 2 readings",
            "data": {
                'Date': ['2024-01-01', '2024-01-02'],
                'Glucose': [120, 140]
            }
        }
    ]
    
    validator = GlucoseDataValidator()
    
    # Create test files directory
    test_dir = "test_no_time_files"
    os.makedirs(test_dir, exist_ok=True)
    
    results = []
    
    for scenario in test_scenarios:
        print(f"\n📊 {scenario['name']}")
        print(f"   {scenario['description']}")
        print("-" * 40)
        
        try:
            # Create DataFrame
            df = pd.DataFrame(scenario['data'])
            print(f"   Data shape: {df.shape}")
            print(f"   Columns: {list(df.columns)}")
            print("   Sample data:")
            print(df.head(3).to_string())
            
            # Save as CSV
            file_path = os.path.join(test_dir, scenario['name'])
            df.to_csv(file_path, index=False)
            print(f"\n   💾 Saved to: {file_path}")
            
            # Test validation
            print(f"\n   🔍 Testing validation...")
            try:
                validated_df = validator.validate_file(file_path)
                
                if validated_df is not None:
                    print(f"   ✅ Validation PASSED!")
                    print(f"   Final shape: {validated_df.shape}")
                    
                    # Get detailed summary
                    summary = validator.get_validation_summary()
                    
                    if summary['errors']:
                        print(f"   ❌ Errors:")
                        for error in summary['errors']:
                            print(f"      - {error}")
                    
                    if summary['warnings']:
                        print(f"   ⚠️  Warnings:")
                        for warning in summary['warnings']:
                            print(f"      - {warning}")
                    
                    if summary['info']:
                        print(f"   ℹ️  Info:")
                        for info in summary['info']:
                            print(f"      - {info}")
                    
                    if summary['statistics']:
                        print(f"   📈 Statistics:")
                        for key, value in summary['statistics'].items():
                            print(f"      - {key}: {value}")
                    
                    results.append({
                        'file': scenario['name'],
                        'status': 'PASSED',
                        'rows': len(validated_df),
                        'errors': len(summary['errors']),
                        'warnings': len(summary['warnings'])
                    })
                    
                else:
                    print(f"   ❌ Validation FAILED!")
                    
                    # Get error details
                    summary = validator.get_validation_summary()
                    if summary['errors']:
                        print(f"   Errors:")
                        for error in summary['errors']:
                            print(f"      - {error}")
                    
                    results.append({
                        'file': scenario['name'],
                        'status': 'FAILED',
                        'rows': 0,
                        'errors': len(summary['errors']),
                        'warnings': len(summary['warnings'])
                    })
                    
            except Exception as e:
                print(f"   ❌ Validation exception: {e}")
                results.append({
                    'file': scenario['name'],
                    'status': 'EXCEPTION',
                    'rows': 0,
                    'errors': 1,
                    'warnings': 0
                })
            
        except Exception as e:
            print(f"   ❌ Test setup failed: {e}")
            results.append({
                'file': scenario['name'],
                'status': 'SETUP_FAILED',
                'rows': 0,
                'errors': 1,
                'warnings': 0
            })
    
    # Summary
    print("\n" + "=" * 60)
    print("📋 NO-TIME VALIDATION SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for r in results if r['status'] == 'PASSED')
    failed = sum(1 for r in results if r['status'] in ['FAILED', 'EXCEPTION', 'SETUP_FAILED'])
    
    print(f"Total tests: {len(results)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    for result in results:
        status_symbol = "✅" if result['status'] == 'PASSED' else "❌"
        print(f"{status_symbol} {result['file']}: {result['status']}")
        if result['status'] == 'PASSED':
            print(f"   Rows: {result['rows']}, Errors: {result['errors']}, Warnings: {result['warnings']}")
    
    print(f"\n💡 KEY FINDINGS:")
    print("1. Date-only CSVs should validate with column mapping")
    print("2. 'Date' column should map to 'DateTime' automatically")
    print("3. Time-dependent graphs will be limited but basic graphs should work")
    print("4. Graphs requiring time patterns won't be available")
    print(f"5. Test files created in: {test_dir}/")
    
    return test_dir

if __name__ == "__main__":
    test_dir = test_no_time_scenario()
    print(f"\n🎯 Next step: Load these test files into the GUI!")
    print(f"   Files location: {test_dir}/")