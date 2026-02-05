import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

class GlucoseDataAnalyzer:
    """
    Advanced glucose data analyzer with clinical-grade analysis capabilities
    """
    
    def __init__(self):
        self.dose_colors = {0: '#d62728', 1: '#ff7f0e', 2: '#2ca02c', 3: '#1f77b4'}
        self.dose_labels = {0: 'No Metformin', 1: '1 Dose (M)', 2: '2 Doses (MM)', 3: '3 Doses (MMM)'}
    
    def prepare_data(self, df):
        """Prepare data for analysis"""
        # Fix date issues (2026 -> 2025)
        wrong_year_mask = (df['DateTime'].dt.year == 2026) & (df['DateTime'].dt.month >= 11)
        if wrong_year_mask.any():
            df.loc[wrong_year_mask, 'DateTime'] = df.loc[wrong_year_mask, 'DateTime'] - pd.DateOffset(years=1)
        
        # Create daily dose mapping
        df['DateOnly'] = df['DateTime'].dt.date
        daily_dose_map = df.groupby('DateOnly')['Dose'].max().to_dict()
        df['Daily_Dose'] = df['DateOnly'].map(daily_dose_map)
        
        # Sort by datetime
        df.sort_values(by='DateTime', inplace=True)
        
        return df
    
    def quick_analysis(self, df):
        """Perform quick analysis and return summary statistics"""
        df = self.prepare_data(df)
        
        # Basic statistics by dose
        dose_stats = df.groupby('Daily_Dose')['GlucoseA'].agg([
            'count', 'mean', 'median', 'std', 'min', 'max'
        ]).round(2)
        
        # Add modal values
        def get_mode(x):
            m = x.round(1).mode()
            return m.iloc[0] if not m.empty else np.nan
        
        dose_stats['mode'] = df.groupby('Daily_Dose')['GlucoseA'].apply(get_mode)
        
        # Rename columns
        dose_stats.columns = ['Count', 'Mean', 'Median', 'Std Dev', 'Min', 'Max', 'Mode']
        dose_stats.index = [self.dose_labels[i] for i in dose_stats.index]
        
        # Time-based analysis
        time_stats = {
            'Total readings': len(df),
            'Date range': f"{df['DateTime'].min().strftime('%Y-%m-%d')} to {df['DateTime'].max().strftime('%Y-%m-%d')}",
            'Days covered': df['DateOnly'].nunique(),
            'Average readings per day': len(df) / df['DateOnly'].nunique()
        }
        
        # Food vs fasting analysis if notes exist
        food_fasting_stats = None
        if 'Note' in df.columns:
            food_data = df[df['Note'] == 'food']
            fast_data = df[df['Note'] == 'fast']
            
            if len(food_data) > 0 and len(fast_data) > 0:
                food_fasting_stats = {
                    'Food readings': {
                        'count': len(food_data),
                        'mean': food_data['GlucoseA'].mean(),
                        'median': food_data['GlucoseA'].median()
                    },
                    'Fasting readings': {
                        'count': len(fast_data),
                        'mean': fast_data['GlucoseA'].mean(),
                        'median': fast_data['GlucoseA'].median()
                    },
                    'Difference': food_data['GlucoseA'].mean() - fast_data['GlucoseA'].mean()
                }
        
        return {
            'dose_statistics': dose_stats.to_dict(),
            'time_statistics': time_stats,
            'food_fasting_comparison': food_fasting_stats,
            'data_quality': {
                'total_rows': len(df),
                'missing_glucose': df['GlucoseA'].isnull().sum(),
                'missing_datetime': df['DateTime'].isnull().sum()
            }
        }
    
    def create_spike_analysis(self, df):
        """Analyze glucose spikes and recovery patterns"""
        df = self.prepare_data(df)
        
        # Calculate glucose changes
        df['Next_Glucose'] = df['GlucoseA'].shift(-1)
        df['Time_Diff'] = df['DateTime'].shift(-1) - df['DateTime']
        df['Next_Reading_Hours'] = df['Time_Diff'].dt.total_seconds() / 3600
        df['Glucose_Change'] = df['Next_Glucose'] - df['GlucoseA']
        
        # Filter for food readings followed by another reading within 24 hours
        spike_data = df[(df['Note'] == 'food') & (df['Next_Reading_Hours'] <= 24)].copy()
        
        spike_analysis = {}
        
        if len(spike_data) > 0:
            # Analyze spikes by dose
            for dose in range(4):
                dose_data = spike_data[spike_data['Daily_Dose'] == dose]
                if len(dose_data) > 0:
                    spike_analysis[self.dose_labels[dose]] = {
                        'spike_count': len(dose_data),
                        'avg_spike_magnitude': dose_data['Glucose_Change'].mean(),
                        'max_spike_magnitude': dose_data['Glucose_Change'].max(),
                        'avg_recovery_time': dose_data['Next_Reading_Hours'].mean(),
                        'spikes_over_4mmol': len(dose_data[dose_data['Glucose_Change'] >= 4]),
                        'avg_glucose_before_spike': dose_data['GlucoseA'].mean()
                    }
            
            # Overall spike statistics
            spike_analysis['overall'] = {
                'total_food_readings': len(spike_data),
                'avg_spike_magnitude': spike_data['Glucose_Change'].mean(),
                'median_spike_magnitude': spike_data['Glucose_Change'].median(),
                'spikes_over_4mmol': len(spike_data[spike_data['Glucose_Change'] >= 4]),
                'spikes_over_6mmol': len(spike_data[spike_data['Glucose_Change'] >= 6]),
                'avg_recovery_time_hours': spike_data['Next_Reading_Hours'].mean(),
                'max_recovery_time_hours': spike_data['Next_Reading_Hours'].max()
            }
        
        # Create recovery analysis
        recovery_analysis = self._analyze_recovery_patterns(df)
        
        return {
            'spike_analysis': spike_analysis,
            'recovery_analysis': recovery_analysis,
            'sample_food_spikes': spike_data[['DateTime', 'GlucoseA', 'Glucose_Change', 'Next_Reading_Hours', 'Daily_Dose']].head(10).to_dict('records') if len(spike_data) > 0 else []
        }
    
    def _analyze_recovery_patterns(self, df):
        """Analyze recovery patterns in detail"""
        recovery_data = df[(df['Note'] == 'food') & (df['Next_Reading_Hours'] <= 24)].copy()
        
        if len(recovery_data) == 0:
            return {'message': 'Insufficient data for recovery analysis'}
        
        # Categorize recovery times
        recovery_data['recovery_category'] = pd.cut(
            recovery_data['Next_Reading_Hours'],
            bins=[0, 2, 4, 8, 24],
            labels=['Fast (0-2h)', 'Medium (2-4h)', 'Slow (4-8h)', 'Very Slow (8-24h)']
        )
        
        # Analyze by dose
        dose_recovery = {}
        for dose in range(4):
            dose_data = recovery_data[recovery_data['Daily_Dose'] == dose]
            if len(dose_data) > 0:
                dose_recovery[self.dose_labels[dose]] = {
                    'recovery_distribution': dose_data['recovery_category'].value_counts().to_dict(),
                    'avg_recovery_time': dose_data['Next_Reading_Hours'].mean(),
                    'avg_glucose_drop': -dose_data['Glucose_Change'].mean(),
                    'successful_recoveries': len(dose_data[dose_data['Glucose_Change'] < 0])
                }
        
        return {
            'dose_recovery_patterns': dose_recovery,
            'overall_recovery_stats': {
                'avg_recovery_time': recovery_data['Next_Reading_Hours'].mean(),
                'median_recovery_time': recovery_data['Next_Reading_Hours'].median(),
                'fastest_recovery': recovery_data['Next_Reading_Hours'].min(),
                'slowest_recovery': recovery_data['Next_Reading_Hours'].max(),
                'avg_glucose_drop': -recovery_data['Glucose_Change'].mean()
            }
        }
    
    def create_trend_analysis(self, df):
        """Create trend analysis over time"""
        df = self.prepare_data(df)
        
        # Daily averages
        daily_stats = df.groupby('DateOnly').agg({
            'GlucoseA': ['mean', 'min', 'max', 'count'],
            'Daily_Dose': 'first'
        }).reset_index()
        
        daily_stats.columns = ['DateOnly', 'Avg_Glucose', 'Min_Glucose', 'Max_Glucose', 'Reading_Count', 'Dose']
        daily_stats['DateOnly'] = pd.to_datetime(daily_stats['DateOnly'])
        
        # Weekly trends
        df['Week'] = df['DateTime'].dt.isocalendar().week
        weekly_stats = df.groupby(['Week', 'Daily_Dose'])['GlucoseA'].agg(['mean', 'std']).reset_index()
        
        # Monthly trends
        df['Month'] = df['DateTime'].dt.to_period('M')
        monthly_stats = df.groupby(['Month', 'Daily_Dose'])['GlucoseA'].agg(['mean', 'std']).reset_index()
        
        return {
            'daily_trends': daily_stats.to_dict('records'),
            'weekly_trends': weekly_stats.to_dict('records'),
            'monthly_trends': monthly_stats.to_dict('records'),
            'trend_summary': {
                'total_days': daily_stats['DateOnly'].nunique(),
                'avg_daily_glucose': daily_stats['Avg_Glucose'].mean(),
                'glucose_trend': 'improving' if daily_stats['Avg_Glucose'].iloc[-10:].mean() < daily_stats['Avg_Glucose'].iloc[:10].mean() else 'stable' if abs(daily_stats['Avg_Glucose'].iloc[-10:].mean() - daily_stats['Avg_Glucose'].iloc[:10].mean()) < 1 else 'worsening',
                'most_stable_dose': daily_stats.groupby('Dose')['Avg_Glucose'].std().idxmin()
            }
        }
    
    def generate_summary_report(self, df):
        """Generate comprehensive summary report"""
        quick_results = self.quick_analysis(df)
        spike_results = self.create_spike_analysis(df)
        trend_results = self.create_trend_analysis(df)
        
        # Calculate clinical KPIs
        clinical_kpis = self._calculate_clinical_kpis(df)
        
        return {
            'quick_analysis': quick_results,
            'spike_analysis': spike_results,
            'trend_analysis': trend_results,
            'clinical_kpis': clinical_kpis,
            'recommendations': self._generate_recommendations(quick_results, spike_results, clinical_kpis)
        }
    
    def _calculate_clinical_kpis(self, df):
        """Calculate clinical key performance indicators"""
        df = self.prepare_data(df)
        
        # Time in range calculations (standard targets)
        time_in_range_4_10 = len(df[(df['GlucoseA'] >= 4.0) & (df['GlucoseA'] <= 10.0)]) / len(df) * 100
        time_in_range_3_9_7_8 = len(df[(df['GlucoseA'] >= 3.9) & (df['GlucoseA'] <= 7.8)]) / len(df) * 100
        
        # Hypoglycemia and hyperglycemia rates
        hypoglycemia_rate = len(df[df['GlucoseA'] < 3.9]) / len(df) * 100
        hyperglycemia_rate = len(df[df['GlucoseA'] > 10.0]) / len(df) * 100
        
        # Glycemic variability
        glucose_std = df['GlucoseA'].std()
        coefficient_of_variation = (glucose_std / df['GlucoseA'].mean()) * 100
        
        # Average glucose by time of day
        df['Hour'] = df['DateTime'].dt.hour
        hourly_averages = df.groupby('Hour')['GlucoseA'].mean().to_dict()
        
        # Best and worst performing doses
        dose_performance = df.groupby('Daily_Dose')['GlucoseA'].agg(['mean', 'std']).round(2)
        best_dose = dose_performance['mean'].idxmin()
        most_stable_dose = dose_performance['std'].idxmin()
        
        return {
            'time_in_range_4_10_mmol': round(time_in_range_4_10, 1),
            'time_in_range_3_9_7_8_mmol': round(time_in_range_3_9_7_8, 1),
            'hypoglycemia_rate_percent': round(hypoglycemia_rate, 1),
            'hyperglycemia_rate_percent': round(hyperglycemia_rate, 1),
            'average_glucose_mmol': round(df['GlucoseA'].mean(), 2),
            'glucose_variability_cv_percent': round(coefficient_of_variation, 1),
            'glucose_standard_deviation': round(glucose_std, 2),
            'best_performing_dose': self.dose_labels[best_dose],
            'most_stable_dose': self.dose_labels[most_stable_dose],
            'hourly_averages': {f"{h:02d}:00": round(v, 2) for h, v in hourly_averages.items()}
        }
    
    def _generate_recommendations(self, quick_results, spike_results, clinical_kpis):
        """Generate clinical recommendations based on analysis"""
        recommendations = []
        
        # Time in range recommendations
        if clinical_kpis['time_in_range_4_10_mmol'] < 70:
            recommendations.append("⚠️ Time in target range is below 70%. Consider discussing medication adjustments with your healthcare provider.")
        elif clinical_kpis['time_in_range_4_10_mmol'] > 80:
            recommendations.append("✅ Excellent glucose control! Time in range above 80%.")
        else:
            recommendations.append("📈 Good glucose control. Aim to increase time in range above 80%.")
        
        # Hypoglycemia recommendations
        if clinical_kpis['hypoglycemia_rate_percent'] > 5:
            recommendations.append("⚠️ High hypoglycemia rate detected. Monitor for low glucose episodes and consider dose adjustments.")
        
        # Hyperglycemia recommendations
        if clinical_kpis['hyperglycemia_rate_percent'] > 25:
            recommendations.append("⚠️ High hyperglycemia rate. Consider dietary modifications and medication review.")
        
        # Dose effectiveness
        dose_stats = quick_results['dose_statistics']
        if dose_stats:
            best_dose = min(dose_stats.items(), key=lambda x: x[1]['Mean'])
            recommendations.append(f"💊 {best_dose[0]} appears most effective with average glucose of {best_dose[1]['Mean']:.1f} mmol/L.")
        
        # Spike recommendations
        if spike_results['spike_analysis']:
            overall_spikes = spike_results['spike_analysis'].get('overall', {})
            if overall_spikes.get('spikes_over_4mmol', 0) > 0:
                avg_spike = overall_spikes.get('avg_spike_magnitude', 0)
                recommendations.append(f"📊 Average post-meal spike: {avg_spike:.1f} mmol/L. Consider meal timing and composition adjustments.")
        
        # Variability recommendations
        if clinical_kpis['glucose_variability_cv_percent'] > 36:
            recommendations.append("⚠️ High glucose variability detected. Consistent meal timing and medication adherence may help.")
        
        return recommendations