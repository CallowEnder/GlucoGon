#!/usr/bin/env python3
"""
Glucose Monitoring Application - Final Fixed Version
A comprehensive tool for analyzing glucose monitoring data with clinical-grade reporting
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from gui_fixed_final import GlucoseApp

def main():
    """Main entry point for the Glucose Monitoring Application"""
    print("🚀 Starting Glucose Monitoring Application (Final Fixed Version)")
    print("=" * 60)
    print("This version includes:")
    print("✅ Fixed progress bar animation")
    print("✅ Proper threading for GUI responsiveness")
    print("✅ Correct button state management")
    print("✅ No more GUI hanging during operations")
    print("=" * 60)
    
    try:
        app = GlucoseApp()
        app.run()
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()