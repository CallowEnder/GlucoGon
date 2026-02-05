#!/usr/bin/env python3
"""
Debug future dates detection
"""

import pandas as pd
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from proactive_csv_analyzer import ProactiveCSVAnalyzer

def debug_future_dates():
    """Debug future dates detection"""
    
    analyzer = ProactiveCSVAnalyzer()
    
    test_data = {
        'DateTime': ['2025-01-01 08:00', '2024-01-01 12:00'],  # One future date
        'GlucoseA': [120, 140],
        'Dose': [10, 0],
        'Note': ['fasting', 'food lunch']
    }
    
    df = pd.DataFrame(test_data)
    print("Test data:")
    print(df)
    print()
    
    analysis = analyzer.analyze_dataframe(df, "future_dates.csv")
    
    print("Analysis results:")
    print(f"Status: {analysis['status']}")
    print(f"Data Quality Score: {analysis['data_quality']['overall_score']}")
    print()
    
    print("Quality issues:")
    for issue in analysis['data_quality']['issues']:
        print(f"  - {issue}")
    print()
    
    print("DateTime column analysis:")
    datetime_col = analyzer._find_datetime_column(df.columns.tolist())
    print(f"Detected DateTime column: {datetime_col}")
    
    if datetime_col:
        datetime_values = pd.to_datetime(df[datetime_col], errors='coerce')
        print(f"Parsed datetime values: {datetime_values}")
        
        now = pd.Timestamp.now()
        print(f"Current time: {now}")
        
        future_dates = datetime_values > now
        print(f"Future dates detection: {future_dates}")
        print(f"Number of future dates: {future_dates.sum()}")
        
        very_old_dates = datetime_values < pd.Timestamp('2020-01-01')
        print(f"Very old dates detection: {very_old_dates}")
        print(f"Number of very old dates: {very_old_dates.sum()}")

if __name__ == "__main__":
    debug_future_dates()