#!/usr/bin/env python3
"""
Test the fix function specifically
"""

import pandas as pd
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def test_fix_function():
    """Test the CSV fix function"""
    file_path = "C:/Users/ACE/Desktop/Glucose Date _Rose.csv"
    
    # Load the original data
    df = pd.read_csv(file_path)
    print("Original DataFrame:")
    print(df.head())
    print(f"Columns: {list(df.columns)}")
    
    # Test the fix logic manually
    df_fixed = df.copy()
    
    # Check if first row contains headers
    first_row = df_fixed.iloc[0]
    print(f"\nFirst row: {dict(first_row)}")
    
    header_indicators = 0
    
    # Check if Unnamed: 0 contains what looks like a column name
    unnamed_val = str(first_row.get('Unnamed: 0', '')).lower()
    if unnamed_val in ['datetime', 'date', 'date_time']:
        header_indicators += 1
        print("✅ Found DateTime indicator")
    
    # Check if other columns contain what look like column names instead of data
    glucose_val = str(first_row.get('GlucoseA', '')).lower()
    if glucose_val in ['glucose', 'glucosea', 'sugar', 'blood_sugar']:
        header_indicators += 1
        print("✅ Found Glucose indicator")
    
    dose_val = str(first_row.get('Dose', '')).lower()
    if dose_val in ['dose', 'medication', 'pills']:
        header_indicators += 1
        print("✅ Found Dose indicator")
    
    print(f"Header indicators: {header_indicators}")
    
    # Additional check: see if the second row has actual data
    if header_indicators >= 1 and len(df) > 1:
        second_row = df.iloc[1]
        second_unnamed = str(second_row.get('Unnamed: 0', ''))
        print(f"Second row Unnamed: 0: '{second_unnamed}'")
        # If second row Unnamed: 0 looks like a date/time, then first row is likely headers
        if '/' in second_unnamed and ':' in second_unnamed:
            header_indicators += 1
            print("✅ Second row confirms data pattern")
    
    print(f"Final header indicators: {header_indicators}")
    
    if header_indicators >= 2:
        print("✅ Will apply fix")
        
        # Remove the header row
        df_fixed = df_fixed.iloc[1:].reset_index(drop=True)
        print(f"After removing first row: {len(df_fixed)} rows")
        
        # Rename the Unnamed: 0 column to DateTime
        if 'Unnamed: 0' in df_fixed.columns:
            df_fixed = df_fixed.rename(columns={'Unnamed: 0': 'DateTime'})
            print("✅ Renamed column")
        
        print("\nFixed DataFrame:")
        print(df_fixed.head())
        print(f"Columns: {list(df_fixed.columns)}")
        
        # Check if DateTime column now exists
        if 'DateTime' in df_fixed.columns:
            print("✅ DateTime column found!")
        else:
            print("❌ DateTime column still missing")
    else:
        print("❌ Fix conditions not met")

if __name__ == "__main__":
    test_fix_function()