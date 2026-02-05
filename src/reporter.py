import matplotlib.pyplot as plt
import matplotlib.backends.backend_pdf
import pandas as pd
import numpy as np
from datetime import datetime
import seaborn as sns

class ClinicalReporter:
    """
    Generates comprehensive clinical reports for glucose monitoring data
    """
    
    def __init__(self):
        self.dose_colors = {0: '#d62728', 1: '#ff7f0e', 2: '#2ca02c', 3: '#1f77b4'}
        self.dose_labels = {0: 'No Metformin', 1: '1 Dose (M)', 2: '2 Doses (MM)', 3: '3 Doses (MMM)'}
    
    def prepare_data(self, df):
        """Prepare data for reporting"""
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
    
    def generate_clinical_report(self, df, output_path=None):
        """Generate comprehensive 3-page clinical report"""
        df = self.prepare_data(df)
        
        # Create the PDF
        if output_path is None:
            output_path = f"clinical_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        with matplotlib.backends.backend_pdf.PdfPages(output_path) as pdf:
            # Page 1: Overview and Statistics
            self._create_overview_page(df, pdf)
            
            # Page 2: Detailed Analysis
            self._create_analysis_page(df, pdf)
            
            # Page 3: Clinical Recommendations
            self._create_recommendations_page(df, pdf)
        
        print(f"Clinical report saved to: {output_path}")
        return output_path
    
    def _create_overview_page(self, df, pdf):
        """Create overview page with key statistics"""
        fig, axes = plt.subplots(2, 2, figsize=(8.5, 11))
        fig.suptitle('Glucose Monitoring Clinical Report - Page 1: Overview', fontsize=16, fontweight='bold')
        
        # 1. Glucose readings over time
        ax1 = axes[0, 0]
        for dose in range(4):
            mask = df['Daily_Dose'] == dose
            if mask.any():
                ax1.scatter(df[mask]['DateTime'], df[mask]['GlucoseA'], 
                           c=self.dose_colors[dose], label=self.dose_labels[dose], alpha=0.6, s=20)
        
        # Add moving average
        df['MA7'] = df['GlucoseA'].rolling(window=7).mean()
        ax1.plot(df['DateTime'], df['MA7'], color='black', linewidth=2, linestyle='--', alpha=0.8, label='7-Day Trend')
        
        ax1.set_title('1. Glucose Readings Over Time')
        ax1.set_xlabel('Date')
        ax1.set_ylabel('Glucose (mmol/L)')
        ax1.legend(fontsize=8)
        ax1.grid(True, alpha=0.3)
        
        # 2. Daily average glucose
        ax2 = axes[0, 1]
        daily_stats = df.groupby('DateOnly').agg({
            'GlucoseA': 'mean',
            'Daily_Dose': 'first'
        }).reset_index()
        daily_stats['DateOnly'] = pd.to_datetime(daily_stats['DateOnly'])
        
        for dose in range(4):
            mask = daily_stats['Daily_Dose'] == dose
            if mask.any():
                ax2.scatter(daily_stats[mask]['DateOnly'], daily_stats[mask]['GlucoseA'], 
                           c=self.dose_colors[dose], s=40, edgecolors='k', alpha=0.8)
        
        ax2.plot(daily_stats['DateOnly'], daily_stats['GlucoseA'], color='#7f7f7f', alpha=0.5, linewidth=1)
        ax2.set_title('2. Daily Average Glucose')
        ax2.set_xlabel('Date')
        ax2.set_ylabel('Average Glucose (mmol/L)')
        ax2.grid(True, alpha=0.3)
        
        # 3. Distribution by dose
        ax3 = axes[1, 0]
        data_to_plot = [df[df['Daily_Dose'] == d]['GlucoseA'] for d in range(4)]
        parts = ax3.violinplot(data_to_plot, showmeans=True, showmedians=True)
        
        for i, pc in enumerate(parts['bodies']):
            pc.set_facecolor(self.dose_colors[i])
            pc.set_edgecolor('black')
            pc.set_alpha(0.7)
        
        ax3.set_title('3. Glucose Distribution by Dose')
        ax3.set_xticks(range(1, 5))
        ax3.set_xticklabels([self.dose_labels[d] for d in range(4)], rotation=45, ha='right')
        ax3.set_ylabel('Glucose (mmol/L)')
        ax3.grid(True, axis='y', alpha=0.3)
        
        # 4. Key Statistics Table
        ax4 = axes[1, 1]
        ax4.axis('off')
        
        # Calculate key statistics
        dose_stats = df.groupby('Daily_Dose')['GlucoseA'].agg(['count', 'mean', 'std']).round(2)
        
        # Add clinical KPIs
        time_in_range = len(df[(df['GlucoseA'] >= 4.0) & (df['GlucoseA'] <= 10.0)]) / len(df) * 100
        hypoglycemia_rate = len(df[df['GlucoseA'] < 3.9]) / len(df) * 100
        hyperglycemia_rate = len(df[df['GlucoseA'] > 10.0]) / len(df) * 100
        
        # Create table data
        table_data = []
        for dose in range(4):
            if dose in dose_stats.index:
                stats = dose_stats.loc[dose]
                table_data.append([
                    self.dose_labels[dose],
                    f"{stats['count']:.0f}",
                    f"{stats['mean']:.1f}",
                    f"{stats['std']:.1f}"
                ])
        
        # Add overall stats
        table_data.append(['Overall', f"{len(df)}", f"{df['GlucoseA'].mean():.1f}", f"{df['GlucoseA'].std():.1f}"])
        
        table = ax4.table(cellText=table_data,
                         colLabels=['Dose Level', 'Count', 'Mean', 'Std Dev'],
                         cellLoc='center',
                         loc='center')
        table.auto_set_font_size(False)
        table.set_fontsize(10)
        table.scale(1.2, 1.5)
        
        # Add KPI section
        kpi_text = f"""
        Clinical KPIs:
        • Time in Range (4-10 mmol/L): {time_in_range:.1f}%
        • Hypoglycemia Rate (<3.9): {hypoglycemia_rate:.1f}%
        • Hyperglycemia Rate (>10): {hyperglycemia_rate:.1f}%
        • Total Readings: {len(df)}
        • Date Range: {df['DateTime'].min().strftime('%Y-%m-%d')} to {df['DateTime'].max().strftime('%Y-%m-%d')}
        """
        
        ax4.text(0.1, 0.2, kpi_text, transform=ax4.transAxes, fontsize=10,
                verticalalignment='top', bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgray", alpha=0.5))
        
        ax4.set_title('4. Key Statistics')
        
        plt.tight_layout()
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _create_analysis_page(self, df, pdf):
        """Create detailed analysis page"""
        fig, axes = plt.subplots(2, 2, figsize=(8.5, 11))
        fig.suptitle('Glucose Monitoring Clinical Report - Page 2: Detailed Analysis', fontsize=16, fontweight='bold')
        
        # 1. Time of day patterns
        ax1 = axes[0, 0]
        df['Hour'] = df['DateTime'].dt.hour + df['DateTime'].dt.minute / 60
        
        for dose in range(4):
            mask = df['Daily_Dose'] == dose
            if mask.any():
                ax1.scatter(df[mask]['Hour'], df[mask]['GlucoseA'], 
                           c=self.dose_colors[dose], label=self.dose_labels[dose], alpha=0.6, s=20)
        
        # Add hourly averages
        hourly_avg = df.groupby(df['DateTime'].dt.hour)['GlucoseA'].mean()
        ax1.plot(hourly_avg.index, hourly_avg.values, color='black', linewidth=3, label='Hourly Average')
        
        ax1.set_title('1. Glucose Patterns by Time of Day')
        ax1.set_xlabel('Hour of Day')
        ax1.set_ylabel('Glucose (mmol/L)')
        ax1.set_xticks(range(0, 25, 2))
        ax1.legend(fontsize=8)
        ax1.grid(True, alpha=0.3)
        
        # 2. Food vs Fasting comparison
        ax2 = axes[0, 1]
        if 'Note' in df.columns:
            food_data = df[df['Note'] == 'food']
            fast_data = df[df['Note'] == 'fast']
            
            if len(food_data) > 0 and len(fast_data) > 0:
                # Box plot comparison
                data_to_compare = [fast_data['GlucoseA'], food_data['GlucoseA']]
                bp = ax2.boxplot(data_to_compare, labels=['Fasting', 'Food'], patch_artist=True)
                
                for patch in bp['boxes']:
                    patch.set_facecolor('lightblue')
                    patch.set_alpha(0.7)
                
                # Add statistical comparison
                food_mean = food_data['GlucoseA'].mean()
                fast_mean = fast_data['GlucoseA'].mean()
                difference = food_mean - fast_mean
                
                ax2.text(0.5, 0.95, f'Food vs Fasting\nDifference: {difference:.1f} mmol/L', 
                        transform=ax2.transAxes, ha='center', va='top',
                        bbox=dict(boxstyle="round,pad=0.3", facecolor="yellow", alpha=0.5))
            else:
                ax2.text(0.5, 0.5, 'Insufficient Food/Fasting Data', ha='center', va='center', 
                        transform=ax2.transAxes, fontsize=12)
        else:
            ax2.text(0.5, 0.5, 'No Food/Fasting Notes Available', ha='center', va='center', 
                    transform=ax2.transAxes, fontsize=12)
        
        ax2.set_title('2. Food vs Fasting Comparison')
        ax2.set_ylabel('Glucose (mmol/L)')
        ax2.grid(True, axis='y', alpha=0.3)
        
        # 3. Spike recovery analysis
        ax3 = axes[1, 0]
        
        # Calculate glucose changes for food readings
        if 'Note' in df.columns:
            food_spikes = df[df['Note'] == 'food'].copy()
            if len(food_spikes) > 1:
                food_spikes['Next_Glucose'] = food_spikes['GlucoseA'].shift(-1)
                food_spikes['Time_Diff'] = food_spikes['DateTime'].shift(-1) - food_spikes['DateTime']
                food_spikes['Next_Reading_Hours'] = food_spikes['Time_Diff'].dt.total_seconds() / 3600
                food_spikes['Glucose_Change'] = food_spikes['Next_Glucose'] - food_spikes['GlucoseA']
                
                # Filter for readings within 24 hours
                recovery_data = food_spikes[food_spikes['Next_Reading_Hours'] <= 24].dropna()
                
                if len(recovery_data) > 0:
                    # Plot recovery pattern
                    ax3.scatter(recovery_data['Next_Reading_Hours'], recovery_data['Glucose_Change'], 
                               alpha=0.6, s=30, c='red')
                    
                    # Add reference lines
                    ax3.axhline(y=0, color='black', linestyle='-', alpha=0.5, label='No Change')
                    ax3.axhline(y=4, color='red', linestyle='--', alpha=0.7, label='4 mmol/L Spike')
                    
                    # Add trend line
                    if len(recovery_data) > 5:
                        z = np.polyfit(recovery_data['Next_Reading_Hours'], recovery_data['Glucose_Change'], 1)
                        p = np.poly1d(z)
                        ax3.plot(recovery_data['Next_Reading_Hours'], p(recovery_data['Next_Reading_Hours']), 
                                "r--", alpha=0.8, label='Trend')
                    
                    # Add statistics
                    avg_spike = recovery_data['Glucose_Change'].mean()
                    spikes_over_4 = len(recovery_data[recovery_data['Glucose_Change'] >= 4])
                    
                    ax3.text(0.05, 0.95, f'Avg Spike: {avg_spike:.1f} mmol/L\nSpikes >4 mmol/L: {spikes_over_4}', 
                            transform=ax3.transAxes, va='top', ha='left',
                            bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue", alpha=0.7))
                else:
                    ax3.text(0.5, 0.5, 'Insufficient Recovery Data', ha='center', va='center', 
                            transform=ax3.transAxes, fontsize=12)
            else:
                ax3.text(0.5, 0.5, 'Insufficient Food Data for Recovery Analysis', ha='center', va='center', 
                        transform=ax3.transAxes, fontsize=12)
        else:
            ax3.text(0.5, 0.5, 'No Food Notes Available', ha='center', va='center', 
                    transform=ax3.transAxes, fontsize=12)
        
        ax3.set_title('3. Post-Meal Spike Recovery')
        ax3.set_xlabel('Hours After Food Reading')
        ax3.set_ylabel('Glucose Change (mmol/L)')
        ax3.grid(True, alpha=0.3)
        ax3.legend()
        
        # 4. Dose effectiveness analysis
        ax4 = axes[1, 1]
        dose_effectiveness = []
        dose_names = []
        
        for dose in range(4):
            dose_data = df[df['Daily_Dose'] == dose]
            if len(dose_data) > 0:
                effectiveness = {
                    'Dose': self.dose_labels[dose],
                    'Mean_Glucose': dose_data['GlucoseA'].mean(),
                    'Std_Dev': dose_data['GlucoseA'].std(),
                    'Count': len(dose_data),
                    'Time_in_Range': len(dose_data[(dose_data['GlucoseA'] >= 4.0) & (dose_data['GlucoseA'] <= 10.0)]) / len(dose_data) * 100
                }
                dose_effectiveness.append(effectiveness)
                dose_names.append(self.dose_labels[dose])
        
        if dose_effectiveness:
            # Create effectiveness plot
            x_pos = range(len(dose_effectiveness))
            means = [d['Mean_Glucose'] for d in dose_effectiveness]
            stds = [d['Std_Dev'] for d in dose_effectiveness]
            
            bars = ax4.bar(x_pos, means, yerr=stds, capsize=5, alpha=0.7, 
                          color=[self.dose_colors[i] for i in range(len(dose_effectiveness))])
            
            # Add time in range as text
            for i, (bar, effectiveness) in enumerate(zip(bars, dose_effectiveness)):
                height = bar.get_height()
                ax4.text(bar.get_x() + bar.get_width()/2., height + stds[i] + 0.5,
                        f"TIR: {effectiveness['Time_in_Range']:.1f}%\nn={effectiveness['Count']}",
                        ha='center', va='bottom', fontsize=9, 
                        bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))
            
            ax4.set_xticks(x_pos)
            ax4.set_xticklabels(dose_names, rotation=45, ha='right')
        else:
            ax4.text(0.5, 0.5, 'No Dose Data Available', ha='center', va='center', 
                    transform=ax4.transAxes, fontsize=12)
        
        ax4.set_title('4. Dose Effectiveness Analysis')
        ax4.set_ylabel('Mean Glucose (mmol/L)')
        ax4.grid(True, axis='y', alpha=0.3)
        
        plt.tight_layout()
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _create_recommendations_page(self, df, pdf):
        """Create recommendations page"""
        fig = plt.figure(figsize=(8.5, 11))
        fig.suptitle('Glucose Monitoring Clinical Report - Page 3: Clinical Recommendations', fontsize=16, fontweight='bold')
        
        # Create a large text area for recommendations
        ax = fig.add_subplot(111)
        ax.axis('off')
        
        # Calculate clinical KPIs
        clinical_kpis = self._calculate_clinical_kpis(df)
        
        # Generate recommendations
        recommendations = self._generate_clinical_recommendations(df, clinical_kpis)
        
        # Create comprehensive text
        report_text = f"""
CLINICAL SUMMARY AND RECOMMENDATIONS
{'='*50}

KEY PERFORMANCE INDICATORS:
• Time in Target Range (4-10 mmol/L): {clinical_kpis['time_in_range_4_10_mmol']:.1f}%
• Time in Strict Range (3.9-7.8 mmol/L): {clinical_kpis['time_in_range_3_9_7_8_mmol']:.1f}%
• Hypoglycemia Rate (<3.9 mmol/L): {clinical_kpis['hypoglycemia_rate_percent']:.1f}%
• Hyperglycemia Rate (>10 mmol/L): {clinical_kpis['hyperglycemia_rate_percent']:.1f}%
• Average Glucose: {clinical_kpis['average_glucose_mmol']:.1f} mmol/L
• Glucose Variability (CV): {clinical_kpis['glucose_variability_cv_percent']:.1f}%

MEDICATION EFFECTIVENESS:
• Best Performing Dose: {clinical_kpis['best_performing_dose']}
• Most Stable Dose: {clinical_kpis['most_stable_dose']}

CLINICAL RECOMMENDATIONS:
"""
        
        # Add each recommendation
        for i, rec in enumerate(recommendations, 1):
            report_text += f"{i}. {rec}\n\n"
        
        # Add monitoring advice
        report_text += f"""
MONITORING RECOMMENDATIONS:
• Continue regular glucose monitoring as prescribed
• Report any unusual patterns or concerning readings to your healthcare provider
• Maintain consistent meal timing and medication schedule
• Consider keeping a detailed food and activity diary

NEXT STEPS:
• Schedule follow-up appointment with your healthcare provider
• Discuss these results and any concerns you may have
• Review medication effectiveness and potential adjustments
• Consider additional testing if recommended by your provider

---
Report generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
This report is for clinical review and should be discussed with your healthcare provider.
"""
        
        # Add text to the plot
        ax.text(0.05, 0.95, report_text, transform=ax.transAxes, fontsize=10,
                verticalalignment='top', fontfamily='monospace',
                bbox=dict(boxstyle="round,pad=0.5", facecolor="lightblue", alpha=0.1))
        
        plt.tight_layout()
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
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
            'most_stable_dose': self.dose_labels[most_stable_dose]
        }
    
    def _generate_clinical_recommendations(self, df, clinical_kpis):
        """Generate clinical recommendations based on analysis"""
        recommendations = []
        
        # Time in range recommendations
        if clinical_kpis['time_in_range_4_10_mmol'] < 70:
            recommendations.append("Time in target range is below 70%. Consider discussing medication adjustments with your healthcare provider.")
        elif clinical_kpis['time_in_range_4_10_mmol'] > 80:
            recommendations.append("Excellent glucose control! Time in range above 80%.")
        else:
            recommendations.append("Good glucose control. Aim to increase time in range above 80%.")
        
        # Hypoglycemia recommendations
        if clinical_kpis['hypoglycemia_rate_percent'] > 5:
            recommendations.append("High hypoglycemia rate detected. Monitor for low glucose episodes and consider dose adjustments.")
        
        # Hyperglycemia recommendations
        if clinical_kpis['hyperglycemia_rate_percent'] > 25:
            recommendations.append("High hyperglycemia rate. Consider dietary modifications and medication review.")
        
        # Dose effectiveness
        dose_stats = df.groupby('Daily_Dose')['GlucoseA'].agg(['mean', 'std']).round(2)
        if len(dose_stats) > 1:
            best_dose = dose_stats['mean'].idxmin()
            recommendations.append(f"{self.dose_labels[best_dose]} appears most effective with average glucose of {dose_stats.loc[best_dose, 'mean']:.1f} mmol/L.")
        
        # Variability recommendations
        if clinical_kpis['glucose_variability_cv_percent'] > 36:
            recommendations.append("High glucose variability detected. Consistent meal timing and medication adherence may help.")
        
        # Food spike recommendations if data available
        if 'Note' in df.columns:
            food_data = df[df['Note'] == 'food']
            if len(food_data) > 0:
                avg_food_glucose = food_data['GlucoseA'].mean()
                fast_data = df[df['Note'] == 'fast']
                if len(fast_data) > 0:
                    avg_fast_glucose = fast_data['GlucoseA'].mean()
                    spike_difference = avg_food_glucose - avg_fast_glucose
                    if spike_difference > 3:
                        recommendations.append(f"Significant post-meal spikes detected (avg {spike_difference:.1f} mmol/L difference). Consider meal composition and timing adjustments.")
        
        # Always include general recommendations
        recommendations.append("Continue regular monitoring and maintain consistent meal and medication schedules.")
        recommendations.append("Report any unusual patterns or concerning readings to your healthcare provider.")
        
        return recommendations
    
    def export_clinical_report(self, df, filename):
        """Export clinical report to specified filename"""
        return self.generate_clinical_report(df, filename)