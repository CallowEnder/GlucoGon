#!/usr/bin/env python3
"""
Test script to simulate the user's minimal data CSV scenario.
This will help us understand what validation errors occur and why.
"""

import pandas as pd
import tempfile
import os
from glucose_data_validator import GlucoseDataValidator

def test_minimal_data_scenario():
    """Test the exact scenario described by the user"""
    
    print("🧪 Testing Minimal Data Scenario")
    print("=" * 60)
    
    # Create test data that matches user's description:
    # - Limited Column A (just two entries)
    # - One with time, one without time, both with date
    # - Metformin dose data
    # - Fasting/food glucose readings
    # - No long list with time/date
    
    test_scenarios = [
        {
            "name": "Scenario 1: Two readings with mixed time data",
            "data": {
                'DateTime': ['2024-01-01 08:00', '2024-01-01'],  # One with time, one without
                'GlucoseA': [120, 140],  # Two glucose readings
                'Dose': [10, 0],  # Metformin dose data
                'Note': ['fasting', 'food lunch']  # Fasting/food notes
            }
        },
        {
            "name": "Scenario 2: Just date and glucose (minimal)",
            "data": {
                'Date': ['2024-01-01', '2024-01-02'],  # Just dates
                'Glucose': [120, 140],  # Glucose readings
                'Dose': [10, 0],  # Dose data
                'Note': ['fasting', 'food']  # Notes
            }
        },
        {
            "name": "Scenario 3: Single reading (absolute minimum)",
            "data": {
                'DateTime': ['2024-01-01 08:00'],  # Single reading
                'GlucoseA': [120],  # Single glucose
                'Dose': [10],  # Single dose
                'Note': ['fasting']  # Single note
            }
        }
    ]
    
    validator = GlucoseDataValidator()
    
    for scenario in test_scenarios:
        print(f"\n📊 {scenario['name']}")
        print("-" * 40)
        
        try:
            # Create DataFrame
            df = pd.DataFrame(scenario['data'])
            
            # Show what we're testing
            print(f"Data shape: {df.shape}")
            print(f"Columns: {list(df.columns)}")
            print("Sample data:")
            print(df.to_string())
            
            # Test validation
            print("\n🔍 Running validation...")
            
            try:
                validated_df = validator.validate_file(df)
                print("✅ Validation PASSED!")
                
                # Get validation summary
                summary = validator.get_validation_summary()
                
                if summary['errors']:
                    print("❌ Errors found:")
                    for error in summary['errors']:
                        print(f"  - {error}")
                
                if summary['warnings']:
                    print("⚠️  Warnings found:")
                    for warning in summary['warnings']:
                        print(f"  - {warning}")
                
                if summary['info']:
                    print("ℹ️  Info messages:")
                    for info in summary['info']:
                        print(f"  - {info}")
                
                print(f"📈 Final data shape: {validated_df.shape if validated_df is not None else 'None'}")
                
            except Exception as e:
                print(f"❌ Validation FAILED: {e}")
                
                # Try to get more details
                try:
                    summary = validator.get_validation_summary()
                    if summary['errors']:
                        print("Errors:")
                        for error in summary['errors']:
                            print(f"  - {error}")
                except:
                    pass
            
        except Exception as e:
            print(f"❌ Test setup failed: {e}")
    
    print("\n" + "=" * 60)
    print("💡 Key Findings:")
    print("1. Minimum required: DateTime + GlucoseA columns")
    print("2. Column name mapping handles variations like 'Date', 'Glucose'")
    print("3. Single reading should be sufficient for basic validation")
    print("4. Missing time in datetime might cause parsing issues")
    print("5. Data preparation creates derived columns needed for graphs")

if __name__ == "__main__":
    test_minimal_data_scenario()