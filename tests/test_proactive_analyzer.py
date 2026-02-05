#!/usr/bin/env python3
"""
Test suite for the proactive CSV analyzer
"""

import pytest
import pandas as pd
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from proactive_csv_analyzer import ProactiveCSVAnalyzer

class TestProactiveCSVAnalyzer:
    """Test cases for ProactiveCSVAnalyzer"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.analyzer = ProactiveCSVAnalyzer()
    
    def test_analyze_dataframe_valid_data(self):
        """Test analysis with valid data"""
        test_data = {
            'DateTime': ['2024-01-01 08:00', '2024-01-01 12:00', '2024-01-01 18:00'],
            'GlucoseA': [120, 140, 110],
            'Dose': [10, 0, 15],
            'Note': ['fasting', 'food lunch', 'food dinner']
        }
        
        df = pd.DataFrame(test_data)
        analysis = self.analyzer.analyze_dataframe(df, "test_data.csv")
        
        assert analysis['status'] == 'success'
        assert analysis['file_path'] == "test_data.csv"
        assert analysis['basic_info']['total_rows'] == 3
        assert analysis['basic_info']['total_columns'] == 4
        
        # Check data quality
        assert analysis['data_quality']['overall_score'] > 0
        assert analysis['data_quality']['completeness'] == 100.0
        
        # Check graph availability
        available_graphs = sum(1 for g in analysis['graph_availability'].values() if g['available'])
        assert available_graphs > 0
        
        # Check recommendations
        assert len(analysis['recommendations']) > 0
    
    def test_analyze_dataframe_date_only_format(self):
        """Test analysis with date-only format (user's format)"""
        test_data = {
            'Date': ['2024-01-01', '2024-01-02', '2024-01-03'],
            'Glucose': [120, 140, 110],
            'Dose': [10, 0, 15],
            'Note': ['fasting', 'food lunch', 'food dinner']
        }
        
        df = pd.DataFrame(test_data)
        analysis = self.analyzer.analyze_dataframe(df, "user_format.csv")
        
        assert analysis['status'] == 'success'
        assert analysis['basic_info']['total_rows'] == 3
        
        # Check graph availability - should have some available graphs
        available_graphs = sum(1 for g in analysis['graph_availability'].values() if g['available'])
        assert available_graphs > 0
        
        # Should identify time-based graphs as unavailable
        time_patterns = analysis['graph_availability']['Time Patterns']
        assert not time_patterns['available']
        assert 'Time information' in time_patterns['reason']
    
    def test_analyze_dataframe_minimal_data(self):
        """Test analysis with minimal data"""
        test_data = {
            'Date': ['2024-01-01'],
            'Glucose': [120]
        }
        
        df = pd.DataFrame(test_data)
        analysis = self.analyzer.analyze_dataframe(df, "minimal_data.csv")
        
        assert analysis['status'] == 'success'
        assert analysis['basic_info']['total_rows'] == 1
        
        # Should provide recommendations for more data
        recommendations = analysis['recommendations']
        assert any('more readings' in rec.lower() for rec in recommendations)
    
    def test_analyze_dataframe_empty_data(self):
        """Test analysis with empty data"""
        test_data = {
            'Date': [],
            'Glucose': []
        }
        
        df = pd.DataFrame(test_data)
        analysis = self.analyzer.analyze_dataframe(df, "empty_data.csv")
        
        assert analysis['status'] == 'success'
        assert analysis['basic_info']['total_rows'] == 0
    
    def test_analyze_dataframe_invalid_glucose_values(self):
        """Test analysis with invalid glucose values"""
        test_data = {
            'DateTime': ['2024-01-01 08:00', '2024-01-01 12:00'],
            'GlucoseA': [1.0, 100.0],  # One very low, one normal
            'Dose': [10, 0],
            'Note': ['fasting', 'food lunch']
        }
        
        df = pd.DataFrame(test_data)
        analysis = self.analyzer.analyze_dataframe(df, "invalid_glucose.csv")
        
        assert analysis['status'] == 'success'
        
        # Should detect invalid glucose values
        quality_issues = analysis['data_quality']['issues']
        assert any('outside normal range' in issue for issue in quality_issues)
    
    def test_analyze_dataframe_future_dates(self):
        """Test analysis with future dates"""
        test_data = {
            'DateTime': ['2027-01-01 08:00', '2024-01-01 12:00'],  # One future date (2027)
            'GlucoseA': [120, 140],
            'Dose': [10, 0],
            'Note': ['fasting', 'food lunch']
        }
        
        df = pd.DataFrame(test_data)
        analysis = self.analyzer.analyze_dataframe(df, "future_dates.csv")
        
        assert analysis['status'] == 'success'
        
        # Should detect future dates
        quality_issues = analysis['data_quality']['issues']
        assert any('future dates' in issue for issue in quality_issues)
    
    def test_generate_user_friendly_report(self):
        """Test user-friendly report generation"""
        test_data = {
            'DateTime': ['2024-01-01 08:00', '2024-01-01 12:00'],
            'GlucoseA': [120, 140],
            'Dose': [10, 0],
            'Note': ['fasting', 'food lunch']
        }
        
        df = pd.DataFrame(test_data)
        analysis = self.analyzer.analyze_dataframe(df, "test_report.csv")
        report = self.analyzer.generate_user_friendly_report(analysis)
        
        # Check that report contains expected sections
        assert "CSV File Analysis Report" in report
        assert "Data Quality Summary" in report
        assert "Graph Availability" in report
        assert "Recommendations" in report
        
        # Check for emoji indicators
        assert "📊" in report  # Data quality indicator
        assert "🔍" in report  # Analysis indicator
        assert "📈" in report  # Graph availability indicator
        assert "💡" in report  # Recommendations indicator
    
    def test_analyze_csv_file_nonexistent(self):
        """Test analysis with non-existent file"""
        analysis = self.analyzer.analyze_csv_file("nonexistent_file.csv")
        
        assert analysis['status'] == 'error'
        assert 'error_message' in analysis
        assert len(analysis['recommendations']) > 0
    
    def test_column_detection_functions(self):
        """Test column detection functions"""
        test_data = {
            'MyDate': ['2024-01-01'],
            'BloodSugar': [120],
            'MedicationDose': [10],
            'Comments': ['test']
        }
        
        df = pd.DataFrame(test_data)
        
        # Test column detection
        datetime_col = self.analyzer._find_datetime_column(df.columns.tolist())
        glucose_col = self.analyzer._find_glucose_column(df.columns.tolist())
        dose_col = self.analyzer._find_dose_column(df.columns.tolist())
        note_col = self.analyzer._find_note_column(df.columns.tolist())
        
        assert datetime_col == 'MyDate'
        assert glucose_col == 'BloodSugar'
        assert dose_col == 'MedicationDose'
        assert note_col == 'Comments'
    
    def test_graph_requirements_structure(self):
        """Test that graph requirements are properly structured"""
        requirements = self.analyzer.graph_requirements
        
        assert len(requirements) == 7  # Should have 7 graph types
        
        for graph_name, req in requirements.items():
            assert 'required_columns' in req
            assert 'description' in req
            assert 'data_type' in req
            assert 'min_readings' in req
            assert isinstance(req['min_readings'], int)
            assert req['min_readings'] > 0

if __name__ == "__main__":
    pytest.main([__file__, "-v"])