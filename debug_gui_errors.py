#!/usr/bin/env python3
"""
Debug GUI graph preview errors to understand why only 2 graphs work
"""

import os
import sys
import tkinter as tk
from tkinter import ttk
import traceback
import io
import contextlib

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

def test_gui_graph_preview_with_errors():
    """Test graph preview exactly like the GUI does, but with detailed error capture"""
    print("🔍 Testing GUI Graph Preview with Detailed Error Capture")
    print("=" * 70)
    
    # Create test data
    print("Creating test data...")
    df = create_test_data()
    print(f"Created test data with {len(df)} readings")
    
    # Prepare data
    reporter = ClinicallyEnhancedReporter()
    df_prepared = reporter.prepare_data(df)
    
    print(f"After preparation: {len(df_prepared)} readings")
    print(f"Available columns: {list(df_prepared.columns)}")
    
    # Create GUI window exactly like the real application
    root = tk.Tk()
    root.title("GUI Graph Preview Error Debug")
    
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
    
    # Graph canvas
    graph_canvas_frame = ttk.Frame(graph_frame)
    graph_canvas_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
    graph_frame.rowconfigure(1, weight=1)
    
    # Error log text widget
    error_frame = ttk.Frame(graph_frame)
    error_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)
    
    error_text = tk.Text(error_frame, height=10, width=80, wrap=tk.WORD)
    error_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    
    error_scrollbar = ttk.Scrollbar(error_frame, orient=tk.VERTICAL, command=error_text.yview)
    error_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    error_text.configure(yscrollcommand=error_scrollbar.set)
    
    def log_error(message):
        """Log error message to text widget"""
        error_text.insert(tk.END, message + "\n")
        error_text.see(tk.END)
        print(message)  # Also print to console
    
    def update_preview():
        """Update graph preview exactly like the GUI does, with detailed error capture"""
        # Clear previous graph
        for widget in graph_canvas_frame.winfo_children():
            widget.destroy()
        
        # Clear error log
        error_text.delete(1.0, tk.END)
        
        graph_type = current_graph_var.get()
        log_error(f"\n{'='*60}")
        log_error(f"🧪 Testing {graph_type} graph...")
        log_error(f"{'='*60}")
        
        try:
            # Capture any matplotlib backend warnings
            import warnings
            warnings.filterwarnings('default')
            
            # Create figure exactly like the GUI
            log_error("Creating matplotlib figure...")
            fig, ax = plt.subplots(figsize=(10, 6))
            log_error(f"Figure created: {fig}")
            log_error(f"Axes created: {ax}")
            
            # Test the plotting function
            log_error(f"Calling reporter._plot_{graph_type}...")
            
            # Capture any output from the plotting function
            f = io.StringIO()
            with contextlib.redirect_stdout(f), contextlib.redirect_stderr(f):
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
            
            captured_output = f.getvalue()
            if captured_output:
                log_error(f"Function output: {captured_output}")
            
            log_error("Plotting function completed successfully")
            
            # Check if plot has visual elements
            collections = len(ax.collections)
            lines = len(ax.lines)
            patches = len(ax.patches)
            texts = len(ax.texts)
            
            log_error(f"Visual elements - Collections: {collections}, Lines: {lines}, Patches: {patches}, Texts: {texts}")
            
            if collections + lines + patches + texts == 0:
                log_error("⚠️  WARNING: No visual elements detected in plot!")
            
            # Set title
            ax.set_title(graph_type.replace('_', ' ').title(), fontsize=14)
            
            # Embed in tkinter exactly like the GUI
            log_error("Creating FigureCanvasTkAgg...")
            canvas = FigureCanvasTkAgg(fig, master=graph_canvas_frame)
            log_error("Drawing canvas...")
            canvas.draw()
            
            # Create canvas frame
            canvas_frame = ttk.Frame(graph_canvas_frame)
            canvas_frame.pack(fill=tk.BOTH, expand=True)
            
            # Pack canvas
            canvas.get_tk_widget().pack(in_=canvas_frame, side=tk.TOP, fill=tk.BOTH, expand=True)
            
            # Add toolbar
            log_error("Creating NavigationToolbar2Tk...")
            toolbar = NavigationToolbar2Tk(canvas, canvas_frame)
            toolbar.update()
            toolbar.pack(in_=canvas_frame, side=tk.BOTTOM, fill=tk.X, padx=5, pady=2)
            
            log_error(f"✅ {graph_type} - SUCCESS - Graph displayed successfully!")
            
        except Exception as e:
            log_error(f"❌ {graph_type} - FAILED")
            log_error(f"Error type: {type(e).__name__}")
            log_error(f"Error message: {str(e)}")
            log_error("Full traceback:")
            
            # Capture full traceback
            tb_output = io.StringIO()
            traceback.print_exc(file=tb_output)
            log_error(tb_output.getvalue())
            
            # Show error in GUI
            error_label = ttk.Label(graph_canvas_frame, 
                                   text=f"Error: {str(e)}",
                                   foreground="red", wraplength=600)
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
            root.after(2000)  # Wait 2 seconds between graphs
    
    # Initial test
    update_preview()
    
    print("\n" + "="*70)
    print("✅ GUI Graph Preview Debug Window Created!")
    print("✅ This window replicates the exact GUI behavior")
    print("✅ Detailed error messages will appear in the text area below")
    print("✅ Use radio buttons to test individual graphs")
    print("✅ Click 'Test All Graphs' to test all graphs automatically")
    print("="*70)
    
    # Run the GUI
    root.mainloop()

if __name__ == "__main__":
    test_gui_graph_preview_with_errors()