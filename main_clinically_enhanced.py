#!/usr/bin/env python3
"""
Clinical Glucose Monitoring - Enhanced
A comprehensive tool for analyzing glucose monitoring data with clinical focus
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from clinically_enhanced_gui import ClinicallyEnhancedGlucoseApp

def main():
    """Main entry point for the Clinical Glucose Monitoring Application"""
    print("🚀 Starting Clinical Glucose Monitoring - Enhanced")
    print("=" * 80)
    print("This clinical version includes:")
    print("✅ Simplified dose labels (No M/MM/MMM clutter)")
    print("✅ Cleaner report layout (removed redundant titles)")
    print("✅ Wider summary tables with abbreviated labels")
    print("✅ ALL recovery points in spike analysis (not just 4)")
    print("✅ Professional individual graph export")
    print("✅ User-controlled output directory selection")
    print("✅ Optimized for clinical review and printing")
    print("=" * 80)
    print("📁 Default output directory:", os.getcwd())
    print("📂 You can change the output directory in the application")
    print("=" * 80)
    
    try:
        app = ClinicallyEnhancedGlucoseApp()
        app.run()
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()