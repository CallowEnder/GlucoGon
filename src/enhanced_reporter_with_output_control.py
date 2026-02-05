import matplotlib.pyplot as plt
import matplotlib.backends.backend_pdf
import pandas as pd
import numpy as np
from datetime import datetime
import seaborn as sns
from matplotlib.patches import Rectangle
import matplotlib.patches as mpatches
import os

class EnhancedClinicalReporterWithOutputControl:
    """
    Enhanced clinical reporter with user-controlled output directory selection
    """
    
    def __init__(self, output_directory=None):
        self.dose_colors = {0: '#d62728', 1: '#ff7f0e', 2: '#2ca02c', 3: '#1f77b4'}
        self.dose_labels = {0: 'No Metformin', 1: '1 Dose (M)', 2: '2 Doses (MM)', 3: '3 Doses (MMM)'}
        self.target_range = (4.0, 10.0)  # Target glucose range
        self.output_directory = output_directory or os.getcwd()  # Default to current directory
        
    def set_output_directory(self, directory):
        """Set the output directory for all exports"""
        if os.path.exists(directory) and os.path.isdir(directory):
            self.output_directory = directory
            return True
        else:
            # Try to create the directory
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
    
    def generate_enhanced_clinical_report(self, df, output_path=None, individual_graphs=False):
        """Generate enhanced clinical report with user-controlled output directory"""
        df = self.prepare_data(df)
        
        # Determine output path
        if output_path is None:
            filename = f"enhanced_clinical_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            output_path = os.path.join(self.output_directory, filename)
        elif not os.path.isabs(output_path):
            # If relative path, join with output directory
            output_path = os.path.join(self.output_directory, output_path)
        
        # Generate individual graphs if requested
        if individual_graphs:
            self._export_individual_graphs(df)
        
        with matplotlib.backends.backend_pdf.PdfPages(output_path) as pdf:
            # Page 1: Overview and Statistics (improved layout)
            self._create_enhanced_overview_page(df, pdf)
            
            # Page 2: Detailed Analysis (better spacing)
            self._create_enhanced_analysis_page(df, pdf)
            
            # Page 3: Clinical Recommendations
            self._create_enhanced_recommendations_page(df, pdf)
        
        print(f"Enhanced clinical report saved to: {output_path}")
        return output_path
    
    def _create_enhanced_overview_page(self, df, pdf):
        """Create enhanced overview page with better layout"""
        # Use larger figure size for better readability
        fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))  # Landscape orientation
        fig.suptitle('Glucose Monitoring Clinical Report - Page 1: Overview', fontsize=18, fontweight='bold', y=0.98)
        
        # 1. Glucose readings over time (improved)
        ax1 = axes[0, 0]
        self._plot_glucose_timeline(df, ax1)
        
        # 2. Daily average glucose (improved)
        ax2 = axes[0, 1]
        self._plot_daily_averages(df, ax2)
        
        # 3. Distribution by dose (improved)
        ax3 = axes[1, 0]
        self._plot_dose_distribution(df, ax3)
        
        # 4. Key Statistics Table (enhanced)
        ax4 = axes[1, 1]
        self._create_enhanced_statistics_table(df, ax4)
        
        plt.tight_layout()
        plt.subplots_adjust(top=0.93)  # Make room for title
        pdf.savefig(fig, bbox_inches='tight', dpi=300)
        plt.close()
    
    def _plot_glucose_timeline(self, df, ax):
        """Plot glucose timeline with improved visualization"""
        # Plot individual points with better sizing
        for dose in range(4):
            mask = df['Daily_Dose'] == dose
            if mask.any():
                ax.scatter(df[mask]['DateTime'], df[mask]['GlucoseA'], 
                          c=self.dose_colors[dose], label=self.dose_labels[dose], 
                          alpha=0.7, s=25, edgecolors='black', linewidth=0.5)
        
        # Add moving average with better styling
        df['MA7'] = df['GlucoseA'].rolling(window=7, center=True).mean()
        ax.plot(df['DateTime'], df['MA7'], color='black', linewidth=3, linestyle='--', 
                alpha=0.8, label='7-Day Trend')
        
        # Add target range shading
        ax.axhspan(self.target_range[0], self.target_range[1], alpha=0.1, color='green', 
                  label='Target Range (4-10 mmol/L)')
        
        # Add hypoglycemia and hyperglycemia zones
        ax.axhspan(0, 3.9, alpha=0.15, color='red', label='Hypoglycemia (<3.9)')
        ax.axhspan(10.0, 25, alpha=0.15, color='orange', label='Hyperglycemia (>10.0)')
        
        ax.set_title('1. Glucose Readings Over Time', fontsize=14, fontweight='bold')
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Glucose (mmol/L)', fontsize=12)
        ax.legend(fontsize=10, loc='upper right')
        ax.grid(True, alpha=0.3)
        ax.set_ylim(0, max(df['GlucoseA'].max() + 2, 20))
        
        # Rotate x-axis labels for better readability
        ax.tick_params(axis='x', rotation=45)
    
    def _plot_daily_averages(self, df, ax):
        """Plot daily averages with improved visualization"""
        daily_stats = df.groupby('DateOnly').agg({
            'GlucoseA': ['mean', 'std', 'count'],
            'Daily_Dose': 'first'
        }).reset_index()
        
        # Flatten column names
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
                           markersize=6, capsize=4, alpha=0.8, elinewidth=2)
        
        # Add target range
        ax.axhspan(self.target_range[0], self.target_range[1], alpha=0.1, color='green')
        
        ax.set_title('2. Daily Average Glucose with Variability', fontsize=14, fontweight='bold')
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Average Glucose (mmol/L)', fontsize=12)
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        ax.tick_params(axis='x', rotation=45)
    
    def _plot_dose_distribution(self, df, ax):
        """Plot dose distribution with violin plots"""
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
            
            # Add target range
            ax.axhspan(self.target_range[0], self.target_range[1], alpha=0.1, color='green')
            
            ax.set_title('3. Glucose Distribution by Dose Level', fontsize=14, fontweight='bold')
            ax.set_xticks(positions)
            ax.set_xticklabels([self.dose_labels[idx] for idx, _ in valid_data], 
                             rotation=45, ha='right', fontsize=10)
            ax.set_ylabel('Glucose (mmol/L)', fontsize=12)
            ax.grid(True, axis='y', alpha=0.3)
        else:
            ax.text(0.5, 0.5, 'No Data Available', ha='center', va='center', 
                   transform=ax.transAxes, fontsize=14)
    
    def _create_enhanced_statistics_table(self, df, ax):
        """Create enhanced statistics table"""
        ax.axis('off')
        
        # Calculate comprehensive statistics
        dose_stats = df.groupby('Daily_Dose')['GlucoseA'].agg(['count', 'mean', 'std', 'min', 'max']).round(2)
        
        # Clinical KPIs
        time_in_range = len(df[(df['GlucoseA'] >= 4.0) & (df['GlucoseA'] <= 10.0)]) / len(df) * 100
        time_in_strict_range = len(df[(df['GlucoseA'] >= 3.9) & (df['GlucoseA'] <= 7.8)]) / len(df) * 100
        hypoglycemia_rate = len(df[df['GlucoseA'] < 3.9]) / len(df) * 100
        hyperglycemia_rate = len(df[df['GlucoseA'] > 10.0]) / len(df) * 100
        
        # Modal value (most frequent glucose reading)
        modal_glucose = df['GlucoseA'].mode().iloc[0] if len(df['GlucoseA'].mode()) > 0 else df['GlucoseA'].median()
        
        # Create comprehensive table data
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
        
        # Create table
        table = ax.table(cellText=table_data,
                        colLabels=['Dose Level', 'Count', 'Mean', 'Std Dev', 'Min', 'Max'],
                        cellLoc='center',
                        loc='center')
        table.auto_set_font_size(False)
        table.set_fontsize(10)
        table.scale(1.2, 1.8)
        
        # Style the table
        for i in range(len(table_data) + 1):
            for j in range(6):
                cell = table[(i, j)]
                if i == 0:  # Header
                    cell.set_facecolor('#4CAF50')
                    cell.set_text_props(weight='bold', color='white')
                elif i == len(table_data):  # Overall row
                    cell.set_facecolor('#E8F5E8')
        
        # Add KPI section
        kpi_text = f"""
        📊 CLINICAL KEY PERFORMANCE INDICATORS
        
        🎯 Time in Target Range (4-10 mmol/L): {time_in_range:.1f}%
        🎯 Time in Strict Range (3.9-7.8 mmol/L): {time_in_strict_range:.1f}%
        ⚠️  Hypoglycemia Rate (<3.9 mmol/L): {hypoglycemia_rate:.1f}%
        ⚠️  Hyperglycemia Rate (>10 mmol/L): {hyperglycemia_rate:.1f}%
        📈 Average Glucose: {df['GlucoseA'].mean():.1f} mmol/L
        🎲 Modal Glucose Value: {modal_glucose:.1f} mmol/L
        📊 Glucose Variability (CV): {(df['GlucoseA'].std() / df['GlucoseA'].mean()) * 100:.1f}%
        
        📅 Date Range: {df['DateTime'].min().strftime('%Y-%m-%d')} to {df['DateTime'].max().strftime('%Y-%m-%d')}
        📈 Total Readings: {len(df)}
        """
        
        ax.text(0.02, 0.25, kpi_text, transform=ax.transAxes, fontsize=11,
                verticalalignment='top', fontfamily='monospace',
                bbox=dict(boxstyle="round,pad=0.5", facecolor="lightblue", alpha=0.1))
        
        ax.set_title('4. Comprehensive Statistics & KPIs', fontsize=14, fontweight='bold', y=0.95)
    
    def _create_enhanced_analysis_page(self, df, pdf):
        """Create enhanced analysis page with better spacing"""
        fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))  # Landscape orientation
        fig.suptitle('Glucose Monitoring Clinical Report - Page 2: Detailed Analysis', 
                    fontsize=18, fontweight='bold', y=0.98)
        
        # 1. Time of day patterns (enhanced)
        ax1 = axes[0, 0]
        self._plot_time_patterns(df, ax1)
        
        # 2. Food vs Fasting comparison (enhanced)
        ax2 = axes[0, 1]
        self._plot_food_fasting_comparison(df, ax2)
        
        # 3. Spike recovery analysis (FIXED - more data points)
        ax3 = axes[1, 0]
        self._plot_enhanced_spike_recovery(df, ax3)
        
        # 4. Dose effectiveness analysis (enhanced)
        ax4 = axes[1, 1]
        self._plot_dose_effectiveness(df, ax4)
        
        plt.tight_layout()
        plt.subplots_adjust(top=0.93)
        pdf.savefig(fig, bbox_inches='tight', dpi=300)
        plt.close()
    
    def _plot_time_patterns(self, df, ax):
        """Plot time patterns with improved visualization"""
        df['Hour'] = df['DateTime'].dt.hour + df['DateTime'].dt.minute / 60
        
        # Plot individual points
        for dose in range(4):
            mask = df['Daily_Dose'] == dose
            if mask.any():
                ax.scatter(df[mask]['Hour'], df[mask]['GlucoseA'], 
                          c=self.dose_colors[dose], label=self.dose_labels[dose], 
                          alpha=0.6, s=20, edgecolors='black', linewidth=0.3)
        
        # Add hourly averages with confidence intervals
        hourly_stats = df.groupby(df['DateTime'].dt.hour)['GlucoseA'].agg(['mean', 'std', 'count'])
        hours = hourly_stats.index
        means = hourly_stats['mean']
        stds = hourly_stats['std']
        
        # Plot hourly average
        ax.plot(hours, means, color='black', linewidth=4, label='Hourly Average', zorder=10)
        
        # Add confidence interval
        ax.fill_between(hours, means - stds, means + stds, alpha=0.2, color='gray', 
                       label='±1 Std Dev')
        
        # Add target range
        ax.axhspan(self.target_range[0], self.target_range[1], alpha=0.1, color='green', 
                  label='Target Range')
        
        ax.set_title('1. Glucose Patterns by Time of Day', fontsize=14, fontweight='bold')
        ax.set_xlabel('Hour of Day', fontsize=12)
        ax.set_ylabel('Glucose (mmol/L)', fontsize=12)
        ax.set_xticks(range(0, 25, 3))
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
    
    def _plot_food_fasting_comparison(self, df, ax):
        """Plot food vs fasting comparison with enhanced visualization"""
        if 'Note' in df.columns:
            food_data = df[df['Note'] == 'food']
            fast_data = df[df['Note'] == 'fast']
            
            if len(food_data) > 0 and len(fast_data) > 0:
                # Enhanced box plot
                data_to_compare = [fast_data['GlucoseA'], food_data['GlucoseA']]
                bp = ax.boxplot(data_to_compare, labels=['Fasting', 'Food'], patch_artist=True)
                
                # Color the boxes
                bp['boxes'][0].set_facecolor('lightblue')
                bp['boxes'][0].set_alpha(0.7)
                bp['boxes'][1].set_facecolor('lightcoral')
                bp['boxes'][1].set_alpha(0.7)
                
                # Add individual points
                for i, data in enumerate(data_to_compare):
                    y = data
                    x = np.random.normal(i + 1, 0.04, size=len(y))
                    ax.scatter(x, y, alpha=0.6, s=20, color='black', zorder=10)
                
                # Add statistical comparison
                food_mean = food_data['GlucoseA'].mean()
                fast_mean = fast_data['GlucoseA'].mean()
                difference = food_mean - fast_mean
                
                # Add sample sizes
                ax.text(0.5, 0.95, f'Food: {len(food_data)} readings\nFasting: {len(fast_data)} readings\nDifference: {difference:.1f} mmol/L', 
                       transform=ax.transAxes, ha='center', va='top',
                       bbox=dict(boxstyle="round,pad=0.3", facecolor="yellow", alpha=0.5))
            else:
                ax.text(0.5, 0.5, 'Insufficient Food/Fasting Data', ha='center', va='center', 
                       transform=ax.transAxes, fontsize=12)
        else:
            ax.text(0.5, 0.5, 'No Food/Fasting Notes Available', ha='center', va='center', 
                   transform=ax.transAxes, fontsize=12)
        
        ax.set_title('2. Food vs Fasting Comparison', fontsize=14, fontweight='bold')
        ax.set_ylabel('Glucose (mmol/L)', fontsize=12)
        ax.grid(True, axis='y', alpha=0.3)
    
    def _plot_enhanced_spike_recovery(self, df, ax):
        """FIXED: Enhanced spike recovery analysis with more data points"""
        if 'Note' in df.columns:
            # Get all food readings
            food_readings = df[df['Note'] == 'food'].copy()
            
            if len(food_readings) > 0:
                recovery_points = []
                
                # For each food reading, find subsequent readings within 24 hours
                for idx, food_row in food_readings.iterrows():
                    food_time = food_row['DateTime']
                    food_glucose = food_row['GlucoseA']
                    
                    # Find readings within 24 hours after this food reading
                    future_readings = df[
                        (df['DateTime'] > food_time) & 
                        (df['DateTime'] <= food_time + pd.Timedelta(hours=24))
                    ].sort_values('DateTime')
                    
                    # Add each subsequent reading as a recovery point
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
                    
                    # Plot all recovery points
                    ax.scatter(recovery_df['hours_after'], recovery_df['glucose_change'], 
                              alpha=0.6, s=40, c='red', edgecolors='black', linewidth=0.5,
                              label=f'{len(recovery_points)} Recovery Points')
                    
                    # Add reference lines
                    ax.axhline(y=0, color='black', linestyle='-', alpha=0.7, linewidth=2, label='No Change')
                    ax.axhline(y=4, color='red', linestyle='--', alpha=0.8, linewidth=2, label='4 mmol/L Spike')
                    ax.axhline(y=-4, color='blue', linestyle='--', alpha=0.8, linewidth=2, label='4 mmol/L Drop')
                    
                    # Add trend line
                    if len(recovery_df) > 10:
                        z = np.polyfit(recovery_df['hours_after'], recovery_df['glucose_change'], 1)
                        p = np.poly1d(z)
                        x_trend = np.linspace(0, 24, 100)
                        ax.plot(x_trend, p(x_trend), "r-", alpha=0.8, linewidth=3, label='Recovery Trend')
                    
                    # Add statistics
                    avg_spike = recovery_df['glucose_change'].mean()
                    spikes_over_4 = len(recovery_df[recovery_df['glucose_change'] >= 4])
                    spikes_under_minus4 = len(recovery_df[recovery_df['glucose_change'] <= -4])
                    
                    stats_text = f"""Recovery Statistics:
                    Points: {len(recovery_df)}
                    Avg Change: {avg_spike:.1f} mmol/L
                    Spikes >4: {spikes_over_4}
                    Drops >4: {spikes_under_minus4}"""
                    
                    ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, va='top', ha='left',
                           bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue", alpha=0.7),
                           fontsize=10)
                    
                    # Add time zones
                    ax.axvspan(0, 2, alpha=0.1, color='red', label='Early (0-2h)')
                    ax.axvspan(2, 6, alpha=0.1, color='orange', label='Mid (2-6h)')
                    ax.axvspan(6, 24, alpha=0.1, color='green', label='Late (6-24h)')
                    
                else:
                    ax.text(0.5, 0.5, 'No Recovery Data Found', ha='center', va='center', 
                           transform=ax.transAxes, fontsize=12)
            else:
                ax.text(0.5, 0.5, 'No Food Readings Available', ha='center', va='center', 
                       transform=ax.transAxes, fontsize=12)
        else:
            ax.text(0.5, 0.5, 'No Food Notes Available', ha='center', va='center', 
                   transform=ax.transAxes, fontsize=12)
        
        ax.set_title('3. Post-Meal Spike Recovery Analysis (ENHANCED)', fontsize=14, fontweight='bold')
        ax.set_xlabel('Hours After Food Reading', fontsize=12)
        ax.set_ylabel('Glucose Change (mmol/L)', fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=9, loc='upper right')
        ax.set_xlim(0, 24)
    
    def _plot_dose_effectiveness(self, df, ax):
        """Plot dose effectiveness with enhanced visualization"""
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
                    'Time_in_Range': len(dose_data[(dose_data['GlucoseA'] >= 4.0) & (dose_data['GlucoseA'] <= 10.0)]) / len(dose_data) * 100,
                    'Hypo_Rate': len(dose_data[dose_data['GlucoseA'] < 3.9]) / len(dose_data) * 100,
                    'Hyper_Rate': len(dose_data[dose_data['GlucoseA'] > 10.0]) / len(dose_data) * 100
                }
                dose_effectiveness.append(effectiveness)
                dose_names.append(self.dose_labels[dose])
        
        if dose_effectiveness:
            # Create effectiveness plot with multiple metrics
            x_pos = range(len(dose_effectiveness))
            means = [d['Mean_Glucose'] for d in dose_effectiveness]
            stds = [d['Std_Dev'] for d in dose_effectiveness]
            
            # Create bars with error bars
            bars = ax.bar(x_pos, means, yerr=stds, capsize=6, alpha=0.8,
                         color=[self.dose_colors[i] for i in range(len(dose_effectiveness))],
                         edgecolor='black', linewidth=1)
            
            # Add TIR as text on bars
            for i, (bar, effectiveness) in enumerate(zip(bars, dose_effectiveness)):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + stds[i] + 0.3,
                       f"TIR: {effectiveness['Time_in_Range']:.1f}%\nn={effectiveness['Count']}",
                       ha='center', va='bottom', fontsize=9, fontweight='bold',
                       bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.9))
            
            # Add target range
            ax.axhspan(self.target_range[0], self.target_range[1], alpha=0.1, color='green', 
                      label='Target Range')
            
            ax.set_xticks(x_pos)
            ax.set_xticklabels(dose_names, rotation=45, ha='right', fontsize=11)
            ax.set_title('4. Dose Effectiveness Analysis', fontsize=14, fontweight='bold')
            ax.set_ylabel('Mean Glucose (mmol/L)', fontsize=12)
            ax.grid(True, axis='y', alpha=0.3)
            ax.legend()
        else:
            ax.text(0.5, 0.5, 'No Dose Data Available', ha='center', va='center', 
                   transform=ax.transAxes, fontsize=14)
    
    def _create_enhanced_recommendations_page(self, df, pdf):
        """Create enhanced recommendations page"""
        fig = plt.figure(figsize=(8.5, 11))
        fig.suptitle('Glucose Monitoring Clinical Report - Page 3: Clinical Recommendations & Action Plan', 
                    fontsize=16, fontweight='bold')
        
        # Create a large text area for recommendations
        ax = fig.add_subplot(111)
        ax.axis('off')
        
        # Calculate clinical KPIs
        clinical_kpis = self._calculate_enhanced_clinical_kpis(df)
        
        # Generate recommendations
        recommendations = self._generate_enhanced_clinical_recommendations(df, clinical_kpis)
        
        # Create comprehensive report text
        report_text = f"""
🏥 CLINICAL SUMMARY AND RECOMMENDATIONS
{'='*60}

📊 KEY PERFORMANCE INDICATORS:
• Time in Target Range (4-10 mmol/L): {clinical_kpis['time_in_range_4_10_mmol']:.1f}%
• Time in Strict Range (3.9-7.8 mmol/L): {clinical_kpis['time_in_range_3_9_7_8_mmol']:.1f}%
• Hypoglycemia Rate (<3.9 mmol/L): {clinical_kpis['hypoglycemia_rate_percent']:.1f}%
• Hyperglycemia Rate (>10 mmol/L): {clinical_kpis['hyperglycemia_rate_percent']:.1f}%
• Average Glucose: {clinical_kpis['average_glucose_mmol']:.1f} mmol/L
• Modal Glucose Value: {clinical_kpis['modal_glucose_mmol']:.1f} mmol/L
• Glucose Variability (CV): {clinical_kpis['glucose_variability_cv_percent']:.1f}%

💊 MEDICATION EFFECTIVENESS:
• Best Performing Dose: {clinical_kpis['best_performing_dose']}
• Most Stable Dose: {clinical_kpis['most_stable_dose']}
• Recommended Dose Adjustment: {clinical_kpis['dose_recommendation']}

🎯 CLINICAL RECOMMENDATIONS:
"""
        
        # Add each recommendation
        for i, rec in enumerate(recommendations, 1):
            report_text += f"{i}. {rec}\n\n"
        
        # Add monitoring advice
        report_text += f"""
📋 MONITORING RECOMMENDATIONS:
• Continue regular glucose monitoring as prescribed by your healthcare provider
• Report any unusual patterns, frequent hypoglycemia, or concerning readings immediately
• Maintain consistent meal timing and medication schedule for optimal results
• Consider keeping a detailed food and activity diary to identify patterns
• Monitor for signs of hypoglycemia (shakiness, sweating, confusion) and hyperglycemia (thirst, fatigue, blurred vision)

🔍 NEXT STEPS:
• Schedule follow-up appointment with your healthcare provider to review these results
• Discuss medication effectiveness and potential dose adjustments based on this analysis
• Consider additional testing (HbA1c, fasting glucose) if recommended by your provider
• Review dietary habits and meal composition with a registered dietitian if needed
• Implement lifestyle modifications as recommended by your healthcare team

⚠️  IMPORTANT NOTES:
• This report is generated from your glucose monitoring data and should be reviewed with your healthcare provider
• Individual results may vary and should be interpreted in the context of your overall health
• Do not make medication changes without consulting your healthcare provider
• Emergency situations (severe hypoglycemia or hyperglycemia) require immediate medical attention

---
📅 Report generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
📊 Data analyzed: {len(df)} glucose readings from {df['DateTime'].min().strftime('%Y-%m-%d')} to {df['DateTime'].max().strftime('%Y-%m-%d')}
🏥 This report is for clinical review and should be discussed with your healthcare provider.
"""
        
        # Add text to the plot
        ax.text(0.02, 0.98, report_text, transform=ax.transAxes, fontsize=10,
                verticalalignment='top', fontfamily='monospace',
                bbox=dict(boxstyle="round,pad=0.8", facecolor="lightgreen", alpha=0.1))
        
        plt.tight_layout()
        pdf.savefig(fig, bbox_inches='tight', dpi=300)
        plt.close()
    
    def _calculate_enhanced_clinical_kpis(self, df):
        """Calculate enhanced clinical key performance indicators"""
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
    
    def _generate_enhanced_clinical_recommendations(self, df, clinical_kpis):
        """Generate enhanced clinical recommendations based on analysis"""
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
            ('food_fasting_comparison', 'Food vs Fasting', self._plot_food_fasting_comparison),
            ('spike_recovery', 'Spike Recovery', self._plot_enhanced_spike_recovery),
            ('dose_effectiveness', 'Dose Effectiveness', self._plot_dose_effectiveness)
        ]
        
        for filename, title, plot_func in graphs:
            fig, ax = plt.subplots(figsize=(12, 8))
            plot_func(df, ax)
            ax.set_title(f'{title} - Individual Graph Export', fontsize=16, fontweight='bold')
            
            # Create full output path
            output_file = os.path.join(self.output_directory, f"{filename}_{timestamp}.png")
            plt.tight_layout()
            fig.savefig(output_file, dpi=300, bbox_inches='tight')
            plt.close()
            print(f"Exported individual graph: {output_file}")
    
    def export_enhanced_clinical_report(self, df, filename, individual_graphs=False):
        """Export enhanced clinical report to specified filename with output directory control"""
        # Ensure the filename is in the output directory
        if not os.path.isabs(filename):
            filename = os.path.join(self.output_directory, filename)
        
        return self.generate_enhanced_clinical_report(df, filename, individual_graphs)