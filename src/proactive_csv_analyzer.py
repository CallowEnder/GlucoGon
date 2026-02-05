#!/usr/bin/env python3
"""
Proactive CSV Analysis System
Analyzes user CSV files and provides specific guidance on what data is needed for each graph type.
"""

import pandas as pd
from typing import Dict, List, Tuple, Optional

class ProactiveCSVAnalyzer:
    """Analyzes CSV files and provides graph-specific data requirements"""
    
    def __init__(self):
        self.graph_requirements = {
            'Glucose Timeline': {
                'required_columns': ['DateTime', 'GlucoseA'],
                'description': 'Shows glucose readings over time',
                'data_type': 'continuous_time_series',
                'min_readings': 2
            },
            'Daily Averages': {
                'required_columns': ['DateTime', 'GlucoseA'],
                'description': 'Shows average glucose per day',
                'data_type': 'daily_aggregation',
                'min_readings': 2
            },
            'Dose Distribution': {
                'required_columns': ['DateTime', 'GlucoseA', 'Dose'],
                'description': 'Shows medication dose patterns',
                'data_type': 'dose_analysis',
                'min_readings': 2
            },
            'Time Patterns': {
                'required_columns': ['DateTime', 'GlucoseA'],
                'description': 'Shows glucose patterns by time of day',
                'data_type': 'time_pattern_analysis',
                'min_readings': 3
            },
            'Food vs Fasting': {
                'required_columns': ['DateTime', 'GlucoseA', 'Note'],
                'description': 'Compares glucose after food vs fasting',
                'data_type': 'categorical_comparison',
                'min_readings': 4,
                'note_requirements': ['food', 'fast']
            },
            'Spike Recovery': {
                'required_columns': ['DateTime', 'GlucoseA', 'Note'],
                'description': 'Analyzes glucose spikes and recovery',
                'data_type': 'spike_analysis',
                'min_readings': 3,
                'note_requirements': ['food']
            },
            'Dose Effectiveness': {
                'required_columns': ['DateTime', 'GlucoseA', 'Dose'],
                'description': 'Analyzes medication effectiveness',
                'data_type': 'dose_effectiveness',
                'min_readings': 3
            }
        }
    
    def analyze_csv_file(self, file_path: str) -> Dict:
        """
        Analyze a CSV file and return detailed analysis
        
        Args:
            file_path: Path to the CSV file
            
        Returns:
            Dictionary containing analysis results and recommendations
        """
        try:
            # Try to load the CSV file
            df = pd.read_csv(file_path)
            
            return self.analyze_dataframe(df, file_path)
            
        except Exception as e:
            return {
                'status': 'error',
                'error_message': str(e),
                'recommendations': [
                    f"Error loading CSV file: {str(e)}",
                    "Please check file format and try again"
                ]
            }
    
    def analyze_dataframe(self, df: pd.DataFrame, file_path: str = "unknown") -> Dict:
        """
        Analyze a pandas DataFrame and return detailed analysis
        
        Args:
            df: The pandas DataFrame to analyze
            file_path: Optional file path for reference
            
        Returns:
            Dictionary containing analysis results and recommendations
        """
        analysis = {
            'status': 'success',
            'file_path': file_path,
            'basic_info': {},
            'column_analysis': {},
            'data_quality': {},
            'graph_availability': {},
            'recommendations': []
        }
        
        # Basic information
        analysis['basic_info'] = {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'column_names': list(df.columns),
            'missing_values': df.isnull().sum().to_dict(),
            'memory_usage': df.memory_usage(deep=True).sum()
        }
        
        # Column analysis
        analysis['column_analysis'] = self._analyze_columns(df)
        
        # Data quality assessment
        analysis['data_quality'] = self._assess_data_quality(df)
        
        # Graph availability analysis
        analysis['graph_availability'] = self._analyze_graph_availability(df)
        
        # Generate specific recommendations
        analysis['recommendations'] = self._generate_recommendations(analysis)
        
        return analysis
    
    def _analyze_columns(self, df: pd.DataFrame) -> Dict:
        """Analyze column types and characteristics"""
        column_info = {}
        
        for col in df.columns:
            col_info = {
                'name': col,
                'dtype': str(df[col].dtype),
                'non_null_count': df[col].notna().sum(),
                'null_count': df[col].isna().sum(),
                'unique_values': df[col].nunique(),
                'sample_values': df[col].dropna().head(5).tolist()
            }
            
            # Try to infer column type
            col_info['inferred_type'] = self._infer_column_type(df[col])
            
            column_info[col] = col_info
        
        return column_info
    
    def _infer_column_type(self, series: pd.Series) -> str:
        """Infer the type of data in a column"""
        non_null_values = series.dropna()
        
        if len(non_null_values) == 0:
            return 'empty'
        
        # Check for datetime
        try:
            pd.to_datetime(non_null_values, errors='raise')
            return 'datetime'
        except:
            pass
        
        # Check for numeric
        try:
            pd.to_numeric(non_null_values, errors='raise')
            return 'numeric'
        except:
            pass
        
        # Check for categorical
        if series.nunique() <= 10 and series.nunique() > 1:
            return 'categorical'
        
        # Check for text
        if series.dtype == 'object':
            return 'text'
        
        return 'unknown'
    
    def _assess_data_quality(self, df: pd.DataFrame) -> Dict:
        """Assess overall data quality"""
        quality = {
            'overall_score': 0,
            'completeness': 0,
            'consistency': 0,
            'validity': 0,
            'issues': []
        }
        
        # Completeness (percentage of non-null values)
        total_cells = df.size
        non_null_cells = df.notna().sum().sum()
        quality['completeness'] = (non_null_cells / total_cells) * 100 if total_cells > 0 else 0
        
        # Consistency (check for duplicate rows)
        duplicate_rows = df.duplicated().sum()
        quality['consistency'] = max(0, 100 - (duplicate_rows / len(df)) * 100) if len(df) > 0 else 100
        
        # Validity (check for reasonable data ranges)
        validity_score = 100
        
        # Check glucose values
        glucose_col = self._find_glucose_column(df)
        if glucose_col:
            glucose_values = df[glucose_col].dropna()
            if len(glucose_values) > 0:
                min_glucose = glucose_values.min()
                max_glucose = glucose_values.max()
                
                # Check for reasonable glucose ranges
                if min_glucose < 2.0 or max_glucose > 50.0:
                    validity_score -= 20
                    quality['issues'].append(f"Glucose values outside normal range (2.0-50.0 mmol/L): {min_glucose}-{max_glucose}")
        
        # Check datetime values
        datetime_col = self._find_datetime_column(df)
        if datetime_col:
            try:
                datetime_values = pd.to_datetime(df[datetime_col], errors='coerce')
                future_dates = datetime_values > pd.Timestamp.now()
                if future_dates.any():
                    validity_score -= 10
                    quality['issues'].append(f"Found {future_dates.sum()} future dates")
                
                very_old_dates = datetime_values < pd.Timestamp('2020-01-01')
                if very_old_dates.any():
                    validity_score -= 5
                    quality['issues'].append(f"Found {very_old_dates.sum()} dates before 2020")
            except:
                validity_score -= 15
                quality['issues'].append("Unable to parse datetime values")
        
        quality['validity'] = max(0, validity_score)
        
        # Overall score
        quality['overall_score'] = (quality['completeness'] + quality['consistency'] + quality['validity']) / 3
        
        return quality
    
    def _find_datetime_column(self, columns: List[str]) -> Optional[str]:
        """Find the datetime column in the dataframe"""
        for col in columns:
            col_lower = col.lower()
            if 'date' in col_lower or 'time' in col_lower:
                return col
        return None
    
    def _find_glucose_column(self, columns: List[str]) -> Optional[str]:
        """Find the glucose column in the dataframe"""
        for col in columns:
            col_lower = col.lower()
            if 'glucose' in col_lower or 'sugar' in col_lower:
                return col
        return None
    
    def _find_dose_column(self, columns: List[str]) -> Optional[str]:
        """Find the dose column in the dataframe"""
        for col in columns:
            col_lower = col.lower()
            if 'dose' in col_lower:
                return col
        return None
    
    def _find_note_column(self, columns: List[str]) -> Optional[str]:
        """Find the note column in the dataframe"""
        for col in columns:
            col_lower = col.lower()
            if 'note' in col_lower or 'comment' in col_lower:
                return col
        return None
    
    def _analyze_graph_availability(self, df: pd.DataFrame) -> Dict:
        """Analyze which graphs can be created with the available data"""
        availability = {}
        
        # Find relevant columns
        datetime_col = self._find_datetime_column(df)
        glucose_col = self._find_glucose_column(df)
        dose_col = self._find_dose_column(df)
        note_col = self._find_note_column(df)
        
        # Analyze each graph
        for graph_name, requirements in self.graph_requirements.items():
            graph_status = {
                'available': False,
                'reason': '',
                'missing_requirements': [],
                'data_issues': []
            }
            
            # Check basic requirements
            missing = []
            
            if 'DateTime' in requirements['required_columns'] and not datetime_col:
                missing.append('DateTime column (date/time data)')
            
            if 'GlucoseA' in requirements['required_columns'] and not glucose_col:
                missing.append('GlucoseA column (glucose readings)')
            
            if 'Dose' in requirements['required_columns'] and not dose_col:
                missing.append('Dose column (medication data)')
            
            if 'Note' in requirements['required_columns'] and not note_col:
                missing.append('Note column (notes/comments)')
            
            # Check minimum readings
            if len(df) < requirements['min_readings']:
                missing.append(f"At least {requirements['min_readings']} readings (you have {len(df)})")
            
            # Check note requirements for specific graphs
            if 'note_requirements' in requirements and note_col:
                note_values = df[note_col].dropna().str.lower()
                missing_notes = []
                
                for required_note in requirements['note_requirements']:
                    if not note_values.str.contains(required_note, na=False).any():
                        missing_notes.append(required_note)
                
                if missing_notes:
                    missing.append(f"Note keywords: {', '.join(missing_notes)}")
            
            # Check data type requirements
            if datetime_col:
                try:
                    datetime_values = pd.to_datetime(df[datetime_col], errors='coerce')
                    if requirements['data_type'] in ['continuous_time_series', 'time_pattern_analysis']:
                        # Check if we have time information (not just dates)
                        time_info = datetime_values.dt.time != pd.Timestamp('00:00:00').time()
                        if not time_info.any():
                            missing.append("Time information (your data appears to be date-only)")
                except:
                    missing.append("Valid datetime format")
            
            # Set status
            if missing:
                graph_status['available'] = False
                graph_status['missing_requirements'] = missing
                graph_status['reason'] = f"Missing: {', '.join(missing[:2])}{'...' if len(missing) > 2 else ''}"
            else:
                graph_status['available'] = True
                graph_status['reason'] = "All requirements met"
            
            availability[graph_name] = graph_status
        
        return availability
    
    def _generate_recommendations(self, analysis: Dict) -> List[str]:
        """Generate specific recommendations based on the analysis"""
        recommendations = []
        
        # Basic recommendations
        if analysis['basic_info']['total_rows'] < 3:
            recommendations.append("Consider adding more readings for better analysis")
        
        # Column-specific recommendations
        datetime_col = self._find_datetime_column(analysis['basic_info']['column_names'])
        glucose_col = self._find_glucose_column(analysis['basic_info']['column_names'])
        dose_col = self._find_dose_column(analysis['basic_info']['column_names'])
        note_col = self._find_note_column(analysis['basic_info']['column_names'])
        
        if not datetime_col:
            recommendations.append("Add a DateTime column with date and time information")
        elif datetime_col and not self._has_time_info(analysis['column_analysis'][datetime_col]):
            recommendations.append("Add time information to your Date column for time-based graphs")
        
        if not glucose_col:
            recommendations.append("Add a Glucose column with glucose readings")
        
        if not dose_col:
            recommendations.append("Add a Dose column to track medication doses")
        
        if not note_col:
            recommendations.append("Add a Note column to track meals, fasting, etc.")
        
        # Graph-specific recommendations
        available_graphs = sum(1 for graph in analysis['graph_availability'].values() if graph['available'])
        total_graphs = len(analysis['graph_availability'])
        
        if available_graphs == 0:
            recommendations.append("Your current data doesn't support any graphs. Please add the missing columns above.")
        elif available_graphs < total_graphs:
            missing_graphs = [name for name, status in analysis['graph_availability'].items() if not status['available']]
            recommendations.append(f"You can create {available_graphs} out of {total_graphs} graphs. Missing: {', '.join(missing_graphs[:3])}{'...' if len(missing_graphs) > 3 else ''}")
        
        # Data quality recommendations
        quality = analysis['data_quality']
        if quality['completeness'] < 80:
            recommendations.append(f"Improve data completeness (currently {quality['completeness']:.1f}%)")
        
        if quality['validity'] < 80:
            recommendations.append("Review data validity issues in the detailed report above")
        
        return recommendations
    
    def _has_time_info(self, column_info: Dict) -> bool:
        """Check if datetime column has time information"""
        if column_info['inferred_type'] != 'datetime':
            return False
        
        # Check sample values for time information
        sample_values = column_info.get('sample_values', [])
        for value in sample_values:
            try:
                dt = pd.to_datetime(value)
                if dt.hour != 0 or dt.minute != 0:
                    return True
            except:
                continue
        
        return False
    
    def generate_user_friendly_report(self, analysis: Dict) -> str:
        """Generate a user-friendly text report"""
        
        if analysis['status'] == 'error':
            return f"❌ Error: {analysis['error_message']}"
        
        report_lines = []
        
        # Header
        report_lines.append("📊 CSV File Analysis Report")
        report_lines.append("=" * 40)
        report_lines.append(f"File: {analysis['file_path']}")
        report_lines.append(f"Rows: {analysis['basic_info']['total_rows']}")
        report_lines.append(f"Columns: {analysis['basic_info']['total_columns']}")
        report_lines.append("")
        
        # Data Quality Summary
        quality = analysis['data_quality']
        report_lines.append("🔍 Data Quality Summary:")
        report_lines.append(f"  Overall Score: {quality['overall_score']:.1f}/100")
        report_lines.append(f"  Completeness: {quality['completeness']:.1f}%")
        report_lines.append(f"  Consistency: {quality['consistency']:.1f}%")
        report_lines.append(f"  Validity: {quality['validity']:.1f}%")
        
        if quality['issues']:
            report_lines.append("  Issues Found:")
            for issue in quality['issues']:
                report_lines.append(f"    ⚠️  {issue}")
        
        report_lines.append("")
        
        # Graph Availability
        report_lines.append("📈 Graph Availability:")
        available_count = 0
        
        for graph_name, status in analysis['graph_availability'].items():
            if status['available']:
                available_count += 1
                report_lines.append(f"  ✅ {graph_name}: Available")
            else:
                report_lines.append(f"  ❌ {graph_name}: {status['reason']}")
        
        report_lines.append("")
        report_lines.append(f"📊 Summary: {available_count}/{len(analysis['graph_availability'])} graphs available")
        
        # Recommendations
        if analysis['recommendations']:
            report_lines.append("")
            report_lines.append("💡 Recommendations:")
            for rec in analysis['recommendations']:
                report_lines.append(f"  • {rec}")
        
        return "\n".join(report_lines)

