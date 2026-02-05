#!/usr/bin/env python3
"""
Test the GUI validation with the updated validator
"""

import os
import sys
import tkinter as tk
from tkinter import ttk

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from clinically_enhanced_gui import ClinicallyEnhancedGlucoseApp

def test_gui_validation():
    """Test the GUI with the problematic CSV file"""
    
    # Create a simple test window
    root = tk.Tk()
    root.title("Test GUI Validation")
    root.geometry("800x600")
    
    # Create the app
    app = ClinicallyEnhancedGlucoseApp(root)
    
    # Set the file path automatically
    test_file = "C:/Users/ACE/Desktop/Glucose Date _Rose.csv"
    
    if os.path.exists(test_file):
        print(f"✅ Testing with file: {test_file}")
        app.file_path_var.set(test_file)
        
        # Simulate clicking the load button
        print("🔄 Loading and validating file...")
        app.load_and_validate_data()
        
        # Start the GUI event loop
        print("✅ GUI launched - check the validation report in the application")
        root.mainloop()
    else:
        print(f"❌ Test file not found: {test_file}")
        root.destroy()

if __name__ == "__main__":
    test_gui_validation()