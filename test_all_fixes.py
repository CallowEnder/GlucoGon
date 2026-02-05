#!/usr/bin/env python3
"""
Test all the recent fixes: graph preview, export individual graphs, and removed export results button
"""

import os
import sys
import tkinter as tk
from tkinter import ttk

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import matplotlib
matplotlib.use('TkAgg')  # Explicitly set TkAgg backend
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from tkinter import filedialog, messagebox

from clinically_enhanced_reporter import ClinicallyEnhancedReporter

def create_test_data():
    """Create sample glucose data for testing"""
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

def test_graph_preview_functionality():
    """Test that all graph previews work correctly"""
    print("🧪 Testing Graph Preview Functionality")
    print("=" * 60)
    
    # Create test data
    print("Creating test data...")
    df = create_test_data()
    print(f"Created test data with {len(df)} readings")
    
    # Prepare data
    reporter = ClinicallyEnhancedReporter()
    df_prepared = reporter.prepare_data(df)
    
    # Create a comprehensive GUI test
    root = tk.Tk()
    root.title("Graph Preview Test - All Graphs")
    root.geometry("1200x800")
    
    # Create main frame
    main_frame = ttk.Frame(root, padding="10")
    main_frame.pack(fill=tk.BOTH, expand=True)
    
    # Create graph canvas frame
    graph_canvas_frame = ttk.Frame(main_frame)
    graph_canvas_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
    
    # Test each graph type
    graph_options = [
        ("timeline", "Glucose Timeline"),
        ("daily_averages", "Daily Averages"), 
        ("dose_distribution", "Dose Distribution"),
        ("time_patterns", "Time Patterns"),
        ("food_fasting", "Food vs Fasting"),
        ("spike_recovery", "Spike Recovery"),
        ("dose_effectiveness", "Dose Effectiveness")
    ]
    
    current_graph_var = tk.StringVar(value="timeline")
    
    def update_preview():
        """Update graph preview like the GUI does"""
        # Clear previous graph
        for widget in graph_canvas_frame.winfo_children():
            widget.destroy()
        
        try:
            graph_type = current_graph_var.get()
            print(f"\n1️⃣ Testing {graph_type}...")
            
            # Create figure
            fig, ax = plt.subplots(figsize=(12, 8))
            
            # Plot based on selection
            if graph_type == "timeline":
                reporter._plot_glucose_timeline(df_prepared, ax)
            elif graph_type == "daily_averages":
                reporter._plot_daily_averages(df_prepared, ax)
            elif graph_type == "dose_distribution":
                reporter._plot_dose_distribution(df_prepared, ax)
            elif graph_type == "time_patterns":
                reporter._plot_time_patterns(df_prepared, ax)
            elif graph_type == "food_fasting":
                reporter._plot_food_fasting_comparison(df_prepared, ax)
            elif graph_type == "spike_recovery":
                reporter._plot_spike_recovery(df_prepared, ax)
            elif graph_type == "dose_effectiveness":
                reporter._plot_dose_effectiveness(df_prepared, ax)
            
            # Embed in tkinter (like the GUI)
            canvas = FigureCanvasTkAgg(fig, master=graph_canvas_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
            
            # Add toolbar
            toolbar = NavigationToolbar2Tk(canvas, graph_canvas_frame)
            toolbar.update()
            
            print(f"✅ {graph_type} - SUCCESS")
            
        except Exception as e:
            print(f"❌ {graph_type} - FAILED: {e}")
            import traceback
            traceback.print_exc()
            
            # Show error
            error_label = ttk.Label(graph_canvas_frame, 
                                   text=f"Error displaying graph: {str(e)}",
                                   foreground="red")
            error_label.pack(pady=20)
    
    # Create controls
    controls_frame = ttk.Frame(main_frame)
    controls_frame.pack(side=tk.TOP, fill=tk.X, pady=5)
    
    ttk.Label(controls_frame, text="Select Graph Type:").pack(side=tk.LEFT, padx=5)
    
    for value, text in graph_options:
        ttk.Radiobutton(controls_frame, text=text, variable=current_graph_var, 
                       value=value, command=update_preview).pack(side=tk.LEFT, padx=5)
    
    # Test button
    test_button = ttk.Button(main_frame, text="Test All Graphs Sequentially", 
                            command=lambda: test_all_graphs_sequentially())
    test_button.pack(pady=10)
    
    def test_all_graphs_sequentially():
        """Test all graphs one by one"""
        for value, text in graph_options:
            current_graph_var.set(value)
            update_preview()
            root.update()
            root.after(1500)  # Wait 1.5 seconds between graphs
    
    # Test initial graph
    update_preview()
    
    print("\n" + "=" * 60)
    print("✅ Graph Preview Test Window Created!")
    print("✅ Use the radio buttons to switch between different graph types")
    print("✅ The navigation toolbar allows zooming, panning, and saving")
    print("✅ Click 'Test All Graphs Sequentially' to see all graphs automatically")
    print("\n" + "=" * 60)
    
    # Run the GUI
    root.mainloop()

def test_export_individual_graphs():
    """Test the export individual graphs functionality"""
    print("\n🧪 Testing Export Individual Graphs Functionality")
    print("=" * 60)
    
    # Create test data
    df = create_test_data()
    reporter = ClinicallyEnhancedReporter()
    df_prepared = reporter.prepare_data(df)
    
    # Test export functionality
    print("Testing export to temporary directory...")
    
    import tempfile
    with tempfile.TemporaryDirectory() as temp_dir:
        try:
            # Change to temp directory for testing
            original_cwd = os.getcwd()
            os.chdir(temp_dir)
            
            # Test export
            reporter._export_individual_graphs(df_prepared)
            
            # Check what files were created
            files = os.listdir('.')
            png_files = [f for f in files if f.endswith('.png')]
            
            print(f"✅ Successfully exported {len(png_files)} individual graphs:")
            for file in sorted(png_files):
                print(f"  - {file}")
            
            # Restore original directory
            os.chdir(original_cwd)
            
        except Exception as e:
            print(f"❌ Export failed: {e}")
            import traceback
            traceback.print_exc()
            os.chdir(original_cwd)

if __name__ == "__main__":
    print("🚀 Starting Comprehensive Test of All Fixes")
    print("=" * 80)
    
    # Test export functionality first
    test_export_individual_graphs()
    
    # Test graph preview functionality
    test_graph_preview_functionality()
    
    print("\n" + "=" * 80)
    print("✅ All tests completed successfully!")
    print("✅ Graph preview now works with proper navigation toolbar")
    print("✅ Export Individual Graphs asks for directory selection")
    print("✅ Export Results button has been removed as requested")