# Test function
def test_proactive_analyzer():
    """Test the proactive analyzer with sample data"""
    
    print("🧪 Testing Proactive CSV Analyzer")
    print("=" * 50)
    
    # Test with user's format (date-only, no time)
    test_data = {
        'Date': ['2024-01-01', '2024-01-02', '2024-01-03'],
        'Glucose': [120, 140, 110],
        'Dose': [10, 0, 15],
        'Note': ['fasting', 'food lunch', 'food dinner']
    }
    
    df = pd.DataFrame(test_data)
    print("Test data (user's format):")
    print(df)
    print(f"\nColumns: {list(df.columns)}")
    
    analyzer = ProactiveCSVAnalyzer()
    
    print("\n🔍 Analyzing...")
    analysis = analyzer.analyze_dataframe(df, "user_format_test.csv")
    
    print("\n📋 User-Friendly Report:")
    print(analyzer.generate_user_friendly_report(analysis))
    
    print(f"\n📊 Detailed Analysis:")
    print(f"Status: {analysis['status']}")
    print(f"Data Quality Score: {analysis['data_quality']['overall_score']:.1f}/100")
    print(f"Available Graphs: {sum(1 for g in analysis['graph_availability'].values() if g['available'])}/{len(analysis['graph_availability'])}")

if __name__ == "__main__":
    test_proactive_analyzer()