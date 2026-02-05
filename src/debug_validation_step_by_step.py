#!/usr/bin/env python3
"""
Step-by-step debug of validation process for date-only CSVs
"""

import pandas as pd
from validator import GlucoseDataValidator

def debug_validation_step_by_step():
    """Debug the validation process step by step"""
    
    print("🔍 Step-by-Step Validation Debug")
    print("=" * 60)
    
    # Test with date-only data (simulating user's "Glucose Date _NOTIME_Rose.csv")
    data = {
        'Date': ['2024-01-01', '2024-01-02', '2024-01-03'],
        'Glucose': [120, 140, 110],
        'Dose': [10, 0, 15],
        'Note': ['fasting', 'food lunch', 'food dinner']
    }
    
    df = pd.DataFrame(data)
    print("📊 Input data:")
    print(df)
    print(f"\nInput columns: {list(df.columns)}")
    
    # Save to CSV first
    df.to_csv('debug_no_time.csv', index=False)
    
    validator = GlucoseDataValidator()
    
    print("\n🔍 Step 1: Testing structure validation...")
    try:
        # Test structure validation manually
        df_mapped = validator.validate_structure(df.copy())
        print(f"✅ Structure validation passed")
        print(f"Mapped columns: {list(df_mapped.columns)}")
        
        # Check what mapping was applied
        if hasattr(validator, 'validation_report'):
            info_messages = validator.validation_report.get('info', [])
            mapping_msgs = [msg for msg in info_messages if 'mapping' in msg.lower()]
            if mapping_msgs:
                for msg in mapping_msgs:
                    print(f"   🔄 {msg}")
        
    except Exception as e:
        print(f"❌ Structure validation failed: {e}")
        return
    
    print("\n🔍 Step 2: Testing datetime validation...")
    try:
        df_datetime = validator.validate_datetime_column(df_mapped)
        print(f"✅ Datetime validation passed")
        print(f"DateTime column dtype: {df_datetime['DateTime'].dtype}")
        print(f"Sample values: {df_datetime['DateTime'].head().tolist()}")
    except Exception as e:
        print(f"❌ Datetime validation failed: {e}")
        return
    
    print("\n🔍 Step 3: Testing glucose validation...")
    try:
        df_glucose = validator.validate_glucose_column(df_datetime)
        print(f"✅ Glucose validation passed")
        print(f"Glucose stats: min={df_glucose['GlucoseA'].min()}, max={df_glucose['GlucoseA'].max()}")
    except Exception as e:
        print(f"❌ Glucose validation failed: {e}")
        return
    
    print("\n🔍 Step 4: Testing dose validation...")
    try:
        df_dose = validator.validate_dose_columns(df_glucose)
        print(f"✅ Dose validation passed")
    except Exception as e:
        print(f"❌ Dose validation failed: {e}")
        return
    
    print("\n🔍 Step 5: Testing data quality...")
    try:
        df_quality = validator.check_data_quality_issues(df_dose)
        print(f"✅ Data quality check passed")
    except Exception as e:
        print(f"❌ Data quality check failed: {e}")
        return
    
    print("\n🔍 Step 6: Final validation...")
    try:
        final_df = validator.validate_file('debug_no_time.csv')
        if final_df is not None:
            print("✅ COMPLETE VALIDATION PASSED!")
            print(f"Final shape: {final_df.shape}")
            
            # Get summary
            summary = validator.get_validation_summary()
            print(f"\nValidation Summary:")
            print(f"Errors: {len(summary['errors'])}")
            print(f"Warnings: {len(summary['warnings'])}")
            print(f"Info: {len(summary['info'])}")
            
            if summary['errors']:
                print("❌ Errors:")
                for error in summary['errors']:
                    print(f"  - {error}")
            
            if summary['warnings']:
                print("⚠️  Warnings:")
                for warning in summary['warnings']:
                    print(f"  - {warning}")
            
            if summary['info']:
                print("ℹ️  Info:")
                for info in summary['info']:
                    print(f"  - {info}")
                    
        else:
            print("❌ Final validation returned None")
            
    except Exception as e:
        print(f"❌ Final validation failed: {e}")

if __name__ == "__main__":
    debug_validation_step_by_step()