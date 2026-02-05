import matplotlib.pyplot as plt
import matplotlib.backends.backend_pdf
import pandas as pd
import numpy as np
from datetime import datetime
import seaborn as sns
from matplotlib.patches import Rectangle
import matplotlib.patches as mpatches
import os

class ClinicallyEnhancedReporter:
    """
    Clinically enhanced reporter with simplified labels and improved layout
    """
    
    def __init__(self, output_directory=None):
        # Simplified dose colors and labels
        self.dose_colors = {0: '#d62728', 1: '#ff7f0e', 2: '#2ca02c', 3: '#1f77b4'}
        self.dose_labels = {0: 'No Dose', 1: '1 Dose', 2: '2 Doses', 3: '3 Doses'}
        self.target_range = (4.0, 10.0)  # Target glucose range
        self.output_directory = output_directory or os.getcwd()
        
    def set_output_directory(self, directory):
        """Set the output directory for all exports"""
        if os.path.exists(directory) and os.path.isdir(directory):
            self.output_directory = directory
            return True
        else:
            try:
                os.makedirs(directory, exist_ok=True)
                self.output_directory = directory
                return True
            except Exception as e:
                print(f"Error creating output directory: {e}")
                return False
    
    def get_output_directory(self):
        """Get the current output directory"""
        return self.output_directory
    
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
    
    def generate_clinical_report(self, df, output_path=None, individual_graphs=False):
        """Generate clinical report with user-controlled output directory"""
        df = self.prepare_data(df)
        
        # Determine output path
        if output_path is None:
            filename = f"clinical_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            output_path = os.path.join(self.output_directory, filename)
        elif not os.path.isabs(output_path):
            # If relative path, join with output directory
            output_path = os.path.join(self.output_directory, output_path)
        
        # Generate individual graphs if requested
        if individual_graphs:
            self._export_individual_graphs(df)
        
        with matplotlib.backends.backend_pdf.PdfPages(output_path) as pdf:
            # Page 1: Overview and Statistics (clean layout)
            self._create_overview_page(df, pdf)
            
            # Page 2: Detailed Analysis (clean spacing)
            self._create_analysis_page(df, pdf)
            
            # Page 3: Clinical Recommendations
            self._create_recommendations_page(df, pdf)
        
        print(f"Clinical report saved to: {output_path}")
        return output_path
    
    def _create_overview_page(self, df, pdf):
        """Create overview page with clean layout"""
        fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))
        # No main title - cleaner look
        
        # 1. Glucose readings over time
        ax1 = axes[0, 0]
        self._plot_glucose_timeline(df, ax1)
        
        # 2. Daily average glucose
        ax2 = axes[0, 1]
        self._plot_daily_averages(df, ax2)
        
        # 3. Distribution by dose
        ax3 = axes[1, 0]
        self._plot_dose_distribution(df, ax3)
        
        # 4. Key Statistics Table (simplified)
        ax4 = axes[1, 1]
        self._create_statistics_table(df, ax4)
        
        plt.tight_layout()
        pdf.savefig(fig, bbox_inches='tight', dpi=300)
        plt.close()
    
    def _plot_glucose_timeline(self, df, ax):
        """Plot glucose timeline with simplified labels"""
        # Plot individual points
        for dose in range(4):
            mask = df['Daily_Dose'] == dose
            if mask.any():
                ax.scatter(df[mask]['DateTime'], df[mask]['GlucoseA'], 
                          c=self.dose_colors[dose], label=self.dose_labels[dose], 
                          alpha=0.7, s=25, edgecolors='black', linewidth=0.5)
        
        # Add moving average
        df['MA7'] = df['GlucoseA'].rolling(window=7, center=True).mean()
        ax.plot(df['DateTime'], df['MA7'], color='black', linewidth=2, linestyle='--', 
                alpha=0.8, label='7-Day Trend')
        
        # Add target range
        ax.axhspan(self.target_range[0], self.target_range[1], alpha=0.1, color='green', 
                  label='Target Range (4-10)')
        
        # Add clinical zones
        ax.axhspan(0, 3.9, alpha=0.15, color='red', label='Hypo (<3.9)')
        ax.axhspan(10.0, 25, alpha=0.15, color='orange', label='Hyper (>10)')
        
        ax.set_title('Glucose Readings Over Time', fontsize=12, fontweight='bold')
        ax.set_xlabel('Date', fontsize=10)
        ax.set_ylabel('Glucose (mmol/L)', fontsize=10)
        ax.legend(fontsize=9, loc='upper right')
        ax.grid(True, alpha=0.3)
        ax.set_ylim(0, max(df['GlucoseA'].max() + 2, 20))
        ax.tick_params(axis='x', rotation=45)
    
    def _plot_daily_averages(self, df, ax):
        """Plot daily averages with simplified styling"""
        daily_stats = df.groupby('DateOnly').agg({
            'GlucoseA': ['mean', 'std', 'count'],
            'Daily_Dose': 'first'
        }).reset_index()
        
        daily_stats.columns = ['DateOnly', 'Mean_Glucose', 'Std_Glucose', 'Count', 'Daily_Dose']
        daily_stats['DateOnly'] = pd.to_datetime(daily_stats['DateOnly'])
        
        # Plot with error bars
        for dose in range(4):
            mask = daily_stats['Daily_Dose'] == dose
            if mask.any():
                dose_data = daily_stats[mask]
                ax.errorbar(dose_data['DateOnly'], dose_data['Mean_Glucose'], 
                           yerr=dose_data['Std_Glucose'], fmt='o', 
                           color=self.dose_colors[dose], label=self.dose_labels[dose],
                           markersize=5, capsize=3, alpha=0.8, elinewidth=1.5)
        
        ax.axhspan(self.target_range[0], self.target_range[1], alpha=0.1, color='green')
        
        ax.set_title('Daily Average Glucose', fontsize=12, fontweight='bold')
        ax.set_xlabel('Date', fontsize=10)
        ax.set_ylabel('Average Glucose (mmol/L)', fontsize=10)
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)
        ax.tick_params(axis='x', rotation=45)
    
    def _plot_dose_distribution(self, df, ax):
        """Plot dose distribution with simplified labels"""
        data_to_plot = [df[df['Daily_Dose'] == d]['GlucoseA'].dropna() for d in range(4)]
        
        # Remove empty datasets
        valid_data = [(i, data) for i, data in enumerate(data_to_plot) if len(data) > 0]
        
        if valid_data:
            positions = [i + 1 for i, _ in valid_data]
            valid_datasets = [data for _, data in valid_data]
            
            parts = ax.violinplot(valid_datasets, positions=positions, showmeans=True, 
                                showmedians=True, showextrema=True)
            
            # Color each violin
            for i, (dose_idx, pc) in enumerate(zip([idx for idx, _ in valid_data], parts['bodies'])):
                pc.set_facecolor(self.dose_colors[dose_idx])
                pc.set_edgecolor('black')
                pc.set_alpha(0.7)
            
            ax.axhspan(self.target_range[0], self.target_range[1], alpha=0.1, color='green')
            
            ax.set_title('Glucose Distribution by Dose', fontsize=12, fontweight='bold')
            ax.set_xticks(positions)
            ax.set_xticklabels([self.dose_labels[idx] for idx, _ in valid_data], 
                             rotation=45, ha='right', fontsize=9)
            ax.set_ylabel('Glucose (mmol/L)', fontsize=10)
            ax.grid(True, axis='y', alpha=0.3)
        else:
            ax.text(0.5, 0.5, 'No Data Available', ha='center', va='center', 
                   transform=ax.transAxes, fontsize=12)
    
    def _create_statistics_table(self, df, ax):
        """Create simplified statistics table"""
        ax.axis('off')
        
        # Calculate statistics
        dose_stats = df.groupby('Daily_Dose')['GlucoseA'].agg(['count', 'mean', 'std', 'min', 'max']).round(2)
        
        # Clinical KPIs
        time_in_range = len(df[(df['GlucoseA'] >= 4.0) & (df['GlucoseA'] <= 10.0)]) / len(df) * 100
        hypoglycemia_rate = len(df[df['GlucoseA'] < 3.9]) / len(df) * 100
        hyperglycemia_rate = len(df[df['GlucoseA'] > 10.0]) / len(df) * 100
        modal_glucose = df['GlucoseA'].mode().iloc[0] if len(df['GlucoseA'].mode()) > 0 else df['GlucoseA'].median()
        
        # Create simplified table data
        table_data = []
        for dose in range(4):
            if dose in dose_stats.index:
                stats = dose_stats.loc[dose]
                table_data.append([
                    self.dose_labels[dose],
                    f"{stats['count']:.0f}",
                    f"{stats['mean']:.1f}",
                    f"{stats['std']:.1f}",
                    f"{stats['min']:.1f}",
                    f"{stats['max']:.1f}"
                ])
        
        # Add overall stats
        table_data.append(['Overall', f"{len(df)}", f"{df['GlucoseA'].mean():.1f}", 
                         f"{df['GlucoseA'].std():.1f}", f"{df['GlucoseA'].min():.1f}", 
                         f"{df['GlucoseA'].max():.1f}"])
        
        # Create table with wider columns
        table = ax.table(cellText=table_data,
                        colLabels=['Dose', 'Count', 'Mean', 'Std', 'Min', 'Max'],
                        cellLoc='center',
                        loc='center')
        table.auto_set_font_size(False)
        table.set_fontsize(9)
        table.scale(1.3, 1.6)  # Wider table
        
        # Style the table
        for i in range(len(table_data) + 1):
            for j in range(6):
                cell = table[(i, j)]
                if i == 0:  # Header
                    cell.set_facecolor('#4CAF50')
                    cell.set_text_props(weight='bold', color='white')
                elif i == len(table_data):  # Overall row
                    cell.set_facecolor('#E8F5E8')
        
        # Split KPI section into two columns under the table
        left_kpi_text = f"""📊 CLINICAL KPIs
🎯 Target Range: {time_in_range:.1f}%
⚠️  Hypo Rate: {hypoglycemia_rate:.1f}%
⚠️  Hyper Rate: {hyperglycemia_rate:.1f}%"""
        
        right_kpi_text = f"""📈 Average: {df['GlucoseA'].mean():.1f} mmol/L
🎲 Modal: {modal_glucose:.1f} mmol/L
📊 CV: {(df['GlucoseA'].std() / df['GlucoseA'].mean()) * 100:.1f}%"""
        
        # Position left column - moved 2 lines lower (0.06 units)
        ax.text(0.02, 0.19, left_kpi_text, transform=ax.transAxes, 
                fontsize=8, verticalalignment='top', fontfamily='monospace',
                bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue", alpha=0.1))
        
        # Position right column - moved 2 lines lower (0.06 units)
        ax.text(0.52, 0.19, right_kpi_text, transform=ax.transAxes,
                fontsize=8, verticalalignment='top', fontfamily='monospace',
                bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgreen", alpha=0.1))
        
        ax.set_title('Clinical Statistics', fontsize=12, fontweight='bold', y=0.95)
    
    def _create_analysis_page(self, df, pdf):
        """Create analysis page with clean spacing"""
        fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))
        # No main title - cleaner look
        
        # 1. Time of day patterns
        ax1 = axes[0, 0]
        self._plot_time_patterns(df, ax1)
        
        # 2. Food vs Fasting comparison
        ax2 = axes[0, 1]
        self._plot_food_fasting_comparison(df, ax2)
        
        # 3. Spike recovery analysis
        ax3 = axes[1, 0]
        self._plot_spike_recovery(df, ax3)
        
        # 4. Dose effectiveness analysis
        ax4 = axes[1, 1]
        self._plot_dose_effectiveness(df, ax4)
        
        plt.tight_layout()
        pdf.savefig(fig, bbox_inches='tight', dpi=300)
        plt.close()
    
    def _plot_time_patterns(self, df, ax):
        """Plot time patterns with simplified styling"""
        df['Hour'] = df['DateTime'].dt.hour + df['DateTime'].dt.minute / 60
        
        # Plot individual points
        for dose in range(4):
            mask = df['Daily_Dose'] == dose
            if mask.any():
                ax.scatter(df[mask]['Hour'], df[mask]['GlucoseA'], 
                          c=self.dose_colors[dose], label=self.dose_labels[dose], 
                          alpha=0.6, s=15, edgecolors='black', linewidth=0.3)
        
        # Add hourly averages
        hourly_stats = df.groupby(df['DateTime'].dt.hour)['GlucoseA'].agg(['mean', 'std', 'count'])
        hours = hourly_stats.index
        means = hourly_stats['mean']
        stds = hourly_stats['std']
        
        # Plot hourly average
        ax.plot(hours, means, color='black', linewidth=2, label='Hourly Average', zorder=10)
        ax.fill_between(hours, means - stds, means + stds, alpha=0.2, color='gray', 
                       label='±1 Std Dev')
        
        # Add target range
        ax.axhspan(self.target_range[0], self.target_range[1], alpha=0.1, color='green', 
                  label='Target Range')
        
        ax.set_title('Glucose Patterns by Time', fontsize=12, fontweight='bold')
        ax.set_xlabel('Hour of Day', fontsize=10)
        ax.set_ylabel('Glucose (mmol/L)', fontsize=10)
        ax.set_xticks(range(0, 25, 3))
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)
    
    def _plot_food_fasting_comparison(self, df, ax):
        """Plot food vs fasting comparison with simplified labels"""
        if 'Note' in df.columns:
            food_data = df[df['Note'] == 'food']
            fast_data = df[df['Note'] == 'fast']
            
            if len(food_data) > 0 and len(fast_data) > 0:
                # Simple box plot
                data_to_compare = [fast_data['GlucoseA'], food_data['GlucoseA']]
                bp = ax.boxplot(data_to_compare, labels=['Fasting', 'Food'], patch_artist=True)
                
                # Color the boxes
                bp['boxes'][0].set_facecolor('lightblue')
                bp['boxes'][0].set_alpha(0.7)
                bp['boxes'][1].set_facecolor('lightcoral')
                bp['boxes'][1].set_alpha(0.7)
                
                # Add statistical comparison
                food_mean = food_data['GlucoseA'].mean()
                fast_mean = fast_data['GlucoseA'].mean()
                difference = food_mean - fast_mean
                
                # Simple stats text
                stats_text = f"Food: {len(food_data)}\nFasting: {len(fast_data)}\nΔ: {difference:.1f}"
                ax.text(0.5, 0.95, stats_text, transform=ax.transAxes, ha='center', va='top',
                       bbox=dict(boxstyle="round,pad=0.2", facecolor="yellow", alpha=0.5),
                       fontsize=8)
            else:
                ax.text(0.5, 0.5, 'Insufficient Data', ha='center', va='center', 
                       transform=ax.transAxes, fontsize=10)
        else:
            ax.text(0.5, 0.5, 'No Food/Fasting Data', ha='center', va='center', 
                   transform=ax.transAxes, fontsize=10)
        
        ax.set_title('Food vs Fasting Comparison', fontsize=12, fontweight='bold')
        ax.set_ylabel('Glucose (mmol/L)', fontsize=10)
        ax.grid(True, axis='y', alpha=0.3)
    
    def _plot_spike_recovery(self, df, ax):
        """Plot spike recovery with ALL data points"""
        if 'Note' in df.columns:
            food_readings = df[df['Note'] == 'food'].copy()
            
            if len(food_readings) > 0:
                recovery_points = []
                
                # For each food reading, find ALL subsequent readings within 24 hours
                for idx, food_row in food_readings.iterrows():
                    food_time = food_row['DateTime']
                    food_glucose = food_row['GlucoseA']
                    
                    # Find ALL readings within 24 hours after this food reading
                    future_readings = df[
                        (df['DateTime'] > food_time) & 
                        (df['DateTime'] <= food_time + pd.Timedelta(hours=24))
                    ].sort_values('DateTime')
                    
                    # Add EACH subsequent reading as a recovery point
                    for _, future_row in future_readings.iterrows():
                        hours_after = (future_row['DateTime'] - food_time).total_seconds() / 3600
                        glucose_change = future_row['GlucoseA'] - food_glucose
                        
                        recovery_points.append({
                            'hours_after': hours_after,
                            'glucose_change': glucose_change,
                            'food_glucose': food_glucose,
                            'recovery_glucose': future_row['GlucoseA']
                        })
                
                if recovery_points:
                    recovery_df = pd.DataFrame(recovery_points)
                    
                    # Plot ALL recovery points
                    ax.scatter(recovery_df['hours_after'], recovery_df['glucose_change'], 
                              alpha=0.6, s=30, c='red', edgecolors='black', linewidth=0.5,
                              label=f'{len(recovery_points)} Recovery Points')
                    
                    # Add reference lines
                    ax.axhline(y=0, color='black', linestyle='-', alpha=0.7, linewidth=1.5, label='No Change')
                    ax.axhline(y=4, color='red', linestyle='--', alpha=0.8, linewidth=1.5, label='4 mmol/L Spike')
                    ax.axhline(y=-4, color='blue', linestyle='--', alpha=0.8, linewidth=1.5, label='4 mmol/L Drop')
                    
                    # Add trend line
                    if len(recovery_df) > 10:
                        z = np.polyfit(recovery_df['hours_after'], recovery_df['glucose_change'], 1)
                        p = np.poly1d(z)
                        x_trend = np.linspace(0, 24, 100)
                        ax.plot(x_trend, p(x_trend), "r-", alpha=0.8, linewidth=2, label='Recovery Trend')
                    
                    # Simple statistics
                    avg_spike = recovery_df['glucose_change'].mean()
                    spikes_over_4 = len(recovery_df[recovery_df['glucose_change'] >= 4])
                    
                    stats_text = f"Points: {len(recovery_df)}\nAvg Δ: {avg_spike:.1f}\nSpikes >4: {spikes_over_4}"
                    ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, va='top', ha='left',
                           bbox=dict(boxstyle="round,pad=0.2", facecolor="lightblue", alpha=0.7),
                           fontsize=8)
                    
                else:
                    ax.text(0.5, 0.5, 'No Recovery Data', ha='center', va='center', 
                           transform=ax.transAxes, fontsize=10)
            else:
                ax.text(0.5, 0.5, 'No Food Readings', ha='center', va='center', 
                       transform=ax.transAxes, fontsize=10)
        else:
            ax.text(0.5, 0.5, 'No Food Data', ha='center', va='center', 
                   transform=ax.transAxes, fontsize=10)
        
        ax.set_title('Post-Meal Recovery Analysis', fontsize=12, fontweight='bold')
        ax.set_xlabel('Hours After Food', fontsize=10)
        ax.set_ylabel('Glucose Change (mmol/L)', fontsize=10)
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=8, loc='upper right')
        ax.set_xlim(0, 24)
    
    def _plot_dose_effectiveness(self, df, ax):
        """Plot dose effectiveness with simplified labels"""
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
            
            # Create bars with error bars
            bars = ax.bar(x_pos, means, yerr=stds, capsize=4, alpha=0.8,
                         color=[self.dose_colors[i] for i in range(len(dose_effectiveness))],
                         edgecolor='black', linewidth=1)
            
            # Add TIR as text on bars
            for i, (bar, effectiveness) in enumerate(zip(bars, dose_effectiveness)):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + stds[i] + 0.2,
                       f"TIR: {effectiveness['Time_in_Range']:.1f}%\nn={effectiveness['Count']}",
                       ha='center', va='bottom', fontsize=8,
                       bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.9))
            
            # Add target range
            ax.axhspan(self.target_range[0], self.target_range[1], alpha=0.1, color='green', 
                      label='Target Range')
            
            ax.set_xticks(x_pos)
            ax.set_xticklabels(dose_names, rotation=45, ha='right', fontsize=9)
            ax.set_title('Dose Effectiveness', fontsize=12, fontweight='bold')
            ax.set_ylabel('Mean Glucose (mmol/L)', fontsize=10)
            ax.grid(True, axis='y', alpha=0.3)
            ax.legend(fontsize=8)
        else:
            ax.text(0.5, 0.5, 'No Dose Data', ha='center', va='center', 
                   transform=ax.transAxes, fontsize=12)
    
    def _create_recommendations_page(self, df, pdf):
        """Create recommendations page with clinical focus"""
        fig = plt.figure(figsize=(8.5, 11))
        # No main title - cleaner look
        
        # Create a large text area for recommendations
        ax = fig.add_subplot(111)
        ax.axis('off')
        
        # Calculate clinical KPIs
        clinical_kpis = self._calculate_clinical_kpis(df)
        
        # Generate recommendations
        recommendations = self._generate_clinical_recommendations(df, clinical_kpis)
        
        # Create comprehensive report text
        report_text = f"""📊 CLINICAL SUMMARY
{'='*50}

🎯 KEY METRICS:
• Time in Target Range: {clinical_kpis['time_in_range_4_10_mmol']:.1f}%
• Time in Strict Range: {clinical_kpis['time_in_range_3_9_7_8_mmol']:.1f}%
• Hypoglycemia Rate: {clinical_kpis['hypoglycemia_rate_percent']:.1f}%
• Hyperglycemia Rate: {clinical_kpis['hyperglycemia_rate_percent']:.1f}%
• Average Glucose: {clinical_kpis['average_glucose_mmol']:.1f} mmol/L
• Modal Glucose: {clinical_kpis['modal_glucose_mmol']:.1f} mmol/L
• Glucose Variability: {clinical_kpis['glucose_variability_cv_percent']:.1f}%

💊 MEDICATION EFFECTIVENESS:
• Best Performing Dose: {clinical_kpis['best_performing_dose']}
• Most Stable Dose: {clinical_kpis['most_stable_dose']}
• Recommendation: {clinical_kpis['dose_recommendation']}

🎯 CLINICAL RECOMMENDATIONS:"""
        
        # Add each recommendation
        for i, rec in enumerate(recommendations, 1):
            report_text += f"\n{i}. {rec}"
        
        # Add monitoring advice
        report_text += f"""

📋 MONITORING GUIDANCE:
• Continue regular glucose monitoring as prescribed
• Report unusual patterns or concerning symptoms immediately
• Maintain consistent meal and medication timing
• Monitor for hypo/hyperglycemia symptoms

🔍 NEXT STEPS:
• Schedule follow-up with healthcare provider
• Discuss medication effectiveness and potential adjustments
• Consider additional testing if recommended
• Review dietary habits with registered dietitian if needed

⚠️  IMPORTANT:
• This report is for clinical review with your healthcare provider
• Do not make medication changes without medical consultation
• Emergency situations require immediate medical attention

📅 Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}
📊 Data Period: {df['DateTime'].min().strftime('%Y-%m-%d')} to {df['DateTime'].max().strftime('%Y-%m-%d')}
📈 Total Readings: {len(df)}"""
        
        # Add text to the plot
        ax.text(0.02, 0.98, report_text, transform=ax.transAxes, fontsize=9,
                verticalalignment='top', fontfamily='monospace',
                bbox=dict(boxstyle="round,pad=0.5", facecolor="lightgreen", alpha=0.1))
        
        plt.tight_layout()
        pdf.savefig(fig, bbox_inches='tight', dpi=300)
        plt.close()
    
    def _calculate_clinical_kpis(self, df):
        """Calculate clinical key performance indicators"""
        df = self.prepare_data(df)
        
        # Time in range calculations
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
        
        # Modal value
        modal_glucose = df['GlucoseA'].mode().iloc[0] if len(df['GlucoseA'].mode()) > 0 else df['GlucoseA'].median()
        
        # Generate dose recommendation
        if best_dose == most_stable_dose:
            dose_recommendation = f"Consider maintaining {self.dose_labels[best_dose]} for optimal control"
        else:
            dose_recommendation = f"{self.dose_labels[best_dose]} for best glucose levels, {self.dose_labels[most_stable_dose]} for most consistent results"
        
        return {
            'time_in_range_4_10_mmol': round(time_in_range_4_10, 1),
            'time_in_range_3_9_7_8_mmol': round(time_in_range_3_9_7_8, 1),
            'hypoglycemia_rate_percent': round(hypoglycemia_rate, 1),
            'hyperglycemia_rate_percent': round(hyperglycemia_rate, 1),
            'average_glucose_mmol': round(df['GlucoseA'].mean(), 2),
            'modal_glucose_mmol': round(modal_glucose, 2),
            'glucose_variability_cv_percent': round(coefficient_of_variation, 1),
            'glucose_standard_deviation': round(glucose_std, 2),
            'best_performing_dose': self.dose_labels[best_dose],
            'most_stable_dose': self.dose_labels[most_stable_dose],
            'dose_recommendation': dose_recommendation
        }
    
    def _generate_clinical_recommendations(self, df, clinical_kpis):
        """Generate clinical recommendations based on analysis"""
        recommendations = []
        
        # Time in range recommendations
        if clinical_kpis['time_in_range_4_10_mmol'] < 50:
            recommendations.append("URGENT: Time in target range is critically low. Immediate consultation with healthcare provider recommended.")
        elif clinical_kpis['time_in_range_4_10_mmol'] < 70:
            recommendations.append("Time in target range is below optimal. Consider discussing medication adjustments and lifestyle modifications with your healthcare provider.")
        elif clinical_kpis['time_in_range_4_10_mmol'] > 80:
            recommendations.append("Excellent glucose control! Time in range above 80% indicates good management. Continue current approach.")
        else:
            recommendations.append("Good glucose control. Aim to increase time in range above 80% through consistent medication adherence and lifestyle management.")
        
        # Hypoglycemia recommendations
        if clinical_kpis['hypoglycemia_rate_percent'] > 10:
            recommendations.append("CRITICAL: High hypoglycemia rate detected. Monitor for low glucose episodes frequently and consult healthcare provider immediately for dose adjustments.")
        elif clinical_kpis['hypoglycemia_rate_percent'] > 5:
            recommendations.append("Moderate hypoglycemia rate detected. Monitor for low glucose episodes and consider discussing dose adjustments with healthcare provider.")
        elif clinical_kpis['hypoglycemia_rate_percent'] > 2:
            recommendations.append("Some hypoglycemia episodes noted. Be aware of symptoms and carry glucose tablets. Consider timing of meals and medication.")
        
        # Hyperglycemia recommendations
        if clinical_kpis['hyperglycemia_rate_percent'] > 50:
            recommendations.append("URGENT: Very high hyperglycemia rate. Immediate medical consultation recommended to prevent complications.")
        elif clinical_kpis['hyperglycemia_rate_percent'] > 25:
            recommendations.append("High hyperglycemia rate detected. Consider dietary modifications, increased physical activity, and medication review with healthcare provider.")
        elif clinical_kpis['hyperglycemia_rate_percent'] > 15:
            recommendations.append("Moderate hyperglycemia rate. Focus on meal composition, portion control, and consistent medication timing.")
        
        # Dose effectiveness
        dose_stats = df.groupby('Daily_Dose')['GlucoseA'].agg(['mean', 'std']).round(2)
        if len(dose_stats) > 1:
            best_dose = dose_stats['mean'].idxmin()
            most_stable_dose = dose_stats['std'].idxmin()
            
            if best_dose != most_stable_dose:
                recommendations.append(f"{self.dose_labels[best_dose]} provides best glucose control (avg {dose_stats.loc[best_dose, 'mean']:.1f} mmol/L), while {self.dose_labels[most_stable_dose]} provides most consistent results (std {dose_stats.loc[most_stable_dose, 'std']:.1f}). Discuss optimal dosing strategy with healthcare provider.")
            else:
                recommendations.append(f"{self.dose_labels[best_dose]} appears most effective with average glucose of {dose_stats.loc[best_dose, 'mean']:.1f} mmol/L and good consistency. Consider maintaining this dosing schedule.")
        
        # Variability recommendations
        if clinical_kpis['glucose_variability_cv_percent'] > 36:
            recommendations.append("High glucose variability detected. Focus on consistent meal timing, medication adherence, and regular meal composition to improve stability.")
        elif clinical_kpis['glucose_variability_cv_percent'] < 20:
            recommendations.append("Excellent glucose stability! Low variability indicates good consistency in management approach.")
        
        # Food spike recommendations if data available
        if 'Note' in df.columns:
            food_data = df[df['Note'] == 'food']
            if len(food_data) > 0:
                avg_food_glucose = food_data['GlucoseA'].mean()
                fast_data = df[df['Note'] == 'fast']
                if len(fast_data) > 0:
                    avg_fast_glucose = fast_data['GlucoseA'].mean()
                    spike_difference = avg_food_glucose - avg_fast_glucose
                    if spike_difference > 4:
                        recommendations.append(f"Significant post-meal spikes detected (avg {spike_difference:.1f} mmol/L difference). Consider reviewing meal composition, carbohydrate content, and timing of pre-meal medication.")
                    elif spike_difference > 2:
                        recommendations.append(f"Moderate post-meal elevation noted (avg {spike_difference:.1f} mmol/L difference). Focus on balanced meals with adequate protein and fiber to moderate glucose spikes.")
        
        # Modal value recommendations
        if clinical_kpis['modal_glucose_mmol'] < 6:
            recommendations.append(f"Modal glucose value of {clinical_kpis['modal_glucose_mmol']:.1f} mmol/L suggests frequent lower readings. Monitor for hypoglycemia patterns and ensure adequate carbohydrate intake.")
        elif clinical_kpis['modal_glucose_mmol'] > 12:
            recommendations.append(f"Modal glucose value of {clinical_kpis['modal_glucose_mmol']:.1f} mmol/L indicates frequent elevated readings. Focus on medication timing and dietary modifications.")
        
        # Always include general recommendations
        recommendations.append("Continue regular glucose monitoring as prescribed by your healthcare provider and maintain consistent meal and medication schedules for optimal glucose management.")
        recommendations.append("Report any unusual patterns, frequent hypoglycemia, or concerning symptoms to your healthcare provider immediately.")
        
        return recommendations
    
    def _export_individual_graphs(self, df):
        """Export individual graphs for screenshot/print capability"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Export each graph individually
        graphs = [
            ('glucose_timeline', 'Glucose Timeline', self._plot_glucose_timeline),
            ('daily_averages', 'Daily Averages', self._plot_daily_averages),
            ('dose_distribution', 'Dose Distribution', self._plot_dose_distribution),
            ('time_patterns', 'Time Patterns', self._plot_time_patterns),
            ('food_fasting', 'Food vs Fasting', self._plot_food_fasting_comparison),
            ('spike_recovery', 'Spike Recovery', self._plot_spike_recovery),
            ('dose_effectiveness', 'Dose Effectiveness', self._plot_dose_effectiveness)
        ]
        
        for filename, title, plot_func in graphs:
            fig, ax = plt.subplots(figsize=(12, 8))
            plot_func(df, ax)
            ax.set_title(title, fontsize=14, fontweight='bold')
            
            # Create full output path
            output_file = os.path.join(self.output_directory, f"{filename}_{timestamp}.png")
            plt.tight_layout()
            fig.savefig(output_file, dpi=300, bbox_inches='tight')
            plt.close()
            print(f"Exported individual graph: {output_file}")
    
    def export_clinical_report(self, df, filename, individual_graphs=False):
        """Export clinical report to specified filename with output directory control"""
        # Ensure the filename is in the output directory
        if not os.path.isabs(filename):
            filename = os.path.join(self.output_directory, filename)
        
        return self.generate_clinical_report(df, filename, individual_graphs)