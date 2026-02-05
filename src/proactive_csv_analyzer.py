#!/usr/bin/env python3
"""
Proactive CSV Analysis System for GlucoGon
Analyzes CSV files and provides specific guidance on what data is needed for each graph type
"""

import pandas as pd
import numpy as np
from datetime import datetime
import json
import os
from typing import Dict, List, Tuple, Optional

class ProactiveCSVAnalyzer:
    """
    Analyzes CSV files and provides specific guidance on graph requirements
    """
    
    def __init__(self):
        self.graph_requirements = {
            'daily_patterns': {
                'name': 'Daily Patterns',
                'required_columns': ['DateTime', 'GlucoseA'],
                'description': 'Shows glucose patterns throughout the day',
                'missing_data_message': 'Requires datetime and glucose data'
            },
            'weekly_patterns': {
                'name': 'Weekly Patterns', 
                'required_columns': ['DateTime', 'GlucoseA'],
                'description': 'Shows glucose patterns across weeks',
                'missing_data_message': 'Requires datetime and glucose data'
            },
            'monthly_trends': {
                'name': 'Monthly Trends',
                'required_columns': ['Date', 'GlucoseA'],
                'description': 'Shows glucose trends across months',
                'missing_data_message': 'Requires date and glucose data'
            },
            'correlation_analysis': {
                'name': 'Correlation Analysis',
                'required_columns': ['GlucoseA', 'Medication', 'Exercise', 'Carbs'],
                'description': 'Shows relationships between glucose and lifestyle factors',
                'missing_data_message': 'Requires glucose data plus medication, exercise, or carbs data'
            },
            'time_in_range': {
                'name': 'Time in Range',
                'required_columns': ['GlucoseA'],
                'description': 'Shows percentage of time glucose is in target range',
                'missing_data_message': 'Requires glucose data only'
            },
            'glucose_distribution': {
                'name': 'Glucose Distribution',
                'required_columns': ['GlucoseA'],
                'description': 'Shows distribution of glucose values',
                'missing_data_message': 'Requires glucose data only'
            },
            'medication_timing': {
                'name': 'Medication Timing',
                'required_columns': ['DateTime', 'Medication'],
                'description': 'Shows timing of medication relative to glucose levels',
                'missing_data_message': 'Requires datetime and medication data'
            }
        }
    
    def analyze_csv_file(self, file_path: str) -> Dict:
        """
        Analyze a CSV file and determine what graphs are possible
        
        Args:
            file_path: Path to the CSV file
            
        Returns:
            Dictionary with analysis results and recommendations
        """
        try:
            # Read CSV file
            df = pd.read_csv(file_path)
            
            # Get file info
            file_info = {
                'filename': os.path.basename(file_path),
                'total_rows': len(df),
                'total_columns': len(df.columns),
                'columns': list(df.columns),
                'column_types': self._analyze_column_types(df)
            }
            
            # Analyze data quality
            data_quality = self._analyze_data_quality(df)
            
            # Check graph availability
            graph_analysis = self._analyze_graph_availability(df)
            
            # Generate specific recommendations
            recommendations = self._generate_recommendations(df, graph_analysis)
            
            return {
                'file_info': file_info,
                'data_quality': data_quality,
                'graph_analysis': graph_analysis,
                'recommendations': recommendations,
                'summary': self._generate_summary(file_info, graph_analysis)
            }
            
        except Exception as e:
            return {
                'error': f"Failed to analyze CSV file: {str(e)}",
                'file_info': {'filename': os.path.basename(file_path)},
                'graph_analysis': {},
                'recommendations': []
            }
    
    def _analyze_column_types(self, df: pd.DataFrame) -> Dict:
        """Analyze column types and data patterns"""
        column_info = {}
        
        for col in df.columns:
            col_info = {
                'data_type': str(df[col].dtype),
                'non_null_count': df[col].notna().sum(),
                'null_count': df[col].isna().sum(),
                'null_percentage': (df[col].isna().sum() / len(df)) * 100,
                'unique_values': df[col].nunique()
            }
            
            # Special analysis for date/time columns
            if 'date' in col.lower() or 'time' in col.lower():
                try:
                    # Try to parse as datetime
                    if 'datetime' in col.lower():
                        col_info['contains_time'] = True
                        col_info['contains_date'] = True
                    else:
                        # Check if it contains time information
                        sample_values = df[col].dropna().head(10)
                        has_time = any(':' in str(val) for val in sample_values)
                        col_info['contains_time'] = has_time
                        col_info['contains_date'] = True
                except:
                    col_info['contains_time'] = False
                    col_info['contains_date'] = False
            
            # Special analysis for glucose columns
            if 'glucose' in col.lower():
                col_info['is_glucose_column'] = True
                col_info['value_range'] = {
                    'min': float(df[col].min()) if pd.api.types.is_numeric_dtype(df[col]) else None,
                    'max': float(df[col].max()) if pd.api.types.is_numeric_dtype(df[col]) else None,
                    'mean': float(df[col].mean()) if pd.api.types.is_numeric_dtype(df[col]) else None
                }
            
            column_info[col] = col_info
        
        return column_info
    
    def _analyze_data_quality(self, df: pd.DataFrame) -> Dict:
        """Analyze data quality issues"""
        quality_info = {
            'total_rows': len(df),
            'complete_rows': df.dropna().shape[0],
            'rows_with_missing_data': len(df) - df.dropna().shape[0],
            'missing_data_percentage': ((len(df) - df.dropna().shape[0]) / len(df)) * 100,
            'column_quality': {}
        }
        
        for col in df.columns:
            quality_info['column_quality'][col] = {
                'missing_percentage': (df[col].isna().sum() / len(df)) * 100,
                'data_quality_score': self._calculate_column_quality_score(df[col])
            }
        
        # Overall data quality score
        quality_info['overall_quality_score'] = np.mean([
            info['data_quality_score'] for info in quality_info['column_quality'].values()
        ])
        
        return quality_info
    
    def _calculate_column_quality_score(self, series: pd.Series) -> float:
        """Calculate quality score for a single column (0-100)"""
        if len(series) == 0:
            return 0.0
        
        # Score based on missing data percentage (inverse)
        missing_score = 100 - (series.isna().sum() / len(series)) * 100
        
        # Bonus for having actual data
        has_data_score = 50 if series.notna().any() else 0
        
        return min(100, missing_score + has_data_score * 0.5)
    
    def _analyze_graph_availability(self, df: pd.DataFrame) -> Dict:
        """Check which graphs are available based on data"""
        graph_status = {}
        
        # Map column names to standard names
        column_mapping = self._get_column_mapping(df.columns)
        
        for graph_key, requirements in self.graph_requirements.items():
            status = {
                'available': False,
                'missing_columns': [],
                'has_required_data': False,
                'user_message': ""
            }
            
            # Check if required columns exist (using mapping)
            missing_columns = []
            has_required_data = True
            
            for required_col in requirements['required_columns']:
                # Check if this required column exists in our mapping
                found = False
                for actual_col, mapped_col in column_mapping.items():
                    if mapped_col == required_col:
                        # Check if column has actual data
                        if df[actual_col].notna().any():
                            found = True
                            break
                        else:
                            missing_columns.append(f"{actual_col} (no data)")
                            found = False
                            break
                
                if not found and required_col not in missing_columns:
                    missing_columns.append(required_col)
            
            # Special handling for correlation analysis (needs any of the lifestyle factors)
            if graph_key == 'correlation_analysis':
                lifestyle_cols = ['Medication', 'Exercise', 'Carbs']
                has_lifestyle = any(
                    any(mapped_col == lifestyle_col for actual_col, mapped_col in column_mapping.items() if df[actual_col].notna().any())
                    for lifestyle_col in lifestyle_cols
                )
                has_glucose = any(
                    mapped_col == 'GlucoseA' for actual_col, mapped_col in column_mapping.items() if df[actual_col].notna().any()
                )
                
                if has_glucose and has_lifestyle:
                    status['available'] = True
                    status['has_required_data'] = True
                    status['user_message'] = "✅ Available - Shows relationships between glucose and lifestyle factors"
                else:
                    status['available'] = False
                    status['has_required_data'] = False
                    if not has_glucose:
                        status['user_message'] = "❌ Missing glucose data"
                    else:
                        status['user_message'] = "❌ Missing lifestyle data (medication, exercise, or carbs)"
            else:
                # Standard availability check
                if len(missing_columns) == 0:
                    status['available'] = True
                    status['has_required_data'] = True
                    status['user_message'] = f"✅ Available - {requirements['description']}"
                else:
                    status['available'] = False
                    status['has_required_data'] = False
                    status['missing_columns'] = missing_columns
                    
                    # Generate specific user message
                    if 'DateTime' in requirements['required_columns'] and 'DateTime' in missing_columns:
                        if any('date' in str(col).lower() and not any(time_word in str(col).lower() for time_word in ['time', 'hour']) for col in df.columns):
                            status['user_message'] = "⚠️  Requires datetime data - your CSV has date-only format. Please add time information to use this graph."
                        else:
                            status['user_message'] = f"❌ Missing: {', '.join(missing_columns)}"
                    else:
                        status['user_message'] = f"❌ Missing: {', '.join(missing_columns)}"
            
            graph_status[graph_key] = status
        
        return graph_status
    
    def _get_column_mapping(self, columns: List[str]) -> Dict[str, str]:
        """Map actual column names to standard names"""
        mapping = {}
        
        for col in columns:
            col_lower = str(col).lower()
            
            # Date/Time columns
            if 'datetime' in col_lower:
                mapping[col] = 'DateTime'
            elif 'date' in col_lower and ('time' in col_lower or 'hour' in col_lower):
                mapping[col] = 'DateTime'
            elif 'date' in col_lower:
                mapping[col] = 'Date'
            elif 'time' in col_lower and 'date' not in col_lower:
                mapping[col] = 'Time'
            
            # Glucose columns
            elif 'glucose' in col_lower:
                mapping[col] = 'GlucoseA'
            
            # Medication columns
            elif any(med_word in col_lower for med_word in ['medication', 'meds', 'insulin', 'drug']):
                mapping[col] = 'Medication'
            
            # Exercise columns
            elif any(exercise_word in col_lower for exercise_word in ['exercise', 'activity', 'workout']):
                mapping[col] = 'Exercise'
            
            # Carbs columns
            elif any(carb_word in col_lower for carb_word in ['carbs', 'carbohydrate', 'food', 'meal']):
                mapping[col] = 'Carbs'
            
            # Keep original mapping if no match
            else:
                mapping[col] = col
        
        return mapping
    
    def _generate_recommendations(self, df: pd.DataFrame, graph_analysis: Dict) -> List[str]:
        """Generate specific recommendations for the user"""
        recommendations = []
        
        # Overall recommendations
        available_graphs = sum(1 for status in graph_analysis.values() if status['available'])
        total_graphs = len(graph_analysis)
        
        recommendations.append(f"📊 You can generate {available_graphs} out of {total_graphs} graph types with your current data.")
        
        # Specific recommendations based on missing data
        datetime_graphs = ['daily_patterns', 'weekly_patterns', 'medication_timing']
        has_datetime = any(graph_analysis[graph]['available'] for graph in datetime_graphs if graph in graph_analysis)
        
        if not has_datetime:
            date_columns = [col for col in df.columns if 'date' in str(col).lower()]
            if date_columns:
                recommendations.append("⏰ To unlock time-based graphs, add time information to your date columns or create a DateTime column.")
        
        # Lifestyle data recommendations
        lifestyle_graphs = ['correlation_analysis']
        has_lifestyle = any(graph_analysis[graph]['available'] for graph in lifestyle_graphs if graph in graph_analysis)
        
        if not has_lifestyle:
            recommendations.append("💡 To see how lifestyle affects your glucose, consider tracking medication, exercise, or carbohydrate intake.")
        
        # Data quality recommendations
        missing_percentage = (df.isna().sum().sum() / (len(df) * len(df.columns))) * 100
        if missing_percentage > 20:
            recommendations.append(f"⚠️  Your data has {missing_percentage:.1f}% missing values. Consider filling gaps for better analysis.")
        
        return recommendations
    
    def _generate_summary(self, file_info: Dict, graph_analysis: Dict) -> str:
        """Generate a summary of the analysis"""
        available_count = sum(1 for status in graph_analysis.values() if status['available'])
        total_count = len(graph_analysis)
        
        return f"Analysis complete: {available_count}/{total_count} graphs available with your data."
    
    def get_user_friendly_report(self, analysis_result: Dict) -> str:
        """Generate a user-friendly report"""
        if 'error' in analysis_result:
            return f"❌ Analysis failed: {analysis_result['error']}"
        
        report_lines = []
        report_lines.append("=" * 60)
        report_lines.append("GLUCOSE DATA ANALYSIS REPORT")
        report_lines.append("=" * 60)
        
        # File information
        file_info = analysis_result['file_info']
        report_lines.append(f"📁 File: {file_info['filename']}")
        report_lines.append(f"📊 Rows: {file_info['total_rows']}, Columns: {file_info['total_columns']}")
        report_lines.append(f"📋 Columns: {', '.join(file_info['columns'])}")
        
        # Data quality
        if 'data_quality' in analysis_result:
            quality = analysis_result['data_quality']
            report_lines.append(f"\n📈 Data Quality Score: {quality['overall_quality_score']:.1f}/100")
            if quality['missing_data_percentage'] > 0:
                report_lines.append(f"⚠️  Missing Data: {quality['missing_data_percentage']:.1f}%")
        
        # Graph availability
        report_lines.append("\n" + "=" * 60)
        report_lines.append("GRAPH AVAILABILITY")
        report_lines.append("=" * 60)
        
        graph_analysis = analysis_result['graph_analysis']
        for graph_key, status in graph_analysis.items():
            graph_name = self.graph_requirements[graph_key]['name']
            report_lines.append(f"\n{graph_name}:")
            report_lines.append(f"   {status['user_message']}")
        
        # Recommendations
        if 'recommendations' in analysis_result and analysis_result['recommendations']:
            report_lines.append("\n" + "=" * 60)
            report_lines.append("RECOMMENDATIONS")
            report_lines.append("=" * 60)
            for rec in analysis_result['recommendations']:
                report_lines.append(f"\n{rec}")
        
        report_lines.append("\n" + "=" * 60)
        report_lines.append(analysis_result['summary'])
        report_lines.append("=" * 60)
        
        return "\n".join(report_lines)


def analyze_user_csv(file_path: str) -> str:
    """
    Convenience function to analyze a user's CSV file and return a friendly report
    
    Args:
        file_path: Path to the CSV file
        
    Returns:
        User-friendly analysis report
    """
    analyzer = ProactiveCSVAnalyzer()
    result = analyzer.analyze_csv_file(file_path)
    return analyzer.get_user_friendly_report(result)


if __name__ == "__main__":
    # Test with a sample file
    import sys
    
    if len(sys.argv) > 1:
        csv_file = sys.argv[1]
        print(analyze_user_csv(csv_file))
    else:
        print("Usage: python proactive_csv_analyzer.py <csv_file_path>")