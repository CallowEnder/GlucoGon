#!/usr/bin/env python3
"""
Test graph preview sizing and navigation toolbar visibility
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

def test_graph_preview_with_sizing():
    """Test graph preview with proper sizing and navigation toolbar"""
    print("🧪 Testing Graph Preview Sizing and Navigation")
    print("=" * 60)
    
    # Create test data
    print("Creating test data...")
    df = create_test_data()
    print(f"Created test data with {len(df)} readings")
    
    # Prepare data
    reporter = ClinicallyEnhancedReporter()
    df_prepared = reporter.prepare_data(df)
    
    # Create a test window that simulates the actual GUI
    root = tk.Tk()
    root.title("Graph Preview Sizing Test")
    
    # Simulate adaptive sizing like the actual GUI
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    
    # Set window size to 80% of screen size, but not smaller than minimum
    window_width = max(1200, int(screen_width * 0.8))
    window_height = max(700, int(screen_height * 0.8))
    
    # Center the window
    x_position = (screen_width - window_width) // 2
    y_position = (screen_height - window_height) // 2
    
    root.geometry(f"{window_width}x{window_height}+{x_position}+{y_position}")
    root.minsize(1200, 700)
    root.resizable(True, True)
    
    print(f"✅ Window size: {window_width}x{window_height}")
    print(f"✅ Screen size: {screen_width}x{screen_height}")
    
    # Create main frame
    main_frame = ttk.Frame(root, padding="10")
    main_frame.pack(fill=tk.BOTH, expand=True)
    
    # Create notebook like in the actual GUI
    notebook = ttk.Notebook(main_frame)
    notebook.pack(fill=tk.BOTH, expand=True)
    
    # Graph preview tab
    graph_frame = ttk.Frame(notebook, padding="10")
    notebook.add(graph_frame, text="Graph Preview")
    
    # Configure graph frame to expand properly
    graph_frame.columnconfigure(0, weight=1)
    graph_frame.rowconfigure(1, weight=1)  # Graph canvas gets most space
    
    # Graph preview controls using grid
    controls_frame = ttk.Frame(graph_frame)
    controls_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)
    
    ttk.Label(controls_frame, text="Select Graph:").pack(side=tk.LEFT, padx=5)
    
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
    
    for value, text in graph_options:
        ttk.Radiobutton(controls_frame, text=text, variable=current_graph_var, 
                       value=value).pack(side=tk.LEFT, padx=5)
    
    # Graph canvas with proper sizing using grid
    graph_canvas_frame = ttk.Frame(graph_frame)
    graph_canvas_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
    
    # Configure grid weights for proper expansion
    graph_frame.rowconfigure(1, weight=1)  # Graph canvas gets most space
    
    def update_preview():
        """Update graph preview like the GUI does"""
        # Clear previous graph
        for widget in graph_canvas_frame.winfo_children():
            widget.destroy()
        
        try:
            graph_type = current_graph_var.get()
            print(f"\n1️⃣ Testing {graph_type}...")
            
            # Create figure with adaptive sizing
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
            
            # Embed in tkinter with proper layout
            canvas = FigureCanvasTkAgg(fig, master=graph_canvas_frame)
            canvas.draw()
            
            # Create a frame for the canvas and toolbar
            canvas_frame = ttk.Frame(graph_canvas_frame)
            canvas_frame.pack(fill=tk.BOTH, expand=True)
            
            # Pack canvas first (takes most space)
            canvas.get_tk_widget().pack(in_=canvas_frame, side=tk.TOP, fill=tk.BOTH, expand=True)
            
            # Add toolbar below canvas (fixed height)
            toolbar = NavigationToolbar2Tk(canvas, canvas_frame)
            toolbar.update()
            toolbar.pack(in_=canvas_frame, side=tk.BOTTOM, fill=tk.X, padx=5, pady=2)
            
            print(f"✅ {graph_type} - SUCCESS - Navigation toolbar should be visible")
            
        except Exception as e:
            print(f"❌ {graph_type} - FAILED: {e}")
            import traceback
            traceback.print_exc()
            
            # Show error
            error_label = ttk.Label(graph_canvas_frame, 
                                   text=f"Error displaying graph: {str(e)}",
                                   foreground="red")
            error_label.pack(pady=20)
    
    # Add test button
    test_button = ttk.Button(controls_frame, text="Test All Graphs", 
                            command=lambda: test_all_graphs())
    test_button.pack(side=tk.LEFT, padx=20)
    
    def test_all_graphs():
        """Test all graphs sequentially"""
        for value, text in graph_options:
            current_graph_var.set(value)
            update_preview()
            root.update()
            root.after(1500)  # Wait 1.5 seconds between graphs
    
    # Add info label
    info_label = ttk.Label(graph_frame, text="✅ Navigation toolbar should be visible at the bottom of each graph\n✅ Use the toolbar to zoom, pan, and save individual graphs\n✅ Window is resizable for different screen sizes", 
                          foreground="blue", justify=tk.LEFT)
    info_label.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=10)
    
    # Test initial graph
    update_preview()
    
    print("\n" + "=" * 60)
    print("✅ Graph Preview Sizing Test Window Created!")
    print("✅ Window is resizable and adapts to your screen size")
    print("✅ Navigation toolbar should be visible at the bottom")
    print("✅ Use the radio buttons to switch between graphs")
    print("✅ Click 'Test All Graphs' to test all graphs automatically")
    print("\n" + "=" * 60)
    
    # Run the GUI
    root.mainloop()

if __name__ == "__main__":
    test_graph_preview_with_sizing()