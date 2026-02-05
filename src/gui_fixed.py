import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
import threading
import time
from validator import GlucoseDataValidator
from analyzer import GlucoseDataAnalyzer
from reporter import ClinicalReporter

class GlucoseApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Glucose Monitoring Application")
        self.root.geometry("1200x800")
        
        # Initialize components
        self.validator = GlucoseDataValidator()
        self.analyzer = GlucoseDataAnalyzer()
        self.reporter = ClinicalReporter()
        
        self.df = None
        self.validation_report = None
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Create main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Glucose Monitoring Application", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=10)
        
        # File selection frame
        file_frame = ttk.LabelFrame(main_frame, text="Data File", padding="10")
        file_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        self.file_path_var = tk.StringVar()
        file_entry = ttk.Entry(file_frame, textvariable=self.file_path_var, width=60)
        file_entry.grid(row=0, column=0, padx=5, sticky=(tk.W, tk.E))
        
        browse_button = ttk.Button(file_frame, text="Browse", command=self.browse_file)
        browse_button.grid(row=0, column=1, padx=5)
        
        load_button = ttk.Button(file_frame, text="Load & Validate", command=self.load_and_validate)
        load_button.grid(row=0, column=2, padx=5)
        
        file_frame.columnconfigure(0, weight=1)
        
        # Validation report frame
        validation_frame = ttk.LabelFrame(main_frame, text="Validation Report", padding="10")
        validation_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # Validation text widget
        self.validation_text = tk.Text(validation_frame, height=10, width=80)
        self.validation_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        validation_scrollbar = ttk.Scrollbar(validation_frame, orient="vertical", command=self.validation_text.yview)
        validation_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.validation_text.configure(yscrollcommand=validation_scrollbar.set)
        
        validation_frame.columnconfigure(0, weight=1)
        validation_frame.rowconfigure(0, weight=1)
        
        # Analysis buttons frame
        analysis_frame = ttk.LabelFrame(main_frame, text="Analysis Options", padding="10")
        analysis_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Quick analysis button
        quick_button = ttk.Button(analysis_frame, text="Quick Analysis", 
                                 command=self.run_quick_analysis, state='disabled')
        quick_button.grid(row=0, column=0, padx=5)
        self.quick_button = quick_button
        
        # Clinical report button
        clinical_button = ttk.Button(analysis_frame, text="Clinical Report", 
                                    command=self.run_clinical_report, state='disabled')
        clinical_button.grid(row=0, column=1, padx=5)
        self.clinical_button = clinical_button
        
        # Spike analysis button
        spike_button = ttk.Button(analysis_frame, text="Spike Analysis", 
                                 command=self.run_spike_analysis, state='disabled')
        spike_button.grid(row=0, column=2, padx=5)
        self.spike_button = spike_button
        
        # Export button
        export_button = ttk.Button(analysis_frame, text="Export Results", 
                                  command=self.export_results, state='disabled')
        export_button.grid(row=0, column=3, padx=5)
        self.export_button = export_button
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready - Select a glucose data file")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Progress bar - FIXED: Store the actual progress bar widget, not just the variable
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, mode='indeterminate')
        self.progress_bar.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
    def browse_file(self):
        """Browse for data file"""
        filename = filedialog.askopenfilename(
            title="Select Glucose Data File",
            filetypes=[
                ("Excel files", "*.xls *.xlsx"),
                ("CSV files", "*.csv"),
                ("All files", "*.*")
            ]
        )
        
        if filename:
            self.file_path_var.set(filename)
            self.status_var.set(f"Selected: {filename}")
    
    def load_and_validate(self):
        """Load and validate the data file with proper threading"""
        file_path = self.file_path_var.get()
        
        if not file_path:
            messagebox.showwarning("Warning", "Please select a file first")
            return
        
        # Start progress animation - FIXED: Use the progress bar widget, not the variable
        self.progress_bar.start()
        self.status_var.set("Loading and validating data...")
        
        # Disable buttons during loading
        self.disable_analysis_buttons()
        
        # Run validation in separate thread
        thread = threading.Thread(target=self._validate_data_thread, args=(file_path,))
        thread.daemon = True
        thread.start()
    
    def _validate_data_thread(self, file_path):
        """Run data validation in separate thread"""
        try:
            # Simulate a small delay to show progress animation
            time.sleep(0.5)
            
            # Validate the file
            self.df = self.validator.validate_file(file_path)
            
            # Update GUI in main thread
            self.root.after(0, self._validation_complete, self.df is not None)
            
        except Exception as e:
            self.root.after(0, self._validation_error, str(e))
    
    def _validation_complete(self, success):
        """Handle validation completion in main thread"""
        # Stop progress animation - FIXED: Use the progress bar widget
        self.progress_bar.stop()
        
        if success:
            # Get validation summary
            validation_summary = self.validator.get_validation_summary()
            self.validation_report = validation_summary['report']
            
            # Display validation report
            self.display_validation_report()
            
            # Enable analysis buttons
            self.enable_analysis_buttons()
            
            self.status_var.set("Data loaded and validated successfully!")
            messagebox.showinfo("Success", "Data loaded and validated successfully!")
        else:
            self.status_var.set("Validation failed - check report for details")
            messagebox.showerror("Error", "Data validation failed. Check the validation report for details.")
    
    def _validation_error(self, error_message):
        """Handle validation error in main thread"""
        # FIXED: Use the progress bar widget
        self.progress_bar.stop()
        self.status_var.set(f"Error: {error_message}")
        messagebox.showerror("Error", f"Failed to load data: {error_message}")
    
    def disable_analysis_buttons(self):
        """Disable analysis buttons during operations"""
        self.quick_button.config(state='disabled')
        self.clinical_button.config(state='disabled')
        self.spike_button.config(state='disabled')
        self.export_button.config(state='disabled')
    
    def display_validation_report(self):
        """Display the validation report in the text widget"""
        self.validation_text.delete(1.0, tk.END)
        
        report = self.validation_report
        
        if report['errors']:
            self.validation_text.insert(tk.END, "ERRORS (Must be fixed):\n", 'error')
            for error in report['errors']:
                self.validation_text.insert(tk.END, f"❌ {error}\n", 'error')
            self.validation_text.insert(tk.END, "\n")
        
        if report['warnings']:
            self.validation_text.insert(tk.END, "WARNINGS (Should be reviewed):\n", 'warning')
            for warning in report['warnings']:
                self.validation_text.insert(tk.END, f"⚠️ {warning}\n", 'warning')
            self.validation_text.insert(tk.END, "\n")
        
        if report['info']:
            self.validation_text.insert(tk.END, "INFO:\n", 'info')
            for info in report['info']:
                self.validation_text.insert(tk.END, f"ℹ️ {info}\n", 'info')
            self.validation_text.insert(tk.END, "\n")
        
        if report['statistics']:
            self.validation_text.insert(tk.END, "STATISTICS:\n", 'stats')
            stats = report['statistics']
            for key, value in stats.items():
                if isinstance(value, float):
                    self.validation_text.insert(tk.END, f"  {key}: {value:.2f}\n", 'stats')
                else:
                    self.validation_text.insert(tk.END, f"  {key}: {value}\n", 'stats')
        
        # Configure text tags
        self.validation_text.tag_configure('error', foreground='red')
        self.validation_text.tag_configure('warning', foreground='orange')
        self.validation_text.tag_configure('info', foreground='blue')
        self.validation_text.tag_configure('stats', foreground='green')
    
    def enable_analysis_buttons(self):
        """Enable analysis buttons after successful validation"""
        self.quick_button.config(state='normal')
        self.clinical_button.config(state='normal')
        self.spike_button.config(state='normal')
        self.export_button.config(state='normal')
    
    def run_quick_analysis(self):
        """Run quick analysis"""
        if self.df is None:
            messagebox.showwarning("Warning", "No data loaded")
            return
        
        # Start progress animation
        self.progress_bar.start()
        self.status_var.set("Running quick analysis...")
        self.disable_analysis_buttons()
        
        # Run analysis in separate thread
        thread = threading.Thread(target=self._quick_analysis_thread)
        thread.daemon = True
        thread.start()
    
    def _quick_analysis_thread(self):
        """Run quick analysis in separate thread"""
        try:
            # Simulate processing time
            time.sleep(0.5)
            
            # Run analysis
            results = self.analyzer.quick_analysis(self.df)
            
            # Update GUI in main thread
            self.root.after(0, self._analysis_complete, results, "Quick Analysis Results")
            
        except Exception as e:
            self.root.after(0, self._analysis_error, str(e))
    
    def run_clinical_report(self):
        """Generate clinical report"""
        if self.df is None:
            messagebox.showwarning("Warning", "No data loaded")
            return
        
        # Start progress animation
        self.progress_bar.start()
        self.status_var.set("Generating clinical report...")
        self.disable_analysis_buttons()
        
        # Run report generation in separate thread
        thread = threading.Thread(target=self._clinical_report_thread)
        thread.daemon = True
        thread.start()
    
    def _clinical_report_thread(self):
        """Generate clinical report in separate thread"""
        try:
            # Simulate processing time
            time.sleep(1)
            
            # Generate clinical report
            self.reporter.generate_clinical_report(self.df)
            
            # Update GUI in main thread
            self.root.after(0, self._report_complete)
            
        except Exception as e:
            self.root.after(0, self._analysis_error, str(e))
    
    def run_spike_analysis(self):
        """Run spike analysis"""
        if self.df is None:
            messagebox.showwarning("Warning", "No data loaded")
            return
        
        # Start progress animation
        self.progress_bar.start()
        self.status_var.set("Running spike analysis...")
        self.disable_analysis_buttons()
        
        # Run analysis in separate thread
        thread = threading.Thread(target=self._spike_analysis_thread)
        thread.daemon = True
        thread.start()
    
    def _spike_analysis_thread(self):
        """Run spike analysis in separate thread"""
        try:
            # Simulate processing time
            time.sleep(0.5)
            
            # Run spike analysis
            results = self.analyzer.create_spike_analysis(self.df)
            
            # Update GUI in main thread
            self.root.after(0, self._analysis_complete, results, "Spike Analysis Results")
            
        except Exception as e:
            self.root.after(0, self._analysis_error, str(e))
    
    def _analysis_complete(self, results, title):
        """Handle analysis completion in main thread"""
        self.progress_bar.stop()
        self.enable_analysis_buttons()
        self.status_var.set("Analysis completed")
        self.display_analysis_results(results, title)
    
    def _report_complete(self):
        """Handle report generation completion in main thread"""
        self.progress_bar.stop()
        self.enable_analysis_buttons()
        self.status_var.set("Clinical report generated")
        messagebox.showinfo("Success", "Clinical report generated successfully!")
    
    def _analysis_error(self, error_message):
        """Handle analysis error in main thread"""
        self.progress_bar.stop()
        self.enable_analysis_buttons()
        self.status_var.set(f"Analysis error: {error_message}")
        messagebox.showerror("Error", f"Analysis failed: {error_message}")
    
    def display_analysis_results(self, results, title):
        """Display analysis results in a new window"""
        results_window = tk.Toplevel(self.root)
        results_window.title(title)
        results_window.geometry("800x600")
        
        # Create text widget
        text_widget = tk.Text(results_window, wrap=tk.WORD)
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Insert results
        if isinstance(results, dict):
            for key, value in results.items():
                text_widget.insert(tk.END, f"{key}:\n")
                if isinstance(value, dict):
                    for sub_key, sub_value in value.items():
                        text_widget.insert(tk.END, f"  {sub_key}: {sub_value}\n")
                else:
                    text_widget.insert(tk.END, f"  {value}\n")
                text_widget.insert(tk.END, "\n")
        else:
            text_widget.insert(tk.END, str(results))
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(results_window, orient=tk.VERTICAL, command=text_widget.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.configure(yscrollcommand=scrollbar.set)
    
    def export_results(self):
        """Export analysis results"""
        if self.df is None:
            messagebox.showwarning("Warning", "No data to export")
            return
        
        # Ask for export format
        export_window = tk.Toplevel(self.root)
        export_window.title("Export Results")
        export_window.geometry("400x300")
        
        ttk.Label(export_window, text="Select export format:").pack(pady=10)
        
        # Export options
        export_var = tk.StringVar(value="clinical_report")
        
        ttk.Radiobutton(export_window, text="Clinical Report (PDF)", 
                       variable=export_var, value="clinical_report").pack(anchor=tk.W, padx=20)
        ttk.Radiobutton(export_window, text="Analysis Data (CSV)", 
                       variable=export_var, value="analysis_data").pack(anchor=tk.W, padx=20)
        ttk.Radiobutton(export_window, text="Validation Report (TXT)", 
                       variable=export_var, value="validation_report").pack(anchor=tk.W, padx=20)
        
        def perform_export():
            format_type = export_var.get()
            
            if format_type == "clinical_report":
                filename = filedialog.asksaveasfilename(
                    defaultextension=".pdf",
                    filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
                )
                if filename:
                    self.reporter.export_clinical_report(self.df, filename)
                    messagebox.showinfo("Success", f"Clinical report exported to {filename}")
            
            elif format_type == "analysis_data":
                filename = filedialog.asksaveasfilename(
                    defaultextension=".csv",
                    filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
                )
                if filename:
                    self.df.to_csv(filename, index=False)
                    messagebox.showinfo("Success", f"Analysis data exported to {filename}")
            
            elif format_type == "validation_report":
                filename = filedialog.asksaveasfilename(
                    defaultextension=".txt",
                    filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
                )
                if filename:
                    with open(filename, 'w') as f:
                        f.write(str(self.validation_report))
                    messagebox.showinfo("Success", f"Validation report exported to {filename}")
            
            export_window.destroy()
        
        ttk.Button(export_window, text="Export", command=perform_export).pack(pady=20)
    
    def run(self):
        """Run the application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = GlucoseApp()
    app.run()