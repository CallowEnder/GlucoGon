#!/usr/bin/env python3
"""
Test actual file validation with date-only CSV
"""

import pandas as pd
from validator import GlucoseDataValidator
import os

def test_actual_file_validation():
    """Test actual file validation with date-only CSV"""
    
    print("🧪 Testing Actual File Validation")
    print("=" * 60)
    
    # Create test data (simulating user's "Glucose Date _NOTIME_Rose.csv")
    test_data = {
        'Date': ['2024-01-01', '2024-01-02', '2024-01-03'],
        'Glucose': [120, 140, 110],
        'Dose': [10, 0, 15],
        'Note': ['fasting', 'food lunch', 'food dinner']
    }
    
    df = pd.DataFrame(test_data)
    
    # Test 1: Manual structure validation
    print("\n📊 Test 1: Manual structure validation")
    print("-" * 40)
    
    validator1 = GlucoseDataValidator()
    
    try:
        df_mapped = validator1.validate_structure(df.copy())
        print(f"✅ Structure validation passed")
        print(f"Mapped columns: {list(df_mapped.columns)}")
        
        # Check validation report
        if hasattr(validator1, 'validation_report'):
            info = validator1.validation_report.get('info', [])
            print(f"Info messages: {info}")
            
            mapping_msgs = [msg for msg in info if 'mapping' in msg.lower()]
            if mapping_msgs:
                print("Mapping messages:")
                for msg in mapping_msgs:
                    print(f"  🔄 {msg}")
            else:
                print("No mapping messages found")
        
    except Exception as e:
        print(f"❌ Structure validation failed: {e}")
        return
    
    # Test 2: File-based validation
    print("\n📊 Test 2: File-based validation")
    print("-" * 40)
    
    # Save to CSV
    filename = "test_no_time_actual.csv"
    df.to_csv(filename, index=False)
    print(f"💾 Saved test file: {filename}")
    
    # Create fresh validator for file validation
    validator2 = GlucoseDataValidator()
    
    print(f"\n🔍 Testing file validation...")
    try:
        validated_df = validator2.validate_file(filename)
        
        if validated_df is not None:
            print("✅ File validation PASSED!")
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
            print("❌ File validation returned None")
            
            # Get validation summary
            summary = validator2.get_validation_summary()
            if summary['errors']:
                print("Errors:")
                for error in summary['errors']:
                    print(f"  - {error}")
                    
    except Exception as e:
        print(f"❌ File validation failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Cleanup
    try:
        os.remove(filename)
        print(f"🗑️  Cleaned up test file: {filename}")
    except:
        pass

if __name__ == "__main__":
    test_actual_file_validation()