#!/usr/bin/env python3
"""
Test graph preview functionality
"""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from clinically_enhanced_reporter import ClinicallyEnhancedReporter

def create_test_data():
    """Create sample glucose data for testing"""
    # Create sample data
    dates = pd.date_range(start='2025-01-01', end='2025-01-31', freq='6h')
    
    # Create glucose readings with some variation
    np.random.seed(42)  # For reproducible results
    glucose_values = np.random.normal(8.5, 2.5, len(dates))
    glucose_values = np.clip(glucose_values, 3.0, 20.0)  # Keep in reasonable range
    
    # Create dose data (0-3 doses per day)
    doses = np.random.choice([0, 1, 2, 3], len(dates))
    
    # Add some food/fasting notes
    notes = np.random.choice(['food', 'fast', None], len(dates), p=[0.3, 0.4, 0.3])
    
    df = pd.DataFrame({
        'DateTime': dates,
        'GlucoseA': glucose_values,
        'Dose': doses,
        'Note': notes
    })
    
    return df

def test_all_graph_functions():
    """Test all graph plotting functions individually"""
    print("🧪 Testing All Graph Preview Functions")
    print("=" * 60)
    
    # Create test data
    print("Creating test data...")
    df = create_test_data()
    print(f"Created test data with {len(df)} readings")
    
    # Prepare data
    reporter = ClinicallyEnhancedReporter()
    df_prepared = reporter.prepare_data(df)
    
    # Test each graph function
    graph_functions = [
        ('timeline', 'Glucose Timeline', reporter._plot_glucose_timeline),
        ('daily_averages', 'Daily Averages', reporter._plot_daily_averages),
        ('dose_distribution', 'Dose Distribution', reporter._plot_dose_distribution),
        ('time_patterns', 'Time Patterns', reporter._plot_time_patterns),
        ('food_fasting', 'Food vs Fasting', reporter._plot_food_fasting_comparison),
        ('spike_recovery', 'Spike Recovery', reporter._plot_spike_recovery),
        ('dose_effectiveness', 'Dose Effectiveness', reporter._plot_dose_effectiveness)
    ]
    
    import matplotlib.pyplot as plt
    
    for graph_key, graph_name, plot_func in graph_functions:
        print(f"\n1️⃣ Testing {graph_name}...")
        try:
            fig, ax = plt.subplots(figsize=(10, 6))
            plot_func(df_prepared, ax)
            ax.set_title(graph_name, fontsize=14)
            plt.close(fig)
            print(f"✅ {graph_name} - SUCCESS")
            
        except Exception as e:
            print(f"❌ {graph_name} - FAILED: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n" + "=" * 60)
    print("✅ All graph functions tested!")

if __name__ == "__main__":
    test_all_graph_functions()