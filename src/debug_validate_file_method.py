#!/usr/bin/env python3
"""
Debug the validate_file method to see what's happening with column mapping
"""

import pandas as pd
from validator import GlucoseDataValidator
import os

def debug_validate_file_method():
    """Debug the validate_file method step by step"""
    
    print("🔍 Debugging validate_file Method")
    print("=" * 60)
    
    # Create test data (simulating user's "Glucose Date _NOTIME_Rose.csv")
    test_data = {
        'Date': ['2024-01-01', '2024-01-02', '2024-01-03'],
        'Glucose': [120, 140, 110],
        'Dose': [10, 0, 15],
        'Note': ['fasting', 'food lunch', 'food dinner']
    }
    
    df = pd.DataFrame(test_data)
    
    # Save to CSV
    filename = "debug_user_csv.csv"
    df.to_csv(filename, index=False)
    print(f"💾 Saved test file: {filename}")
    
    # Create validator
    validator = GlucoseDataValidator()
    
    print(f"\n🔍 Initial validation report:")
    print(f"Errors: {validator.validation_report['errors']}")
    print(f"Warnings: {validator.validation_report['warnings']}")
    print(f"Info: {validator.validation_report['info']}")
    
    # Test the actual validate_file method
    print(f"\n🔍 Testing validate_file method...")
    
    try:
        validated_df = validator.validate_file(filename)
        
        print(f"\n🔍 Final validation report:")
        print(f"Errors: {validator.validation_report['errors']}")
        print(f"Warnings: {validator.validation_report['warnings']}")
        print(f"Info: {validator.validation_report['info']}")
        
        if validated_df is not None:
            print("✅ File validation PASSED!")
            print(f"Final shape: {validated_df.shape}")
            print(f"Final columns: {list(validated_df.columns)}")
            
            # Test conditional graph availability
            from clinically_enhanced_reporter import ClinicallyEnhancedReporter
            reporter = ClinicallyEnhancedReporter()
            
            try:
                df_prepared = reporter.prepare_data(validated_df)
                print(f"\nPrepared data columns: {list(df_prepared.columns)}")
                
                # Check what graphs would be available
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
                
                print(f"\n📊 Graph availability analysis:")
                print(f"   Has DateTime: {has_datetime}")
                print(f"   Has GlucoseA: {has_glucose}")
                print(f"   Has DateOnly: {has_dateonly}")
                print(f"   Has Daily_Dose: {has_daily_dose}")
                print(f"   Has food data: {has_food_data}")
                print(f"   Has fasting data: {has_fasting_data}")
                
                # Test a few graph types
                import matplotlib.pyplot as plt
                
                if has_glucose and has_datetime:
                    print(f"\n🎨 Testing Glucose Timeline...")
                    fig, ax = plt.subplots(figsize=(8, 5))
                    reporter._plot_glucose_timeline(df_prepared, ax)
                    ax.set_title("Glucose Timeline", fontsize=12, fontweight='bold')
                    
                    collections = len(ax.collections)
                    lines = len(ax.lines)
                    patches = len(ax.patches)
                    texts = len(ax.texts)
                    total_elements = collections + lines + patches + texts
                    
                    if total_elements > 0:
                        print(f"   ✅ Glucose Timeline: Successfully generated ({total_elements} visual elements)")
                    else:
                        print(f"   ⚠️  Glucose Timeline: Generated but appears empty")
                    
                    plt.close(fig)
                
                if has_glucose and has_dateonly:
                    print(f"\n🎨 Testing Daily Averages...")
                    fig, ax = plt.subplots(figsize=(8, 5))
                    reporter._plot_daily_averages(df_prepared, ax)
                    ax.set_title("Daily Averages", fontsize=12, fontweight='bold')
                    
                    collections = len(ax.collections)
                    lines = len(ax.lines)
                    patches = len(ax.patches)
                    texts = len(ax.texts)
                    total_elements = collections + lines + patches + texts
                    
                    if total_elements > 0:
                        print(f"   ✅ Daily Averages: Successfully generated ({total_elements} visual elements)")
                    else:
                        print(f"   ⚠️  Daily Averages: Generated but appears empty")
                    
                    plt.close(fig)
                
            except Exception as e:
                print(f"❌ Data preparation failed: {e}")
                import traceback
                traceback.print_exc()
                
        else:
            print("❌ File validation returned None")
            
    except Exception as e:
        print(f"❌ File validation failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Cleanup
    try:
        os.remove(filename)
        print(f"\n🗑️  Cleaned up test file: {filename}")
    except:
        pass

if __name__ == "__main__":
    debug_validate_file_method()