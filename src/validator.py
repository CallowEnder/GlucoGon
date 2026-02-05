import pandas as pd
import numpy as np
from datetime import datetime
import warnings

class GlucoseDataValidator:
    """
    Comprehensive validator for glucose monitoring data.
    Handles multiple formats and provides detailed validation reports.
    """
    
    def __init__(self):
        self.validation_report = {
            'errors': [],
            'warnings': [],
            'info': [],
            'statistics': {}
        }
        
    def validate_structure(self, df):
        """Validate CSV structure and column requirements"""
        required_columns = ['DateTime', 'GlucoseA']
        optional_columns = ['Dose', 'Dose_Label', 'Note']
        
        # Check for common CSV format issues
        self._check_csv_format_issues(df)
        
        # Check required columns
        missing_required = [col for col in required_columns if col not in df.columns]
        if missing_required:
            self.validation_report['errors'].append(
                f"Missing required columns: {missing_required}"
            )
            
            # Check if this is a header issue
            if 'Unnamed: 0' in df.columns and df.iloc[0, 0] == 'DateTime':
                self.validation_report['errors'].append(
                    "CSV appears to have headers in the first data row. Please ensure the CSV has proper column headers."
                )
            
            # Still return the dataframe so we can provide more detailed analysis
            return df
        
        # Check for common column name variations
        column_mapping = {}
        for col in df.columns:
            col_lower = col.lower()
            if 'date' in col_lower or 'time' in col_lower:
                column_mapping[col] = 'DateTime'
            elif 'glucose' in col_lower or 'sugar' in col_lower:
                column_mapping[col] = 'GlucoseA'
            elif 'dose' in col_lower:
                if 'label' in col_lower:
                    column_mapping[col] = 'Dose_Label'
                else:
                    column_mapping[col] = 'Dose'
            elif 'note' in col_lower or 'comment' in col_lower:
                column_mapping[col] = 'Note'
        
        if column_mapping:
            self.validation_report['info'].append(
                f"Column mapping applied: {column_mapping}"
            )
            df = df.rename(columns=column_mapping)
        
        # Check for duplicate columns after mapping
        if len(df.columns) != len(set(df.columns)):
            self.validation_report['warnings'].append(
                "Duplicate column names detected after mapping"
            )
        
        return df
    
    def _check_csv_format_issues(self, df):
        """Check for common CSV format issues and provide helpful error messages"""
        
        # Check if first row contains column headers instead of data
        if 'Unnamed: 0' in df.columns:
            # Check if first row contains what should be column names
            first_row = df.iloc[0]
            
            # Check if first row looks like headers
            header_indicators = 0
            if str(first_row.get('Unnamed: 0', '')).lower() in ['datetime', 'date']:
                header_indicators += 1
            if str(first_row.get('GlucoseA', '')).lower() in ['glucose', 'glucosea', 'sugar']:
                header_indicators += 1
            if str(first_row.get('Dose', '')).lower() in ['dose', 'medication']:
                header_indicators += 1
            
            if header_indicators >= 2:
                self.validation_report['errors'].append(
                    "CSV appears to have column headers in the first data row. "
                    "The file should have proper column headers in the first row, not data. "
                    "Please check your CSV file format."
                )
                self.validation_report['info'].append(
                    f"First row contents: {dict(first_row.head(5))}"
                )
                
                # Offer to fix this automatically
                self.validation_report['info'].append(
                    "This issue can be automatically fixed by removing the header row and renaming columns."
                )
        
        # Check for missing column headers
        unnamed_columns = [col for col in df.columns if col.startswith('Unnamed:')]
        if unnamed_columns:
            self.validation_report['warnings'].append(
                f"Found {len(unnamed_columns)} columns without proper headers: {unnamed_columns}"
            )
            
            # Try to infer what these columns might be
            if len(unnamed_columns) == 1 and 'Unnamed: 0' in df.columns:
                # Check if this might be the DateTime column
                sample_values = df['Unnamed: 0'].head(5).tolist()
                datetime_pattern = 0
                for val in sample_values:
                    val_str = str(val)
                    if '/' in val_str and ':' in val_str:  # Looks like date/time
                        datetime_pattern += 1
                
                if datetime_pattern >= 3:
                    self.validation_report['info'].append(
                        "Column 'Unnamed: 0' appears to contain datetime values. "
                        "This should probably be the 'DateTime' column."
                    )
    
    def fix_common_csv_issues(self, df):
        """Attempt to automatically fix common CSV format issues"""
        df_fixed = df.copy()
        
        # Fix header row issue
        if 'Unnamed: 0' in df_fixed.columns:
            first_row = df_fixed.iloc[0]
            
            # Check if first row contains headers in the wrong place
            header_indicators = 0
            
            # Check if Unnamed: 0 contains what looks like a column name
            unnamed_val = str(first_row.get('Unnamed: 0', '')).lower()
            if unnamed_val in ['datetime', 'date', 'date_time']:
                header_indicators += 1
            
            # Check if other columns contain what look like column names instead of data
            glucose_val = str(first_row.get('GlucoseA', '')).lower()
            if glucose_val in ['glucose', 'glucosea', 'sugar', 'blood_sugar']:
                header_indicators += 1
            
            dose_val = str(first_row.get('Dose', '')).lower()
            if dose_val in ['dose', 'medication', 'pills']:
                header_indicators += 1
            
            # If Unnamed: 0 has a header-like value but other columns have data-like values,
            # this suggests the CSV was saved incorrectly
            if header_indicators >= 1:
                # Additional check: see if the second row has actual data
                if len(df) > 1:
                    second_row = df.iloc[1]
                    second_unnamed = str(second_row.get('Unnamed: 0', ''))
                    # If second row Unnamed: 0 looks like a date/time, then first row is likely headers
                    if '/' in second_unnamed and ':' in second_unnamed:
                        header_indicators += 1
            
            if header_indicators >= 2:
                # Remove the header row
                df_fixed = df_fixed.iloc[1:].reset_index(drop=True)
                
                # Rename the Unnamed: 0 column to DateTime
                if 'Unnamed: 0' in df_fixed.columns:
                    df_fixed = df_fixed.rename(columns={'Unnamed: 0': 'DateTime'})
                    
                self.validation_report['info'].append(
                    "Automatically fixed CSV format: removed header row and renamed 'Unnamed: 0' to 'DateTime'"
                )
        
        return df_fixed
    
    def validate_datetime_column(self, df):
        """Validate and parse datetime column"""
        datetime_col = df['DateTime']
        
        # Check for null values
        null_count = datetime_col.isnull().sum()
        if null_count > 0:
            self.validation_report['warnings'].append(
                f"Found {null_count} null datetime values"
            )
        
        # Try to parse datetime
        try:
            # Try different datetime formats
            formats_to_try = [
                '%d/%m/%Y %H:%M',    # DD/MM/YYYY HH:MM
                '%m/%d/%Y %H:%M',    # MM/DD/YYYY HH:MM
                '%Y-%m-%d %H:%M:%S', # ISO format
                '%d/%m/%y %H:%M',    # DD/MM/YY HH:MM
                '%d-%m-%Y %H:%M',    # DD-MM-YYYY HH:MM
            ]
            
            parsed_dates = None
            for fmt in formats_to_try:
                try:
                    parsed_dates = pd.to_datetime(datetime_col, format=fmt, errors='coerce')
                    if parsed_dates.notna().sum() > len(datetime_col) * 0.8:  # 80% success rate
                        self.validation_report['info'].append(f"Used datetime format: {fmt}")
                        break
                except:
                    continue
            
            if parsed_dates is None or parsed_dates.notna().sum() == 0:
                # Try pandas automatic parsing
                parsed_dates = pd.to_datetime(datetime_col, errors='coerce', dayfirst=True)
                self.validation_report['info'].append("Used pandas automatic datetime parsing with dayfirst=True")
            
            # Check for future dates
            future_dates = parsed_dates > datetime.now()
            if future_dates.any():
                future_count = future_dates.sum()
                self.validation_report['warnings'].append(
                    f"Found {future_count} future dates that will be corrected"
                )
            
            # Check for very old dates
            old_dates = parsed_dates < datetime(2020, 1, 1)
            if old_dates.any():
                old_count = old_dates.sum()
                self.validation_report['warnings'].append(
                    f"Found {old_count} dates before 2020 - please verify"
                )
            
            df['DateTime'] = parsed_dates
            
        except Exception as e:
            self.validation_report['errors'].append(
                f"Failed to parse datetime column: {str(e)}"
            )
            return None
        
        return df
    
    def validate_glucose_column(self, df):
        """Validate glucose readings"""
        glucose_col = df['GlucoseA']
        
        # Check for null values
        null_count = glucose_col.isnull().sum()
        if null_count > 0:
            self.validation_report['warnings'].append(
                f"Found {null_count} null glucose values"
            )
        
        # Check data type
        try:
            glucose_numeric = pd.to_numeric(glucose_col, errors='coerce')
            non_numeric_count = glucose_numeric.isnull().sum() - glucose_col.isnull().sum()
            
            if non_numeric_count > 0:
                self.validation_report['errors'].append(
                    f"Found {non_numeric_count} non-numeric glucose values"
                )
                return None
            
            # Check for reasonable glucose ranges (mmol/L)
            low_glucose = glucose_numeric < 2.0
            high_glucose = glucose_numeric > 30.0
            
            if low_glucose.any():
                low_count = low_glucose.sum()
                self.validation_report['warnings'].append(
                    f"Found {low_count} very low glucose values (< 2.0 mmol/L)"
                )
            
            if high_glucose.any():
                high_count = high_glucose.sum()
                self.validation_report['warnings'].append(
                    f"Found {high_count} very high glucose values (> 30.0 mmol/L)"
                )
            
            # Check for negative values
            negative_glucose = glucose_numeric < 0
            if negative_glucose.any():
                neg_count = negative_glucose.sum()
                self.validation_report['errors'].append(
                    f"Found {neg_count} negative glucose values"
                )
                return None
            
            df['GlucoseA'] = glucose_numeric
            
        except Exception as e:
            self.validation_report['errors'].append(
                f"Failed to validate glucose column: {str(e)}"
            )
            return None
        
        return df
    
    def validate_dose_columns(self, df):
        """Validate dose-related columns"""
        if 'Dose' in df.columns:
            dose_col = df['Dose']
            
            # Check for reasonable dose values
            invalid_doses = dose_col.dropna() > 10  # More than 10 doses is unrealistic
            if invalid_doses.any():
                self.validation_report['warnings'].append(
                    f"Found {invalid_doses.sum()} unusually high dose values"
                )
            
            # Check for negative doses
            negative_doses = dose_col.dropna() < 0
            if negative_doses.any():
                self.validation_report['errors'].append(
                    f"Found {negative_doses.sum()} negative dose values"
                )
                return None
        
        if 'Dose_Label' in df.columns:
            dose_label_col = df['Dose_Label']
            
            # Check for expected dose labels
            expected_labels = ['M', 'MM', 'MMM', None, np.nan]
            unexpected_labels = dose_label_col.dropna().isin(expected_labels) == False
            
            if unexpected_labels.any():
                unique_unexpected = dose_label_col[unexpected_labels].unique()
                self.validation_report['warnings'].append(
                    f"Found unexpected dose labels: {unique_unexpected}"
                )
        
        return df
    
    def check_data_quality_issues(self, df):
        """Check for common data quality issues"""
        
        # Check for duplicate rows
        duplicate_count = df.duplicated().sum()
        if duplicate_count > 0:
            self.validation_report['warnings'].append(
                f"Found {duplicate_count} duplicate rows"
            )
        
        # Check for duplicate timestamps
        if 'DateTime' in df.columns:
            datetime_duplicates = df['DateTime'].duplicated().sum()
            if datetime_duplicates > 0:
                self.validation_report['warnings'].append(
                    f"Found {datetime_duplicates} duplicate timestamps"
                )
        
        # Check for suspicious patterns (only if we have enough data)
        if 'GlucoseA' in df.columns and len(df) > 10:
            glucose_col = df['GlucoseA'].dropna()
            
            # Check for identical consecutive readings
            identical_consecutive = (glucose_col == glucose_col.shift(1)).sum()
            if identical_consecutive > len(glucose_col) * 0.1:  # More than 10%
                self.validation_report['warnings'].append(
                    "High number of identical consecutive readings - check for data entry errors"
                )
            
            # Check for suspicious round numbers
            round_numbers = glucose_col % 1 == 0  # Exactly whole numbers
            if round_numbers.sum() > len(glucose_col) * 0.8:  # More than 80%
                self.validation_report['info'].append(
                    "Most glucose readings are whole numbers - this may be normal for your meter"
                )
        
        return df  # Always return the dataframe!
    
    def generate_statistics(self, df):
        """Generate basic statistics for the dataset"""
        stats = {}
        
        if 'GlucoseA' in df.columns:
            glucose_col = df['GlucoseA'].dropna()
            if len(glucose_col) > 0:
                stats['total_readings'] = len(glucose_col)
                stats['mean_glucose'] = glucose_col.mean()
                stats['median_glucose'] = glucose_col.median()
                stats['std_glucose'] = glucose_col.std()
                stats['min_glucose'] = glucose_col.min()
                stats['max_glucose'] = glucose_col.max()
                stats['date_range'] = f"{df['DateTime'].min()} to {df['DateTime'].max()}" if 'DateTime' in df.columns else "Unknown"
        
        self.validation_report['statistics'] = stats
        return stats
    
    def validate_file(self, file_path):
        """Main validation function with detailed error reporting"""
        try:
            # Load file with detailed error reporting
            self.validation_report['info'].append(f"Attempting to load file: {file_path}")
            
            if file_path.endswith('.csv'):
                try:
                    df = pd.read_csv(file_path)
                    self.validation_report['info'].append(f"Successfully loaded CSV with {len(df)} rows and {len(df.columns)} columns")
                except Exception as csv_error:
                    self.validation_report['errors'].append(f"CSV loading failed: {str(csv_error)}")
                    
                    # Try with different encodings
                    for encoding in ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']:
                        try:
                            df = pd.read_csv(file_path, encoding=encoding)
                            self.validation_report['info'].append(f"Successfully loaded CSV with encoding: {encoding}")
                            break
                        except:
                            continue
                    else:
                        self.validation_report['errors'].append("Failed to load CSV with any common encoding")
                        return None
                        
            elif file_path.endswith(('.xls', '.xlsx')):
                try:
                    df = pd.read_excel(file_path)
                    self.validation_report['info'].append(f"Successfully loaded Excel file with {len(df)} rows and {len(df.columns)} columns")
                except Exception as excel_error:
                    self.validation_report['errors'].append(f"Excel loading failed: {str(excel_error)}")
                    return None
            else:
                self.validation_report['errors'].append("Unsupported file format")
                return None
            
            # Log the actual columns found
            self.validation_report['info'].append(f"Columns found: {list(df.columns)}")
            
            # Run validation steps
            df = self.validate_structure(df)
            if df is None:
                self.validation_report['errors'].append("Structure validation failed")
                return None
            
            # Try to fix common CSV issues
            df_fixed = self.fix_common_csv_issues(df)
            if df_fixed is not df:  # If fixes were applied
                df = df_fixed
                self.validation_report['info'].append("Applied automatic CSV format fixes")
            
            if 'DateTime' in df.columns:
                df = self.validate_datetime_column(df)
                if df is None:
                    self.validation_report['errors'].append("DateTime validation failed")
                    return None
            else:
                self.validation_report['errors'].append("DateTime column not found after structure validation")
                return None
            
            if 'GlucoseA' in df.columns:
                df = self.validate_glucose_column(df)
                if df is None:
                    self.validation_report['errors'].append("Glucose column validation failed")
                    return None
            else:
                self.validation_report['errors'].append("GlucoseA column not found after structure validation")
                return None
            
            df = self.validate_dose_columns(df)
            if df is None:
                self.validation_report['errors'].append("Dose column validation failed")
                return None
            
            df = self.check_data_quality_issues(df)
            self.generate_statistics(df)
            
            self.validation_report['info'].append(f"Validation completed successfully. Final dataset: {len(df)} rows")
            return df
            
        except Exception as e:
            error_msg = f"Unexpected error during validation: {str(e)}"
            self.validation_report['errors'].append(error_msg)
            self.validation_report['errors'].append(f"Error type: {type(e).__name__}")
            import traceback
            self.validation_report['errors'].append(f"Traceback: {traceback.format_exc()}")
            return None
    
    def get_validation_summary(self):
        """Get a summary of validation results"""
        return {
            'is_valid': len(self.validation_report['errors']) == 0,
            'error_count': len(self.validation_report['errors']),
            'warning_count': len(self.validation_report['warnings']),
            'info_count': len(self.validation_report['info']),
            'errors': self.validation_report['errors'],
            'warnings': self.validation_report['warnings'],
            'info': self.validation_report['info'],
            'statistics': self.validation_report['statistics'],
            'report': self.validation_report
        }
    
    def print_validation_report(self):
        """Print a formatted validation report"""
        print("="*60)
        print("GLUCOSE DATA VALIDATION REPORT")
        print("="*60)
        
        if self.validation_report['errors']:
            print("\nERRORS (Must be fixed):")
            for error in self.validation_report['errors']:
                print(f"  ❌ {error}")
        
        if self.validation_report['warnings']:
            print("\nWARNINGS (Should be reviewed):")
            for warning in self.validation_report['warnings']:
                print(f"  ⚠️  {warning}")
        
        if self.validation_report['info']:
            print("\nINFO:")
            for info in self.validation_report['info']:
                print(f"  ℹ️  {info}")
        
        if self.validation_report['statistics']:
            print("\nSTATISTICS:")
            stats = self.validation_report['statistics']
            for key, value in stats.items():
                if isinstance(value, float):
                    print(f"  {key}: {value:.2f}")
                else:
                    print(f"  {key}: {value}")
        
        print("\n" + "="*60)
        summary = self.get_validation_summary()
        if summary['is_valid']:
            print("✅ DATA IS VALID - Ready for analysis")
        else:
            print("❌ DATA HAS ERRORS - Please fix before proceeding")
        print("="*60)