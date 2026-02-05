#!/usr/bin/env python3
"""
Detailed debug of column mapping functionality
"""

import pandas as pd
from validator import GlucoseDataValidator

def debug_column_mapping_detailed():
    """Debug column mapping in detail"""
    
    print("🔍 Detailed Column Mapping Debug")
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
    
    # Create fresh validator instance
    print("\n🔍 Creating fresh validator instance...")
    validator = GlucoseDataValidator()
    
    # Test structure validation manually
    print("\n🔍 Testing structure validation manually...")
    
    # Check each column manually
    print("Checking each column:")
    for col in df.columns:
        col_lower = col.lower()
        print(f"  Column '{col}' (lower: '{col_lower}'):")
        
        if 'date' in col_lower or 'time' in col_lower:
            print(f"    ✓ Maps to DateTime")
        elif 'glucose' in col_lower or 'sugar' in col_lower:
            print(f"    ✓ Maps to GlucoseA")
        elif 'dose' in col_lower:
            if 'label' in col_lower:
                print(f"    ✓ Maps to Dose_Label")
            else:
                print(f"    ✓ Maps to Dose")
        elif 'note' in col_lower or 'comment' in col_lower:
            print(f"    ✓ Maps to Note")
        else:
            print(f"    ✗ No mapping found")
    
    # Test the actual structure validation
    print("\n🔍 Testing actual structure validation...")
    try:
        df_mapped = validator.validate_structure(df.copy())
        print(f"✅ Structure validation passed")
        print(f"Mapped columns: {list(df_mapped.columns)}")
        
        # Check validation report
        if hasattr(validator, 'validation_report'):
            info_messages = validator.validation_report.get('info', [])
            print(f"Info messages: {info_messages}")
            
            mapping_msgs = [msg for msg in info_messages if 'mapping' in msg.lower()]
            if mapping_msgs:
                print("Mapping messages:")
                for msg in mapping_msgs:
                    print(f"  🔄 {msg}")
            else:
                print("No mapping messages found")
        
    except Exception as e:
        print(f"❌ Structure validation failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Now test the full validation
    print("\n🔍 Testing full validation...")
    
    # Save to CSV first
    df.to_csv('debug_no_time_mapping.csv', index=False)
    
    # Create fresh validator for file validation
    validator2 = GlucoseDataValidator()
    
    try:
        validated_df = validator2.validate_file('debug_no_time_mapping.csv')
        
        if validated_df is not None:
            print("✅ FULL VALIDATION PASSED!")
            print(f"Final shape: {validated_df.shape}")
            print(f"Final columns: {list(validated_df.columns)}")
            
            # Get validation summary
            summary = validator2.get_validation_summary()
            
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
    debug_column_mapping_detailed()