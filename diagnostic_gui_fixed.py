#!/usr/bin/env python3
"""
Fixed Diagnostic GUI - Corrects the progress bar issue
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import time
import traceback
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from validator import GlucoseDataValidator
from analyzer import GlucoseDataAnalyzer
from reporter import ClinicalReporter

class FixedDiagnosticGlucoseApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Fixed Diagnostic Glucose Monitoring Application")
        self.root.geometry("1200x800")
        
        # Initialize components
        self.validator = GlucoseDataValidator()
        self.analyzer = GlucoseDataAnalyzer()
        self.reporter = ClinicalReporter()
        
        self.df = None
        self.validation_report = None
        self.diagnostic_log = []
        self.progress_bar = None  # Store the actual progress bar widget
        
        self.setup_ui()
        
    def log_diagnostic(self, message):
        """Log diagnostic messages"""
        timestamp = time.strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.diagnostic_log.append(log_entry)
        print(log_entry)  # Also print to console
        
        # Update diagnostic text if available
        if hasattr(self, 'diagnostic_text'):
            self.diagnostic_text.insert(tk.END, log_entry + "\n")
            self.diagnostic_text.see(tk.END)
    
    def setup_ui(self):
        """Setup the user interface with correct progress bar handling"""
        self.log_diagnostic("Starting UI setup...")
        
        # Create main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Fixed Diagnostic Glucose Monitoring Application", 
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
        validation_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        self.validation_text = tk.Text(validation_frame, height=8, width=60)
        self.validation_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        validation_scrollbar = ttk.Scrollbar(validation_frame, orient="vertical", command=self.validation_text.yview)
        validation_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.validation_text.configure(yscrollcommand=validation_scrollbar.set)
        
        validation_frame.columnconfigure(0, weight=1)
        validation_frame.rowconfigure(0, weight=1)
        
        # Diagnostic log frame
        diagnostic_frame = ttk.LabelFrame(main_frame, text="Diagnostic Log", padding="10")
        diagnostic_frame.grid(row=2, column=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        self.diagnostic_text = tk.Text(diagnostic_frame, height=8, width=40)
        self.diagnostic_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        diagnostic_scrollbar = ttk.Scrollbar(diagnostic_frame, orient="vertical", command=self.diagnostic_text.yview)
        diagnostic_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.diagnostic_text.configure(yscrollcommand=diagnostic_scrollbar.set)
        
        diagnostic_frame.columnconfigure(0, weight=1)
        diagnostic_frame.rowconfigure(0, weight=1)
        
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
        
        # Progress bar - FIXED: Store the actual widget, not just the variable
        self.log_diagnostic("Creating progress bar widget...")
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, mode='indeterminate')
        self.progress_bar.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        self.log_diagnostic("Progress bar widget created successfully")
        
        self.log_diagnostic("UI setup completed successfully")
        
    def browse_file(self):
        """Browse for data file with diagnostics"""
        self.log_diagnostic("Browse button clicked")
        
        try:
            filename = filedialog.askopenfilename(
                title="Select Glucose Data File",
                filetypes=[
                    ("Excel files", "*.xls *.xlsx"),
                    ("CSV files", "*.csv"),
                    ("All files", "*.*")
                ]
            )
            
            self.log_diagnostic(f"File dialog returned: {filename}")
            
            if filename:
                self.file_path_var.set(filename)
                self.status_var.set(f"Selected: {filename}")
                self.log_diagnostic(f"File selected: {filename}")
                
                # Check file properties
                if os.path.exists(filename):
                    file_size = os.path.getsize(filename)
                    self.log_diagnostic(f"File exists, size: {file_size} bytes")
                else:
                    self.log_diagnostic("WARNING: File does not exist!")
            else:
                self.log_diagnostic("No file selected (user cancelled)")
                
        except Exception as e:
            self.log_diagnostic(f"ERROR in browse_file: {str(e)}")
            self.log_diagnostic(traceback.format_exc())
            messagebox.showerror("Error", f"Browse failed: {str(e)}")
    
    def load_and_validate(self):
        """Load and validate the data file with extensive diagnostics"""
        self.log_diagnostic("Load & Validate button clicked")
        
        file_path = self.file_path_var.get()
        self.log_diagnostic(f"File path: {file_path}")
        
        if not file_path:
            self.log_diagnostic("No file selected - showing warning")
            messagebox.showwarning("Warning", "Please select a file first")
            return
        
        self.log_diagnostic("Starting validation process...")
        
        # Start progress animation - FIXED: Use the progress bar widget, not the variable
        try:
            self.log_diagnostic("Starting progress bar animation")
            self.progress_bar.start()  # FIXED: Call start() on the progress bar widget
            self.status_var.set("Loading and validating data...")
            self.log_diagnostic("Progress bar started, status updated")
        except Exception as e:
            self.log_diagnostic(f"ERROR starting progress bar: {str(e)}")
        
        # Disable buttons during loading
        try:
            self.log_diagnostic("Disabling analysis buttons")
            self.disable_analysis_buttons()
            self.log_diagnostic("Analysis buttons disabled")
        except Exception as e:
            self.log_diagnostic(f"ERROR disabling buttons: {str(e)}")
        
        # Run validation in separate thread
        self.log_diagnostic("Starting validation thread")
        thread = threading.Thread(target=self._validate_data_thread, args=(file_path,))
        thread.daemon = True
        thread.start()
        self.log_diagnostic("Validation thread started")
    
    def _validate_data_thread(self, file_path):
        """Run data validation in separate thread with diagnostics"""
        self.log_diagnostic("Validation thread started")
        
        try:
            self.log_diagnostic(f"Starting file validation for: {file_path}")
            
            # Check file existence
            if not os.path.exists(file_path):
                self.log_diagnostic("ERROR: File does not exist!")
                self.root.after(0, self._validation_error, "File does not exist")
                return
            
            self.log_diagnostic("File exists, proceeding with validation")
            
            # Simulate a small delay to show progress animation
            self.log_diagnostic("Adding small delay for animation")
            time.sleep(0.5)
            
            # Validate the file
            self.log_diagnostic("Calling validator.validate_file()")
            self.df = self.validator.validate_file(file_path)
            self.log_diagnostic(f"Validation completed, result: {self.df is not None}")
            
            # Update GUI in main thread
            self.log_diagnostic("Scheduling GUI update in main thread")
            self.root.after(0, self._validation_complete, self.df is not None)
            
        except Exception as e:
            self.log_diagnostic(f"ERROR in validation thread: {str(e)}")
            self.log_diagnostic(traceback.format_exc())
            self.root.after(0, self._validation_error, str(e))
    
    def _validation_complete(self, success):
        """Handle validation completion in main thread"""
        self.log_diagnostic(f"Validation complete callback, success: {success}")
        
        try:
            # Stop progress animation - FIXED: Use the progress bar widget
            self.log_diagnostic("Stopping progress bar animation")
            self.progress_bar.stop()  # FIXED: Call stop() on the progress bar widget
            self.log_diagnostic("Progress bar stopped")
            
            if success:
                self.log_diagnostic("Processing successful validation")
                
                # Get validation summary
                self.log_diagnostic("Getting validation summary")
                validation_summary = self.validator.get_validation_summary()
                self.validation_report = validation_summary['report']
                self.log_diagnostic(f"Validation summary: {validation_summary}")
                
                # Display validation report
                self.log_diagnostic("Displaying validation report")
                self.display_validation_report()
                self.log_diagnostic("Validation report displayed")
                
                # Enable analysis buttons
                self.log_diagnostic("Enabling analysis buttons")
                self.enable_analysis_buttons()
                self.log_diagnostic("Analysis buttons enabled")
                
                self.status_var.set("Data loaded and validated successfully!")
                self.log_diagnostic("Status updated - success")
                messagebox.showinfo("Success", "Data loaded and validated successfully!")
                self.log_diagnostic("Success message shown")
                
            else:
                self.log_diagnostic("Processing failed validation")
                self.status_var.set("Validation failed - check report for details")
                messagebox.showerror("Error", "Data validation failed. Check the validation report for details.")
                self.log_diagnostic("Error message shown")
                
        except Exception as e:
            self.log_diagnostic(f"ERROR in validation complete: {str(e)}")
            self.log_diagnostic(traceback.format_exc())
            self.status_var.set(f"Error in completion: {str(e)}")
    
    def _validation_error(self, error_message):
        """Handle validation error in main thread"""
        self.log_diagnostic(f"Validation error callback: {error_message}")
        
        try:
            # FIXED: Use the progress bar widget
            self.progress_bar.stop()
            self.status_var.set(f"Error: {error_message}")
            messagebox.showerror("Error", f"Failed to load data: {error_message}")
            self.log_diagnostic("Error handled and message shown")
        except Exception as e:
            self.log_diagnostic(f"ERROR handling validation error: {str(e)}")
            self.log_diagnostic(traceback.format_exc())
    
    def disable_analysis_buttons(self):
        """Disable analysis buttons during operations"""
        self.log_diagnostic("Disabling analysis buttons")
        try:
            self.quick_button.config(state='disabled')
            self.clinical_button.config(state='disabled')
            self.spike_button.config(state='disabled')
            self.export_button.config(state='disabled')
            self.log_diagnostic("Analysis buttons disabled successfully")
        except Exception as e:
            self.log_diagnostic(f"ERROR disabling buttons: {str(e)}")
            self.log_diagnostic(traceback.format_exc())
    
    def display_validation_report(self):
        """Display the validation report in the text widget"""
        self.log_diagnostic("Displaying validation report")
        
        try:
            self.validation_text.delete(1.0, tk.END)
            self.log_diagnostic("Validation text cleared")
            
            report = self.validation_report
            self.log_diagnostic(f"Report contents: {len(report['errors'])} errors, {len(report['warnings'])} warnings, {len(report['info'])} info, {len(report['statistics'])} stats")
            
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
            
            self.log_diagnostic("Validation report displayed successfully")
            
        except Exception as e:
            self.log_diagnostic(f"ERROR displaying validation report: {str(e)}")
            self.log_diagnostic(traceback.format_exc())
    
    def enable_analysis_buttons(self):
        """Enable analysis buttons after successful validation"""
        self.log_diagnostic("Enabling analysis buttons")
        try:
            self.quick_button.config(state='normal')
            self.clinical_button.config(state='normal')
            self.spike_button.config(state='normal')
            self.export_button.config(state='normal')
            self.log_diagnostic("Analysis buttons enabled successfully")
        except Exception as e:
            self.log_diagnostic(f"ERROR enabling buttons: {str(e)}")
            self.log_diagnostic(traceback.format_exc())
    
    def run_quick_analysis(self):
        """Run quick analysis with diagnostics"""
        self.log_diagnostic("Quick Analysis button clicked")
        if self.df is None:
            self.log_diagnostic("No data loaded - showing warning")
            messagebox.showwarning("Warning", "No data loaded")
            return
        
        self.log_diagnostic("Starting quick analysis process...")
        # Implementation continues with similar diagnostics...
        messagebox.showinfo("Info", "Quick analysis not implemented in diagnostic mode")
    
    def run_clinical_report(self):
        """Generate clinical report with diagnostics"""
        self.log_diagnostic("Clinical Report button clicked")
        if self.df is None:
            self.log_diagnostic("No data loaded - showing warning")
            messagebox.showwarning("Warning", "No data loaded")
            return
        
        self.log_diagnostic("Starting clinical report generation...")
        try:
            self.log_diagnostic("Calling generate_clinical_report()")
            report_path = self.reporter.generate_clinical_report(self.df)
            self.log_diagnostic(f"Report generated: {report_path}")
            self.status_var.set("Clinical report generated")
            messagebox.showinfo("Success", f"Clinical report generated successfully!\nSaved to: {report_path}")
        except Exception as e:
            self.log_diagnostic(f"ERROR generating clinical report: {str(e)}")
            self.log_diagnostic(traceback.format_exc())
            messagebox.showerror("Error", f"Report generation failed: {str(e)}")
    
    def run_spike_analysis(self):
        """Run spike analysis with diagnostics"""
        self.log_diagnostic("Spike Analysis button clicked")
        messagebox.showinfo("Info", "Spike analysis not implemented in diagnostic mode")
    
    def export_results(self):
        """Export analysis results with diagnostics"""
        self.log_diagnostic("Export Results button clicked")
        messagebox.showinfo("Info", "Export not implemented in diagnostic mode")
    
    def run(self):
        """Run the diagnostic application"""
        self.log_diagnostic("Application starting...")
        self.root.mainloop()
        self.log_diagnostic("Application closed")

if __name__ == "__main__":
    print("🚀 Starting Fixed Diagnostic Glucose Monitoring Application")
    print("=" * 60)
    print("This version fixes the progress bar issue:")
    print("- Stores the actual progress bar widget (not just the variable)")
    print("- Calls .start() and .stop() on the progress bar widget")
    print("- Progress bar should now animate correctly!")
    print("=" * 60)
    
    app = FixedDiagnosticGlucoseApp()
    app.run()