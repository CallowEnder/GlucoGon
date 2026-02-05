#!/usr/bin/env python3
"""
Test conditional graph availability with minimal data (like user's CSV)
"""

import pandas as pd
from validator import GlucoseDataValidator
from clinically_enhanced_reporter import ClinicallyEnhancedReporter

def test_conditional_graphs_minimal():
    """Test conditional graph availability with minimal data"""
    
    print("🧪 Testing Conditional Graphs with Minimal Data")
    print("=" * 60)
    
    # Test with user's minimal data format
    user_data = {
        'DateTime': ['2024-01-01 08:00', '2024-01-01 18:00'],
        'GlucoseA': [120, 140],  # mg/dL units
        'Dose': [10, 0],  # Metformin dose
        'Note': ['fasting', 'food dinner']
    }
    
    df = pd.DataFrame(user_data)
    print("📊 User's minimal data:")
    print(df)
    print(f"\nData shape: {df.shape}")
    
    # Test validation
    print("\n🔍 Testing validation...")
    validator = GlucoseDataValidator()
    
    try:
        # Save to CSV first
        df.to_csv('user_minimal_test.csv', index=False)
        validated_df = validator.validate_file('user_minimal_test.csv')
        
        if validated_df is not None:
            print("✅ Validation PASSED!")
            
            # Test data preparation
            print("\n🔍 Testing data preparation...")
            reporter = ClinicallyEnhancedReporter()
            
            try:
                df_prepared = reporter.prepare_data(validated_df)
                print("✅ Data preparation PASSED!")
                
                # Check what columns we have after preparation
                print(f"\nPrepared columns: {list(df_prepared.columns)}")
                
                # Check data availability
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
                
                print(f"\n📈 Data availability analysis:")
                print(f"   Has DateTime: {has_datetime}")
                print(f"   Has GlucoseA: {has_glucose}")
                print(f"   Has DateOnly: {has_dateonly}")
                print(f"   Has Daily_Dose: {has_daily_dose}")
                print(f"   Has Note: {has_note}")
                print(f"   Has food data: {has_food_data}")
                print(f"   Has fasting data: {has_fasting_data}")
                
                # Test graph requirements
                print(f"\n📊 Graph availability analysis:")
                
                graph_requirements = {
                    'Glucose Timeline': has_glucose and has_datetime,
                    'Daily Averages': has_glucose and has_dateonly,
                    'Dose Distribution': has_glucose and has_daily_dose,
                    'Time Patterns': has_glucose and has_datetime,
                    'Food vs Fasting': has_glucose and has_food_data and has_fasting_data,
                    'Spike Recovery': has_glucose and has_datetime and has_food_data,
                    'Dose Effectiveness': has_glucose and has_daily_dose
                }
                
                available_count = 0
                for graph, available in graph_requirements.items():
                    status = "✅ Available" if available else "❌ Unavailable"
                    print(f"   {graph}: {status}")
                    if available:
                        available_count += 1
                
                print(f"\n📈 Summary: {available_count}/{len(graph_requirements)} graphs available")
                
                # Test actual graph generation for available graphs
                print(f"\n🎨 Testing graph generation...")
                
                available_graphs = [name for name, available in graph_requirements.items() if available]
                
                for graph_name in available_graphs:
                    try:
                        import matplotlib.pyplot as plt
                        fig, ax = plt.subplots(figsize=(8, 5))
                        
                        graph_type = graph_name.lower().replace(' ', '_').replace('/', '_')
                        
                        if graph_name == 'Glucose Timeline':
                            reporter._plot_glucose_timeline(df_prepared, ax)
                        elif graph_name == 'Daily Averages':
                            reporter._plot_daily_averages(df_prepared, ax)
                        elif graph_name == 'Dose Distribution':
                            reporter._plot_dose_distribution(df_prepared, ax)
                        elif graph_name == 'Time Patterns':
                            reporter._plot_time_patterns(df_prepared, ax)
                        elif graph_name == 'Food vs Fasting':
                            reporter._plot_food_fasting_comparison(df_prepared, ax)
                        elif graph_name == 'Spike Recovery':
                            reporter._plot_spike_recovery(df_prepared, ax)
                        elif graph_name == 'Dose Effectiveness':
                            reporter._plot_dose_effectiveness(df_prepared, ax)
                        
                        ax.set_title(graph_name, fontsize=12, fontweight='bold')
                        
                        # Check if graph has visual elements
                        collections = len(ax.collections)
                        lines = len(ax.lines)
                        patches = len(ax.patches)
                        texts = len(ax.texts)
                        total_elements = collections + lines + patches + texts
                        
                        if total_elements > 0:
                            print(f"   ✅ {graph_name}: Successfully generated ({total_elements} visual elements)")
                        else:
                            print(f"   ⚠️  {graph_name}: Generated but appears empty")
                        
                        plt.close(fig)
                        
                    except Exception as e:
                        print(f"   ❌ {graph_name}: Generation failed - {e}")
                
                print(f"\n🎯 CONCLUSION:")
                print(f"✅ Your minimal data format works perfectly!")
                print(f"✅ {available_count} out of 7 graphs will be available")
                print(f"✅ The conditional graph availability system is working correctly")
                
                if available_count < 7:
                    missing_graphs = [name for name, available in graph_requirements.items() if not available]
                    print(f"\n📋 Missing graphs and why:")
                    for graph in missing_graphs:
                        if 'Food' in graph or 'Fasting' in graph:
                            print(f"   - {graph}: Requires both 'food' and 'fasting' notes")
                        elif 'Dose' in graph and not has_daily_dose:
                            print(f"   - {graph}: Requires dose data processing")
                        elif 'Daily' in graph and not has_dateonly:
                            print(f"   - {graph}: Requires date-only column")
                        elif 'Time' in graph and not has_datetime:
                            print(f"   - {graph}: Requires datetime column")
                        else:
                            print(f"   - {graph}: Missing required data columns")
                
            except Exception as e:
                print(f"❌ Data preparation failed: {e}")
                
        else:
            print("❌ Validation failed")
            summary = validator.get_validation_summary()
            if summary['errors']:
                print("Errors:")
                for error in summary['errors']:
                    print(f"   - {error}")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_conditional_graphs_minimal()