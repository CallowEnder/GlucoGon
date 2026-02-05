#!/usr/bin/env python3
"""
Enhanced Glucose Monitoring Application with Output Directory Control
A comprehensive tool for analyzing glucose monitoring data with user-controlled output locations
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from enhanced_gui_with_output_control import EnhancedGlucoseAppWithOutputControl

def main():
    """Main entry point for the Enhanced Glucose Monitoring Application with Output Control"""
    print("🚀 Starting Enhanced Glucose Monitoring Application with Output Directory Control")
    print("=" * 80)
    print("This enhanced version includes:")
    print("✅ User-controlled output directory selection")
    print("✅ Fixed spike recovery analysis - now shows ALL recovery points")
    print("✅ Improved graph layout and readability")
    print("✅ Individual graph export for screenshot/print capability")
    print("✅ Enhanced clinical recommendations with detailed KPIs")
    print("✅ Interactive graph preview with multiple visualization options")
    print("✅ Modal value calculation and clinical significance")
    print("✅ Better axis scaling and reduced graph compression")
    print("✅ Professional clinical report formatting")
    print("✅ Comprehensive file export options (PDF, CSV, TXT, PNG)")
    print("=" * 80)
    print("📁 Default output directory:", os.getcwd())
    print("📂 You can change the output directory in the application")
    print("=" * 80)
    
    try:
        app = EnhancedGlucoseAppWithOutputControl()
        app.run()
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()