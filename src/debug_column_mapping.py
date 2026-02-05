#!/usr/bin/env python3
"""
Debug why column mapping isn't working for date-only CSVs
"""

import pandas as pd
from validator import GlucoseDataValidator

def debug_column_mapping():
    """Debug the column mapping functionality"""
    
    print("🔍 Debugging Column Mapping Issue")
    print("=" * 60)
    
    # Test with user's exact CSV format
    test_data = {
        'Date': ['2024-01-01', '2024-01-02'],
        'Glucose': [120, 140],
        'Dose': [10, 0],
        'Note': ['fasting', 'food dinner']
    }
    
    df = pd.DataFrame(test_data)
    print("Test data:")
    print(df)
    print(f"\nInput columns: {list(df.columns)}")
    
    # Create fresh validator
    validator = GlucoseDataValidator()
    
    print(f"\n🔍 Testing validate_structure manually...")
    
    # Test the validate_structure method step by step
    try:
        # Check required columns before mapping
        required_cols = ['DateTime', 'GlucoseA']
        missing_cols = [col for col in required_cols if col not in df.columns]
        print(f"Missing required columns before mapping: {missing_cols}")
        
        # Test the actual column mapping logic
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
        
        # Apply mapping manually
        if column_mapping:
            df_mapped = df.rename(columns=column_mapping)
            print(f"✅ Manual mapping applied")
            print(f"Mapped columns: {list(df_mapped.columns)}")
            
            # Check if required columns are now present
            missing_after_mapping = [col for col in required_cols if col not in df_mapped.columns]
            print(f"Missing after mapping: {missing_after_mapping}")
            
            if not missing_after_mapping:
                print(f"✅ All required columns present after manual mapping!")
            else:
                print(f"❌ Still missing required columns after manual mapping")
        else:
            print(f"⚠️  No mapping to apply")
            df_mapped = df
        
        # Now test the actual validate_structure method
        print(f"\n🔍 Testing actual validate_structure method...")
        df_result = validator.validate_structure(df.copy())
        print(f"✅ validate_structure returned successfully")
        print(f"Result columns: {list(df_result.columns)}")
        print(f"Result shape: {df_result.shape}")
        
        # Check validation report
        print(f"\nValidation report after validate_structure:")
        print(f"Errors: {validator.validation_report['errors']}")
        print(f"Warnings: {validator.validation_report['warnings']}")
        print(f"Info: {validator.validation_report['info']}")
        
        # Check if mapping was logged
        info_messages = validator.validation_report.get('info', [])
        mapping_msgs = [msg for msg in info_messages if 'mapping' in msg.lower()]
        if mapping_msgs:
            print("Mapping messages found:")
            for msg in mapping_msgs:
                print(f"  🔄 {msg}")
        else:
            print("No mapping messages found in validation report")
            
    except Exception as e:
        print(f"❌ validate_structure failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Test the full validation process
    print(f"\n🔍 Testing full validation process...")
    
    # Save to CSV
    df.to_csv('debug_user_format.csv', index=False)
    print(f"💾 Saved test file: debug_user_format.csv")
    
    # Create fresh validator for file validation
    validator2 = GlucoseDataValidator()
    
    try:
        validated_df = validator2.validate_file('debug_user_format.csv')
        
        if validated_df is not None:
            print("✅ FULL VALIDATION PASSED!")
            print(f"Final shape: {validated_df.shape}")
            print(f"Final columns: {list(validated_df.columns)}")
            
            # Get validation summary
            summary = validator2.get_validation_summary()
            
            print(f"\nFinal Validation Summary:")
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
            
            # Get validation summary
            summary = validator2.get_validation_summary()
            if summary['errors']:
                print("Errors:")
                for error in summary['errors']:
                    print(f"  - {error}")
                    
    except Exception as e:
        print(f"❌ Final validation failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_column_mapping()