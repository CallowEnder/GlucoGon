#!/usr/bin/env python3
"""
Debug validation issues with minimal data
"""

import pandas as pd
from validator import GlucoseDataValidator

def test_validation_issues():
    """Test different scenarios to understand validation failures"""
    
    print("🔍 Debugging Validation Issues")
    print("=" * 50)
    
    scenarios = [
        {
            "name": "Problem: Mixed datetime formats",
            "data": {
                'DateTime': ['2024-01-01 08:00', '2024-01-01'],  # Mixed formats
                'GlucoseA': [120, 140],
                'Dose': [10, 0],
                'Note': ['fasting', 'food lunch']
            }
        },
        {
            "name": "Solution 1: Consistent datetime with time",
            "data": {
                'DateTime': ['2024-01-01 08:00', '2024-01-01 12:00'],  # Both with time
                'GlucoseA': [120, 140],
                'Dose': [10, 0],
                'Note': ['fasting', 'food lunch']
            }
        },
        {
            "name": "Solution 2: Just date column",
            "data": {
                'Date': ['2024-01-01', '2024-01-02'],  # Just dates
                'GlucoseA': [120, 140],
                'Dose': [10, 0],
                'Note': ['fasting', 'food lunch']
            }
        },
        {
            "name": "Minimal: Just required columns",
            "data": {
                'DateTime': ['2024-01-01 08:00', '2024-01-01 12:00'],
                'GlucoseA': [120, 140]
            }
        },
        {
            "name": "Single reading test",
            "data": {
                'DateTime': ['2024-01-01 08:00'],
                'GlucoseA': [120],
                'Dose': [10],
                'Note': ['fasting']
            }
        }
    ]
    
    validator = GlucoseDataValidator()
    
    for scenario in scenarios:
        print(f"\n📊 {scenario['name']}")
        print("-" * 40)
        
        try:
            df = pd.DataFrame(scenario['data'])
            print(f"Data shape: {df.shape}")
            print(f"Columns: {list(df.columns)}")
            print("Sample:")
            print(df.head(2))
            
            print("\n🔍 Running validation...")
            
            try:
                validated_df = validator.validate_file(df)
                
                if validated_df is not None:
                    print("✅ Validation PASSED!")
                    print(f"Final shape: {validated_df.shape}")
                    
                    # Get detailed summary
                    summary = validator.get_validation_summary()
                    
                    if summary['warnings']:
                        print("⚠️  Warnings:")
                        for warning in summary['warnings']:
                            print(f"  - {warning}")
                    
                    if summary['info']:
                        print("ℹ️  Info:")
                        for info in summary['info']:
                            print(f"  - {info}")
                    
                    if summary['statistics']:
                        print("📈 Statistics:")
                        for key, value in summary['statistics'].items():
                            print(f"  - {key}: {value}")
                            
                else:
                    print("❌ Validation returned None")
                    
            except Exception as e:
                print(f"❌ Validation exception: {e}")
                
                # Try to get whatever summary we can
                try:
                    summary = validator.get_validation_summary()
                    if summary['errors']:
                        print("Errors found:")
                        for error in summary['errors']:
                            print(f"  - {error}")
                except:
                    print("Could not retrieve validation summary")
            
        except Exception as e:
            print(f"❌ Test setup failed: {e}")
    
    print("\n" + "=" * 50)
    print("💡 RECOMMENDATIONS:")
    print("1. Ensure consistent datetime format (all entries need time or all just date)")
    print("2. Minimum 2 readings for any meaningful analysis")
    print("3. Use 'Date' column if you only have dates, 'DateTime' if you have times")
    print("4. The validator will map 'Date' -> 'DateTime' automatically")
    print("5. Single reading datasets are valid but will have limited graph options")

if __name__ == "__main__":
    test_validation_issues()