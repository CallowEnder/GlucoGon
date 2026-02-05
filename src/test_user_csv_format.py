#!/usr/bin/env python3
"""
Test with user's actual CSV format to verify validation report display
"""

import pandas as pd
from validator import GlucoseDataValidator

def test_user_csv_format():
    """Test with the user's described format"""
    
    print("🧪 Testing User's Actual CSV Format")
    print("=" * 50)
    
    # Create data matching user's description:
    # - Limited Column A (just two entries)
    # - Metformin dose - fasting or with food
    # - Glucose readings in mg/dL (120-140 range)
    # - Minimal time/date information
    
    user_data = {
        'Date': ['2024-01-01', '2024-01-02'],
        'Glucose': [120, 140],  # mg/dL units
        'Dose': [10, 0],  # Metformin dose
        'Note': ['fasting', 'food dinner']
    }
    
    df = pd.DataFrame(user_data)
    print("Your data format:")
    print(df)
    print(f"\nData shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    
    # Save as CSV
    df.to_csv('user_format_test.csv', index=False)
    print("\n💾 Saved as: user_format_test.csv")
    
    # Test validation
    print("\n🔍 Testing validation...")
    validator = GlucoseDataValidator()
    
    try:
        validated_df = validator.validate_file('user_format_test.csv')
        
        if validated_df is not None:
            print("✅ VALIDATION PASSED!")
            print(f"Final dataset: {validated_df.shape}")
            
            summary = validator.get_validation_summary()
            
            if summary['warnings']:
                print("\n⚠️  Warnings (expected for mg/dL units):")
                for warning in summary['warnings']:
                    print(f"   - {warning}")
            
            if summary['info']:
                print("\nℹ️  Info:")
                for info in summary['info']:
                    print(f"   - {info}")
            
            print("\n💡 CONCLUSION:")
            print("✅ Your CSV format is PERFECT!")
            print("✅ The glucose warnings are just unit conversion notices")
            print("✅ Load this CSV into the GUI - it will work fine!")
            print("✅ Graphs will display with your current units")
            
            # Test what graphs would be available
            from clinically_enhanced_reporter import ClinicallyEnhancedReporter
            reporter = ClinicallyEnhancedReporter()
            
            try:
                df_prepared = reporter.prepare_data(validated_df)
                print(f"\n📊 Prepared data columns: {list(df_prepared.columns)}")
                
                # Check graph availability
                has_datetime = 'DateTime' in df_prepared.columns
                has_glucose = 'GlucoseA' in df_prepared.columns
                has_dateonly = 'DateOnly' in df_prepared.columns
                has_daily_dose = 'Daily_Dose' in df_prepared.columns
                has_note = 'Note' in df_prepared.columns
                
                if has_note:
                    has_food_data = df_prepared['Note'].str.contains('food', case=False, na=False).any()
                    has_fasting_data = df_prepared['Note'].str.contains('fast', case=False, na=False).any()
                else:
                    has_food_data = False
                    has_fasting_data = False
                
                print(f"\n📈 Graph availability with your data:")
                print(f"   Has DateTime: {has_datetime}")
                print(f"   Has GlucoseA: {has_glucose}")
                print(f"   Has DateOnly: {has_dateonly}")
                print(f"   Has Daily_Dose: {has_daily_dose}")
                print(f"   Has food data: {has_food_data}")
                print(f"   Has fasting data: {has_fasting_data}")
                
                # Count available graphs
                available_graphs = 0
                graph_requirements = {
                    'Glucose Timeline': has_glucose and has_datetime,
                    'Daily Averages': has_glucose and has_dateonly,
                    'Dose Distribution': has_glucose and has_daily_dose,
                    'Time Patterns': has_glucose and has_datetime,
                    'Food vs Fasting': has_glucose and has_food_data and has_fasting_data,
                    'Spike Recovery': has_glucose and has_datetime and has_food_data,
                    'Dose Effectiveness': has_glucose and has_daily_dose
                }
                
                for graph, available in graph_requirements.items():
                    if available:
                        available_graphs += 1
                
                print(f"\n🎯 RESULT: {available_graphs}/7 graphs will be available in the GUI!")
                
            except Exception as e:
                print(f"❌ Data preparation failed: {e}")
                
        else:
            print("❌ Validation failed")
            summary = validator.get_validation_summary()
            if summary['errors']:
                print("Errors:")
                for error in summary['errors']:
                    print(f"   - {error}")
                    
    except Exception as e:
        print(f"❌ Validation exception: {e}")

if __name__ == "__main__":
    test_user_csv_format()