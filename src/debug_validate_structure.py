#!/usr/bin/env python3
"""
Debug the validate_structure method to see why column mapping isn't working
"""

import pandas as pd
from validator import GlucoseDataValidator

def debug_validate_structure():
    """Debug the validate_structure method step by step"""
    
    print("🔍 Debugging validate_structure Method")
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
    
    # Create validator
    validator = GlucoseDataValidator()
    
    print(f"\n🔍 Initial validation report:")
    print(f"Errors: {validator.validation_report['errors']}")
    print(f"Warnings: {validator.validation_report['warnings']}")
    print(f"Info: {validator.validation_report['info']}")
    
    # Test validate_structure step by step
    print(f"\n🔍 Testing validate_structure step by step...")
    
    # Step 1: Check required columns
    print(f"\nStep 1: Checking required columns...")
    required_cols = ['DateTime', 'GlucoseA']
    missing_cols = [col for col in required_cols if col not in df.columns]
    print(f"Required columns: {required_cols}")
    print(f"Missing columns: {missing_cols}")
    
    if missing_cols:
        print(f"❌ Missing required columns: {missing_cols}")
    else:
        print(f"✅ All required columns present")
    
    # Step 2: Check column mapping manually
    print(f"\nStep 2: Checking column mapping manually...")
    column_mapping = {}
    for col in df.columns:
        col_lower = col.lower()
        print(f"  Column '{col}' (lower: '{col_lower}'):")
        
        if 'date' in col_lower or 'time' in col_lower:
            column_mapping[col] = 'DateTime'
            print(f"    ✓ Maps to DateTime")
        elif 'glucose' in col_lower or 'sugar' in col_lower:
            column_mapping[col] = 'GlucoseA'
            print(f"    ✓ Maps to GlucoseA")
        elif 'dose' in col_lower:
            if 'label' in col_lower:
                column_mapping[col] = 'Dose_Label'
                print(f"    ✓ Maps to Dose_Label")
            else:
                column_mapping[col] = 'Dose'
                print(f"    ✓ Maps to Dose")
        elif 'note' in col_lower or 'comment' in col_lower:
            column_mapping[col] = 'Note'
            print(f"    ✓ Maps to Note")
        else:
            print(f"    ✗ No mapping found")
    
    print(f"\nColumn mapping: {column_mapping}")
    
    # Step 3: Apply mapping manually
    print(f"\nStep 3: Applying mapping manually...")
    if column_mapping:
        df_mapped = df.rename(columns=column_mapping)
        print(f"✅ Mapping applied")
        print(f"Mapped columns: {list(df_mapped.columns)}")
        
        # Check if required columns are now present
        missing_after_mapping = [col for col in required_cols if col not in df_mapped.columns]
        print(f"Missing after mapping: {missing_after_mapping}")
        
        if missing_after_mapping:
            print(f"❌ Still missing required columns after mapping")
        else:
            print(f"✅ All required columns present after mapping")
    else:
        print(f"⚠️  No mapping to apply")
        df_mapped = df
    
    # Step 4: Test actual validate_structure method
    print(f"\nStep 4: Testing actual validate_structure method...")
    
    # Create fresh validator
    validator2 = GlucoseDataValidator()
    
    try:
        df_result = validator2.validate_structure(df.copy())
        print(f"✅ validate_structure returned successfully")
        print(f"Result columns: {list(df_result.columns)}")
        print(f"Result shape: {df_result.shape}")
        
        # Check validation report
        print(f"\nValidation report after validate_structure:")
        print(f"Errors: {validator2.validation_report['errors']}")
        print(f"Warnings: {validator2.validation_report['warnings']}")
        print(f"Info: {validator2.validation_report['info']}")
        
    except Exception as e:
        print(f"❌ validate_structure failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_validate_structure()