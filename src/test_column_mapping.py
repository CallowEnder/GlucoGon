#!/usr/bin/env python3
"""
Test column mapping functionality for date-only CSVs
"""

import pandas as pd
from validator import GlucoseDataValidator

def test_column_mapping():
    """Test how the validator handles different column name variations"""
    
    print("🧪 Testing Column Mapping for Date-Only CSVs")
    print("=" * 60)
    
    # Test different column name variations
    test_cases = [
        {
            "name": "Standard names",
            "data": {
                'DateTime': ['2024-01-01 08:00', '2024-01-01 12:00'],
                'GlucoseA': [120, 140]
            }
        },
        {
            "name": "Date-only format",
            "data": {
                'Date': ['2024-01-01', '2024-01-02'],
                'Glucose': [120, 140]
            }
        },
        {
            "name": "Mixed case",
            "data": {
                'date': ['2024-01-01', '2024-01-02'],
                'glucose': [120, 140]
            }
        },
        {
            "name": "Sugar alternative",
            "data": {
                'Date': ['2024-01-01', '2024-01-02'],
                'Sugar': [120, 140]
            }
        },
        {
            "name": "User's exact format",
            "data": {
                'Date': ['2024-01-01', '2024-01-02'],
                'Glucose': [120, 140],
                'Dose': [10, 0],
                'Note': ['fasting', 'food lunch']
            }
        }
    ]
    
    validator = GlucoseDataValidator()
    
    for test_case in test_cases:
        print(f"\n📊 {test_case['name']}")
        print("-" * 40)
        
        try:
            # Create DataFrame
            df = pd.DataFrame(test_case['data'])
            print(f"Input columns: {list(df.columns)}")
            print("Sample data:")
            print(df.head(2).to_string())
            
            # Save to CSV
            filename = f"test_{test_case['name'].lower().replace(' ', '_')}.csv"
            df.to_csv(filename, index=False)
            
            # Test validation
            print(f"\n🔍 Testing validation...")
            validated_df = validator.validate_file(filename)
            
            if validated_df is not None:
                print("✅ Validation PASSED!")
                print(f"Final columns: {list(validated_df.columns)}")
                print(f"Final shape: {validated_df.shape}")
                
                # Get validation summary
                summary = validator.get_validation_summary()
                
                if summary['info']:
                    print("ℹ️  Info messages:")
                    for info in summary['info']:
                        if 'mapping' in info.lower():
                            print(f"  🔄 {info}")
                
                if summary['warnings']:
                    print("⚠️  Warnings:")
                    for warning in summary['warnings']:
                        print(f"  - {warning}")
                
            else:
                print("❌ Validation FAILED!")
                summary = validator.get_validation_summary()
                if summary['errors']:
                    print("❌ Errors:")
                    for error in summary['errors']:
                        print(f"  - {error}")
                        
        except Exception as e:
            print(f"❌ Test failed: {e}")
        
        print("\n" + "="*50)
    
    print("\n🎯 SUMMARY:")
    print("The validator should automatically map:")
    print("• 'Date' → 'DateTime'")
    print("• 'Glucose' → 'GlucoseA'")
    print("• 'Sugar' → 'GlucoseA'")
    print("• Case variations are handled automatically")

if __name__ == "__main__":
    test_column_mapping()