#!/usr/bin/env python3
"""
Create test CSV files to simulate the user's minimal data scenario
"""

import pandas as pd
import tempfile
import os
from validator import GlucoseDataValidator

def create_test_csv_files():
    """Create test CSV files with different scenarios"""
    
    print("🧪 Creating Test CSV Files")
    print("=" * 50)
    
    test_scenarios = [
        {
            "name": "user_minimal_mixed_time.csv",
            "description": "User's scenario: mixed time formats",
            "data": {
                'DateTime': ['2024-01-01 08:00', '2024-01-01'],  # One with time, one without
                'GlucoseA': [120, 140],
                'Dose': [10, 0],
                'Note': ['fasting', 'food lunch']
            }
        },
        {
            "name": "user_minimal_consistent_time.csv",
            "description": "Fixed: consistent time format",
            "data": {
                'DateTime': ['2024-01-01 08:00', '2024-01-01 12:00'],  # Both with time
                'GlucoseA': [120, 140],
                'Dose': [10, 0],
                'Note': ['fasting', 'food lunch']
            }
        },
        {
            "name": "user_minimal_just_dates.csv",
            "description": "Alternative: just dates",
            "data": {
                'Date': ['2024-01-01', '2024-01-02'],  # Just dates
                'GlucoseA': [120, 140],
                'Dose': [10, 0],
                'Note': ['fasting', 'food lunch']
            }
        },
        {
            "name": "user_minimal_single_reading.csv",
            "description": "Minimal: single reading",
            "data": {
                'DateTime': ['2024-01-01 08:00'],
                'GlucoseA': [120],
                'Dose': [10],
                'Note': ['fasting']
            }
        },
        {
            "name": "user_minimal_just_required.csv",
            "description": "Minimal: just required columns",
            "data": {
                'DateTime': ['2024-01-01 08:00', '2024-01-01 12:00'],
                'GlucoseA': [120, 140]
            }
        }
    ]
    
    validator = GlucoseDataValidator()
    
    # Create test files directory
    test_dir = "test_csv_files"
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
            print(df.to_string())
            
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
    print("📋 VALIDATION SUMMARY")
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
    
    print(f"\n💡 RECOMMENDATIONS:")
    print("1. Use consistent datetime format (all entries need time or all just date)")
    print("2. Minimum 2 readings for meaningful analysis")
    print("3. Use 'Date' column if you only have dates (will be mapped automatically)")
    print("4. Single reading datasets work but have limited graph options")
    print(f"5. Test files created in: {test_dir}/")
    
    return test_dir

if __name__ == "__main__":
    test_dir = create_test_csv_files()
    print(f"\n🎯 Next step: Load these test files into the GUI to see which ones work!")
    print(f"   Files location: {test_dir}/")