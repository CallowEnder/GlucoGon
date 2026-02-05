#!/usr/bin/env python3
"""
Simple GUI test to check progress bar and button functionality
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time

def test_simple_gui():
    """Test simple GUI functionality"""
    
    def simulate_loading():
        """Simulate the loading process"""
        print("Starting loading simulation...")
        
        # Start progress bar
        progress_var.start()
        status_var.set("Loading data...")
        
        # Simulate loading time
        time.sleep(2)
        
        # Stop progress bar
        progress_var.stop()
        status_var.set("Loading complete!")
        
        # Enable buttons
        enable_buttons()
        print("Loading simulation complete!")
    
    def enable_buttons():
        """Enable the analysis buttons"""
        quick_button.config(state='normal')
        clinical_button.config(state='normal')
        spike_button.config(state='normal')
        export_button.config(state='normal')
        print("Buttons enabled!")
    
    def start_loading():
        """Start the loading process in a separate thread"""
        print("Start button clicked!")
        # Disable buttons during loading
        quick_button.config(state='disabled')
        clinical_button.config(state='disabled')
        spike_button.config(state='disabled')
        export_button.config(state='disabled')
        
        # Start loading in separate thread
        thread = threading.Thread(target=simulate_loading)
        thread.daemon = True
        thread.start()
    
    # Create main window
    root = tk.Tk()
    root.title("Simple GUI Test")
    root.geometry("600x400")
    
    # Create widgets
    main_frame = ttk.Frame(root, padding="10")
    main_frame.pack(fill=tk.BOTH, expand=True)
    
    # Title
    title_label = ttk.Label(main_frame, text="GUI Functionality Test", 
                           font=('Arial', 14, 'bold'))
    title_label.pack(pady=10)
    
    # Test button
    start_button = ttk.Button(main_frame, text="Start Loading Test", 
                             command=start_loading)
    start_button.pack(pady=10)
    
    # Progress bar
    progress_var = tk.DoubleVar()
    progress_bar = ttk.Progressbar(main_frame, variable=progress_var, 
                                  mode='indeterminate', length=300)
    progress_bar.pack(pady=10)
    
    # Status label
    status_var = tk.StringVar()
    status_var.set("Ready to test")
    status_label = ttk.Label(main_frame, textvariable=status_var, 
                            relief=tk.SUNKEN, width=50)
    status_label.pack(pady=10)
    
    # Analysis buttons frame
    button_frame = ttk.LabelFrame(main_frame, text="Analysis Buttons", padding="10")
    button_frame.pack(pady=10, fill=tk.X)
    
    # Analysis buttons (initially disabled)
    quick_button = ttk.Button(button_frame, text="Quick Analysis", 
                             state='disabled', command=lambda: messagebox.showinfo("Test", "Quick Analysis clicked!"))
    quick_button.pack(side=tk.LEFT, padx=5)
    
    clinical_button = ttk.Button(button_frame, text="Clinical Report", 
                                state='disabled', command=lambda: messagebox.showinfo("Test", "Clinical Report clicked!"))
    clinical_button.pack(side=tk.LEFT, padx=5)
    
    spike_button = ttk.Button(button_frame, text="Spike Analysis", 
                             state='disabled', command=lambda: messagebox.showinfo("Test", "Spike Analysis clicked!"))
    spike_button.pack(side=tk.LEFT, padx=5)
    
    export_button = ttk.Button(button_frame, text="Export Results", 
                              state='disabled', command=lambda: messagebox.showinfo("Test", "Export clicked!"))
    export_button.pack(side=tk.LEFT, padx=5)
    
    # Instructions
    instructions = ttk.Label(main_frame, text="Click 'Start Loading Test' to simulate the loading process.\n"
                                            "The progress bar should animate and buttons should enable after 2 seconds.",
                           wraplength=500, justify=tk.CENTER)
    instructions.pack(pady=10)
    
    print("GUI created successfully!")
    print("Click the Start button to test the functionality...")
    
    # Start the GUI
    root.mainloop()

if __name__ == "__main__":
    print("🧪 Testing Simple GUI Functionality")
    print("=" * 40)
    print("This will test:")
    print("1. Progress bar animation")
    print("2. Button state changes")
    print("3. Status updates")
    print("4. Threading for background operations")
    print("=" * 40)
    test_simple_gui()