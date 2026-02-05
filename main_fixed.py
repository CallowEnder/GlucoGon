#!/usr/bin/env python3
"""
Glucose Monitoring Application - Fixed Version
A comprehensive tool for analyzing glucose monitoring data with clinical-grade reporting
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from gui_fixed import GlucoseApp

def main():
    """Main entry point for the Glucose Monitoring Application"""
    print("🚀 Starting Glucose Monitoring Application (Fixed Version)")
    print("=" * 60)
    print("This version includes:")
    print("✅ Proper threading for GUI responsiveness")
    print("✅ Working progress bar animation")
    print("✅ Correct button state management")
    print("✅ Background processing without freezing")
    print("=" * 60)
    
    app = GlucoseApp()
    app.run()

if __name__ == "__main__":
    main()