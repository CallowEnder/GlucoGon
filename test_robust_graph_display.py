#!/usr/bin/env python3
"""
Test robust graph display in tkinter with proper threading and visibility
"""

import os
import sys
import tkinter as tk
from tkinter import ttk
import threading
import time

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Set matplotlib backend BEFORE importing pyplot
import matplotlib
matplotlib.use('TkAgg')  # Use TkAgg for tkinter integration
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

def test_robust_graph_display():
    """Test robust graph display with proper tkinter integration"""
    print("🧪 Testing Robust Graph Display with Proper Tkinter Integration")
    print("=" * 70)
    
    # Create test data
    print("Creating test data...")
    df = create_test_data()
    print(f"Created test data with {len(df)} readings")
    
    # Prepare data
    reporter = ClinicallyEnhancedReporter()
    df_prepared = reporter.prepare_data(df)
    
    print(f"After preparation: {len(df_prepared)} readings")
    
    # Create GUI window
    root = tk.Tk()
    root.title("Robust Graph Display Test")
    
    # Get screen info
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    window_width = max(1200, int(screen_width * 0.8))
    window_height = max(700, int(screen_height * 0.8))
    x_position = (screen_width - window_width) // 2
    y_position = (screen_height - window_height) // 2
    
    root.geometry(f"{window_width}x{window_height}+{x_position}+{y_position}")
    root.minsize(1200, 700)
    root.resizable(True, True)
    
    # Create main frame
    main_frame = ttk.Frame(root, padding="10")
    main_frame.pack(fill=tk.BOTH, expand=True)
    
    # Create notebook
    notebook = ttk.Notebook(main_frame)
    notebook.pack(fill=tk.BOTH, expand=True)
    
    # Graph preview tab
    graph_frame = ttk.Frame(notebook, padding="10")
    notebook.add(graph_frame, text="Graph Preview")
    graph_frame.columnconfigure(0, weight=1)
    graph_frame.rowconfigure(1, weight=1)
    
    # Controls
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
    graph_frame.rowconfigure(1, weight=1)
    
    # Status label
    status_label = ttk.Label(graph_frame, text="Ready to display graphs", foreground="blue")
    status_label.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)
    
    # Store references
    current_canvas = None
    current_toolbar = None
    current_figure = None
    
    def display_graph(graph_type):
        """Display graph with proper error handling and visibility"""
        nonlocal current_canvas, current_toolbar, current_figure
        
        try:
            status_label.config(text=f"Generating {graph_type} graph...")
            root.update_idletasks()
            
            # Clear previous graph completely
            if current_canvas:
                current_canvas.get_tk_widget().destroy()
                current_canvas = None
            if current_toolbar:
                current_toolbar.destroy()
                current_toolbar = None
            if current_figure:
                plt.close(current_figure)
                current_figure = None
            
            # Force cleanup
            import gc
            gc.collect()
            
            # Create new figure
            fig, ax = plt.subplots(figsize=(10, 6))
            
            # Generate the graph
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
            
            # Set title
            ax.set_title(graph_type.replace('_', ' ').title(), fontsize=14, fontweight='bold')
            
            # Create robust canvas container
            canvas_container = ttk.Frame(graph_canvas_frame)
            canvas_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            
            # Create the matplotlib canvas
            canvas = FigureCanvasTkAgg(fig, master=canvas_container)
            
            # Force the canvas to draw
            canvas.draw()
            
            # Get the tkinter widget and configure it
            canvas_widget = canvas.get_tk_widget()
            canvas_widget.config(width=800, height=500, bg='white')
            canvas_widget.pack(fill=tk.BOTH, expand=True, side=tk.TOP)
            
            # Add toolbar
            toolbar = NavigationToolbar2Tk(canvas, canvas_container)
            toolbar.update()
            toolbar.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)
            
            # Force update of the entire frame
            graph_canvas_frame.update_idletasks()
            canvas_container.update_idletasks()
            
            # Store references
            current_canvas = canvas
            current_toolbar = toolbar
            current_figure = fig
            
            # Verify the graph has visual elements
            collections = len(ax.collections)
            lines = len(ax.lines)
            patches = len(ax.patches)
            texts = len(ax.texts)
            
            total_elements = collections + lines + patches + texts
            
            if total_elements > 0:
                status_label.config(text=f"✅ {graph_type} graph displayed successfully - Elements: {total_elements}")
                print(f"✅ Successfully displayed {graph_type} graph - Elements: Collections={collections}, Lines={lines}, Patches={patches}, Texts={texts}")
            else:
                status_label.config(text=f"⚠️  {graph_type} graph appears empty")
                print(f"⚠️  {graph_type} graph appears empty")
            
        except Exception as e:
            error_msg = f"❌ Error displaying {graph_type} graph: {str(e)}"
            status_label.config(text=error_msg)
            print(error_msg)
            import traceback
            traceback.print_exc()
            
            # Show error in GUI
            error_label = ttk.Label(graph_canvas_frame, 
                                 text=f"Error: {str(e)}",
                                 foreground="red", wraplength=600)
            error_label.pack(pady=20, padx=20)
    
    def update_preview():
        """Update graph preview"""
        graph_type = current_graph_var.get()
        display_graph(graph_type)
    
    # Add test button
    test_button = ttk.Button(controls_frame, text="Test All Graphs", 
                           command=lambda: test_all_graphs())
    test_button.pack(side=tk.LEFT, padx=20)
    
    def test_all_graphs():
        """Test all graphs sequentially"""
        for value, text in graph_options:
            current_graph_var.set(value)
            display_graph(value)
            root.update()
            time.sleep(1.5)  # Wait 1.5 seconds between graphs
    
    # Set up radio button commands
    for value, text in graph_options:
        ttk.Radiobutton(controls_frame, text=text, variable=current_graph_var, 
                       value=value, command=update_preview).pack(side=tk.LEFT, padx=5)
    
    # Test initial graph
    display_graph("timeline")
    
    print("\n" + "="*70)
    print("✅ Robust Graph Display Test Window Created!")
    print("✅ Proper tkinter/matplotlib integration")
    print("✅ All graphs should be visible with navigation toolbar")
    print("✅ Use radio buttons to switch between graphs")
    print("✅ Click 'Test All Graphs' to test all graphs automatically")
    print("="*70)
    
    # Run the GUI
    root.mainloop()

if __name__ == "__main__":
    test_robust_graph_display()