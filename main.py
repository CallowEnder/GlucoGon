#!/usr/bin/env python3
"""
Glucose Monitoring Application
A comprehensive tool for analyzing glucose monitoring data with clinical-grade reporting
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from gui import GlucoseApp

def main():
    """Main entry point for the Glucose Monitoring Application"""
    app = GlucoseApp()
    app.run()

if __name__ == "__main__":
    main()