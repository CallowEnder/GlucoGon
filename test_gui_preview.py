#!/usr/bin/env python3
"""
Test GUI graph preview functionality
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

def test_graph_preview_simulation():
    """Test graph preview like the GUI does"""
    print("🧪 Testing GUI Graph Preview Simulation")
    print("=" * 60)
    
    # Create test data
    print("Creating test data...")
    df = create_test_data()
    print(f"Created test data with {len(df)} readings")
    
    # Prepare data
    reporter = ClinicallyEnhancedReporter()
    df_prepared = reporter.prepare_data(df)
    
    # Create a simple tkinter window to test the preview
    root = tk.Tk()
    root.title("Graph Preview Test")
    root.geometry("800x600")
    
    # Create main frame
    main_frame = ttk.Frame(root, padding="10")
    main_frame.pack(fill=tk.BOTH, expand=True)
    
    # Create graph canvas frame (like in the GUI)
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
            fig, ax = plt.subplots(figsize=(10, 6))
            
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
            canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
            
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
    
    for value, text in graph_options:
        ttk.Radiobutton(controls_frame, text=text, variable=current_graph_var, 
                       value=value, command=update_preview).pack(side=tk.LEFT, padx=5)
    
    # Add test button
    test_button = ttk.Button(main_frame, text="Test All Graphs", 
                            command=lambda: test_all_graphs())
    test_button.pack(pady=10)
    
    def test_all_graphs():
        """Test all graphs sequentially"""
        for value, text in graph_options:
            current_graph_var.set(value)
            update_preview()
            root.update()
            root.after(1000)  # Wait 1 second between graphs
    
    # Test initial graph
    update_preview()
    
    print("✅ GUI preview test window created")
    print("✅ Use the radio buttons to test different graphs")
    print("✅ Click 'Test All Graphs' to test all graphs sequentially")
    
    # Run the GUI
    root.mainloop()

if __name__ == "__main__":
    test_graph_preview_simulation()