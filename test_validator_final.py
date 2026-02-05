#!/usr/bin/env python3
"""
Final test of the improved validator
"""

import os
import sys

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from validator import GlucoseDataValidator

def test_validator():
    """Test the validator with the problematic CSV file"""
    
    test_file = "C:/Users/ACE/Desktop/Glucose Date _Rose.csv"
    
    if not os.path.exists(test_file):
        print(f"❌ Test file not found: {test_file}")
        return
    
    print(f"🧪 Testing validator with: {test_file}")
    print("=" * 60)
    
    validator = GlucoseDataValidator()
    
    try:
        df = validator.validate_file(test_file)
        summary = validator.get_validation_summary()
        
        print(f"✅ Validation completed")
        print(f"📊 Summary:")
        print(f"   - Valid: {summary['is_valid']}")
        print(f"   - Errors: {summary['error_count']}")
        print(f"   - Warnings: {summary['warning_count']}")
        print(f"   - Info: {summary['info_count']}")
        
        if summary['report']['errors']:
            print(f"\n❌ ERRORS:")
            for error in summary['report']['errors']:
                print(f"   - {error}")
        
        if summary['report']['warnings']:
            print(f"\n⚠️  WARNINGS:")
            for warning in summary['report']['warnings']:
                print(f"   - {warning}")
        
        if summary['report']['info']:
            print(f"\nℹ️  INFO:")
            for info in summary['report']['info']:
                print(f"   - {info}")
        
        if df is not None:
            print(f"\n✅ SUCCESS! Validated {len(df)} rows of glucose data")
            print(f"📋 Final columns: {list(df.columns)}")
            print(f"📝 Sample data:")
            print(df.head(3))
        else:
            print(f"\n❌ Validation failed")
            
    except Exception as e:
        print(f"❌ Exception during validation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_validator()