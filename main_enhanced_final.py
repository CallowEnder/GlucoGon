#!/usr/bin/env python3
"""
Enhanced Glucose Monitoring Application - Final Version
A comprehensive tool for analyzing glucose monitoring data with improved visualization
and individual graph export capabilities for clinical reporting
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from enhanced_gui import EnhancedGlucoseApp

def main():
    """Main entry point for the Enhanced Glucose Monitoring Application"""
    print("🚀 Starting Enhanced Glucose Monitoring Application (Final Version)")
    print("=" * 70)
    print("This enhanced version includes:")
    print("✅ Fixed spike recovery analysis - now shows ALL recovery points")
    print("✅ Improved graph layout and readability")
    print("✅ Individual graph export for screenshot/print capability")
    print("✅ Enhanced clinical recommendations with detailed KPIs")
    print("✅ Interactive graph preview with multiple visualization options")
    print("✅ Modal value calculation and clinical significance")
    print("✅ Better axis scaling and reduced graph compression")
    print("✅ Professional clinical report formatting")
    print("=" * 70)
    
    try:
        app = EnhancedGlucoseApp()
        app.run()
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()