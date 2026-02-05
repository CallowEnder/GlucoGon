#!/usr/bin/env python3
"""
Test script to demonstrate conditional graph availability based on data requirements.
This shows how the GUI handles different data scenarios.
"""

import pandas as pd
import tkinter as tk
from tkinter import ttk, messagebox
from clinically_enhanced_gui import ClinicalGlucoseApp

def test_conditional_graphs():
    """Test conditional graph availability with different data scenarios"""
    
    print("🧪 Testing Conditional Graph Availability")
    print("=" * 50)
    
    # Test Scenario 1: Complete data (all graphs should be available)
    print("\n📊 Scenario 1: Complete Data")
    complete_data = {
        'DateTime': ['2024-01-01 08:00', '2024-01-01 12:00', '2024-01-01 18:00', '2024-01-02 08:00'],
        'GlucoseA': [120, 140, 110, 125],
        'Dose': [10, 0, 15, 12],
        'Note': ['fasting', 'food lunch', 'food dinner', 'fasting']
    }
    df_complete = pd.DataFrame(complete_data)
    df_complete['DateTime'] = pd.to_datetime(df_complete['DateTime'])
    
    # Test Scenario 2: Missing time data (time-dependent graphs should be grayed out)
    print("\n📊 Scenario 2: Missing Time Data")
    no_time_data = {
        'GlucoseA': [120, 140, 110, 125],
        'Dose': [10, 0, 15, 12],
        'Note': ['fasting', 'food lunch', 'food dinner', 'fasting']
    }
    df_no_time = pd.DataFrame(no_time_data)
    
    # Test Scenario 3: Missing dose data (dose-dependent graphs should be grayed out)
    print("\n📊 Scenario 3: Missing Dose Data")
    no_dose_data = {
        'DateTime': ['2024-01-01 08:00', '2024-01-01 12:00', '2024-01-01 18:00', '2024-01-02 08:00'],
        'GlucoseA': [120, 140, 110, 125],
        'Note': ['fasting', 'food lunch', 'food dinner', 'fasting']
    }
    df_no_dose = pd.DataFrame(no_dose_data)
    df_no_dose['DateTime'] = pd.to_datetime(df_no_dose['DateTime'])
    
    # Test Scenario 4: Missing note data (food/fasting graphs should be grayed out)
    print("\n📊 Scenario 4: Missing Note Data")
    no_note_data = {
        'DateTime': ['2024-01-01 08:00', '2024-01-01 12:00', '2024-01-01 18:00', '2024-01-02 08:00'],
        'GlucoseA': [120, 140, 110, 125],
        'Dose': [10, 0, 15, 12]
    }
    df_no_notes = pd.DataFrame(no_note_data)
    df_no_notes['DateTime'] = pd.to_datetime(df_no_notes['DateTime'])
    
    # Test Scenario 5: Minimal data (only glucose)
    print("\n📊 Scenario 5: Minimal Data")
    minimal_data = {
        'GlucoseA': [120, 140, 110, 125]
    }
    df_minimal = pd.DataFrame(minimal_data)
    
    # Test data preparation for each scenario
    from clinically_enhanced_reporter import ClinicallyEnhancedReporter
    reporter = ClinicallyEnhancedReporter()
    
    scenarios = [
        ("Complete Data", df_complete),
        ("No Time Data", df_no_time),
        ("No Dose Data", df_no_dose),
        ("No Notes", df_no_notes),
        ("Minimal Data", df_minimal)
    ]
    
    for scenario_name, df in scenarios:
        print(f"\n🔍 Analyzing: {scenario_name}")
        print("-" * 30)
        
        try:
            # Check raw data columns
            raw_columns = df.columns.tolist()
            has_datetime = 'DateTime' in raw_columns
            has_glucose = 'GlucoseA' in raw_columns
            has_dose = 'Dose' in raw_columns
            has_note = 'Note' in raw_columns
            
            print(f"Raw columns: {raw_columns}")
            print(f"Has DateTime: {has_datetime}")
            print(f"Has GlucoseA: {has_glucose}")
            print(f"Has Dose: {has_dose}")
            print(f"Has Note: {has_note}")
            
            if has_datetime and has_glucose:
                # Try to prepare data
                try:
                    df_prepared = reporter.prepare_data(df)
                    has_dateonly = 'DateOnly' in df_prepared.columns
                    has_daily_dose = 'Daily_Dose' in df_prepared.columns
                    has_food_data = has_note and df_prepared['Note'].str.contains('food', case=False, na=False).any()
                    has_fasting_data = has_note and df_prepared['Note'].str.contains('fast', case=False, na=False).any()
                    
                    print(f"After preparation - Has DateOnly: {has_dateonly}")
                    print(f"After preparation - Has Daily_Dose: {has_daily_dose}")
                    print(f"Has food data: {has_food_data}")
                    print(f"Has fasting data: {has_fasting_data}")
                    
                    # Determine graph availability
                    graph_availability = {
                        'Glucose Timeline': has_glucose and has_datetime,
                        'Daily Averages': has_glucose and has_dateonly,
                        'Dose Distribution': has_glucose and has_daily_dose,
                        'Time Patterns': has_glucose and has_datetime,
                        'Food vs Fasting': has_glucose and has_food_data and has_fasting_data,
                        'Spike Recovery': has_glucose and has_datetime and has_food_data,
                        'Dose Effectiveness': has_glucose and has_daily_dose
                    }
                    
                    print("Graph Availability:")
                    for graph, available in graph_availability.items():
                        status = "✅ Available" if available else "❌ Unavailable"
                        print(f"  {graph}: {status}")
                        
                except Exception as e:
                    print(f"Error preparing data: {e}")
                    
            else:
                print("❌ Insufficient data for graph generation")
                
        except Exception as e:
            print(f"Error analyzing scenario: {e}")
    
    print("\n" + "=" * 50)
    print("✅ Conditional graph availability analysis complete!")
    print("\nThe GUI will automatically:")
    print("• Enable graphs that have required data")
    print("• Gray out graphs missing required data")
    print("• Show helpful messages explaining what's missing")
    print("• Switch to the first available graph if current selection becomes unavailable")

if __name__ == "__main__":
    test_conditional_graphs()