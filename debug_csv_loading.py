#!/usr/bin/env python3
"""
Debug script for CSV loading issues
"""

import os
import sys
import pandas as pd
import traceback

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from validator import GlucoseDataValidator

def test_csv_loading(file_path):
    """Test loading a specific CSV file with detailed error reporting"""
    print(f"🧪 Testing CSV loading for: {file_path}")
    print("=" * 60)
    
    # Check if file exists
    if not os.path.exists(file_path):
        print(f"❌ File does not exist: {file_path}")
        return
    
    print(f"✅ File exists: {file_path}")
    print(f"📊 File size: {os.path.getsize(file_path)} bytes")
    
    # Try to read the file directly with pandas first
    print("\n1️⃣ Testing direct pandas read...")
    try:
        # Try reading as CSV
        df_test = pd.read_csv(file_path)
        print(f"✅ Successfully read CSV with {len(df_test)} rows and {len(df_test.columns)} columns")
        print(f"📋 Columns found: {list(df_test.columns)}")
        print(f"📝 First few rows:")
        print(df_test.head())
        
    except Exception as e:
        print(f"❌ Direct pandas read failed: {e}")
        print(f"🔄 Trying with different encoding...")
        
        try:
            # Try with different encodings
            for encoding in ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']:
                try:
                    df_test = pd.read_csv(file_path, encoding=encoding)
                    print(f"✅ Successfully read with encoding: {encoding}")
                    print(f"📋 Columns: {list(df_test.columns)}")
                    break
                except:
                    continue
            else:
                print("❌ Failed with all common encodings")
                
        except Exception as e2:
            print(f"❌ All encoding attempts failed: {e2}")
    
    # Now test with our validator
    print("\n2️⃣ Testing with GlucoseDataValidator...")
    validator = GlucoseDataValidator()
    
    try:
        df_validated = validator.validate_file(file_path)
        summary = validator.get_validation_summary()
        
        print(f"✅ Validation completed")
        print(f"📊 Validation summary:")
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
        
        if df_validated is not None:
            print(f"\n✅ Successfully validated data with {len(df_validated)} rows")
        else:
            print(f"\n❌ Validation failed - no data returned")
            
    except Exception as e:
        print(f"❌ Validation failed with exception: {e}")
        print(f"📋 Full traceback:")
        traceback.print_exc()

def test_common_issues():
    """Test common CSV issues"""
    print(f"\n3️⃣ Testing common CSV issues...")
    
    # Test file path issues
    test_paths = [
        "C:/Users/ACE/Desktop/Glucose Date _Rose.csv",
        "C:\\Users\\ACE\\Desktop\\Glucose Date _Rose.csv",
        "C:/Users/ACE/Desktop/Glucose_Date_Rose.csv",
        "C:/Users/ACE/Desktop/GlucoseData_Rose.csv"
    ]
    
    for path in test_paths:
        if os.path.exists(path):
            print(f"✅ Found file at: {path}")
            test_csv_loading(path)
            break
    else:
        print("❌ Could not find the CSV file at any of the expected locations")
        print("📝 Please check the exact file path and name")

if __name__ == "__main__":
    # Test the specific file mentioned
    test_file = "C:/Users/ACE/Desktop/Glucose Date _Rose.csv"
    test_csv_loading(test_file)
    
    # Also test common variations
    test_common_issues()