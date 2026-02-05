#!/usr/bin/env python3
"""
Detailed debug of validation issues
"""

import pandas as pd
from validator import GlucoseDataValidator
import traceback

def debug_validation_detailed():
    """Step-by-step debug of validation process"""
    
    print("🔍 Detailed Validation Debug")
    print("=" * 60)
    
    # Test with the simplest possible valid data
    print("\n📊 Test 1: Simple valid data")
    print("-" * 40)
    
    data = {
        'DateTime': ['2024-01-01 08:00', '2024-01-01 12:00'],
        'GlucoseA': [120, 140]
    }
    
    df = pd.DataFrame(data)
    print("Input data:")
    print(df)
    print(f"Data types:\n{df.dtypes}")
    
    validator = GlucoseDataValidator()
    
    print("\n🔍 Step-by-step validation:")
    
    try:
        # Test each validation step individually
        print("1. Testing structure validation...")
        try:
            df_mapped = validator.validate_structure(df)
            print(f"   ✅ Structure validation passed")
            print(f"   Mapped columns: {list(df_mapped.columns)}")
        except Exception as e:
            print(f"   ❌ Structure validation failed: {e}")
            traceback.print_exc()
            return
        
        print("\n2. Testing datetime validation...")
        try:
            df_datetime = validator.validate_datetime_column(df_mapped)
            print(f"   ✅ Datetime validation passed")
            print(f"   DateTime column dtype: {df_datetime['DateTime'].dtype}")
            print(f"   Sample values: {df_datetime['DateTime'].head().tolist()}")
        except Exception as e:
            print(f"   ❌ Datetime validation failed: {e}")
            traceback.print_exc()
            return
        
        print("\n3. Testing glucose validation...")
        try:
            df_glucose = validator.validate_glucose_column(df_datetime)
            print(f"   ✅ Glucose validation passed")
            print(f"   Glucose stats: min={df_glucose['GlucoseA'].min()}, max={df_glucose['GlucoseA'].max()}")
        except Exception as e:
            print(f"   ❌ Glucose validation failed: {e}")
            traceback.print_exc()
            return
        
        print("\n4. Testing dose validation...")
        try:
            df_dose = validator.validate_dose_columns(df_glucose)
            print(f"   ✅ Dose validation passed")
        except Exception as e:
            print(f"   ❌ Dose validation failed: {e}")
            traceback.print_exc()
            return
        
        print("\n5. Testing data quality...")
        try:
            df_quality = validator.check_data_quality_issues(df_dose)
            print(f"   ✅ Data quality check passed")
        except Exception as e:
            print(f"   ❌ Data quality check failed: {e}")
            traceback.print_exc()
            return
        
        print("\n6. Final validation...")
        final_df = validator.validate_file(df)
        if final_df is not None:
            print("✅ COMPLETE VALIDATION PASSED!")
            print(f"Final shape: {final_df.shape}")
            
            # Get summary
            summary = validator.get_validation_summary()
            print(f"\nValidation Summary:")
            print(f"Errors: {summary['errors']}")
            print(f"Warnings: {summary['warnings']}")
            print(f"Info: {summary['info']}")
            print(f"Statistics: {summary['statistics']}")
        else:
            print("❌ Final validation returned None")
            
    except Exception as e:
        print(f"\n❌ Overall validation failed: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    debug_validation_detailed()