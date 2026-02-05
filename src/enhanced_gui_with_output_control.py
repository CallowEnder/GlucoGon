import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
import threading
import time
import os
from validator import GlucoseDataValidator
from analyzer import GlucoseDataAnalyzer
from enhanced_reporter_with_output_control import EnhancedClinicalReporterWithOutputControl

class EnhancedGlucoseAppWithOutputControl:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Enhanced Glucose Monitoring Application - Output Control")
        self.root.geometry("1400x900")
        
        # Initialize components
        self.validator = GlucoseDataValidator()
        self.analyzer = GlucoseDataAnalyzer()
        self.reporter = EnhancedClinicalReporterWithOutputControl()
        
        self.df = None
        self.validation_report = None
        self.current_figure = None
        self.output_directory = os.getcwd()  # Default to current directory
        
        self.setup_enhanced_ui_with_output_control()
        
    def setup_enhanced_ui_with_output_control(self):
        """Setup enhanced user interface with output directory control"""
        # Create main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Enhanced Glucose Monitoring Application - Output Control", 
                               font=('Arial', 18, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=10)
        
        # File selection frame
        file_frame = ttk.LabelFrame(main_frame, text="Data File", padding="10")
        file_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        self.file_path_var = tk.StringVar()
        file_entry = ttk.Entry(file_frame, textvariable=self.file_path_var, width=70)
        file_entry.grid(row=0, column=0, padx=5, sticky=(tk.W, tk.E))
        
        browse_button = ttk.Button(file_frame, text="Browse", command=self.browse_file)
        browse_button.grid(row=0, column=1, padx=5)
        
        load_button = ttk.Button(file_frame, text="Load & Validate", command=self.load_and_validate)
        load_button.grid(row=0, column=2, padx=5)
        
        file_frame.columnconfigure(0, weight=1)
        
        # Output directory control frame
        output_frame = ttk.LabelFrame(main_frame, text="Output Directory", padding="10")
        output_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        self.output_dir_var = tk.StringVar(value=self.output_directory)
        output_entry = ttk.Entry(output_frame, textvariable=self.output_dir_var, width=70)
        output_entry.grid(row=0, column=0, padx=5, sticky=(tk.W, tk.E))
        
        browse_output_button = ttk.Button(output_frame, text="Browse Output Folder", command=self.browse_output_directory)
        browse_output_button.grid(row=0, column=1, padx=5)
        
        set_output_button = ttk.Button(output_frame, text="Set Output Directory", command=self.set_output_directory)
        set_output_button.grid(row=0, column=2, padx=5)
        
        output_frame.columnconfigure(0, weight=1)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(main_frame)
        notebook.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        
        # Validation tab
        validation_frame = ttk.Frame(notebook, padding="10")
        notebook.add(validation_frame, text="Validation Report")
        
        self.validation_text = tk.Text(validation_frame, height=12, width=90)
        self.validation_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        validation_scrollbar = ttk.Scrollbar(validation_frame, orient="vertical", command=self.validation_text.yview)
        validation_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.validation_text.configure(yscrollcommand=validation_scrollbar.set)
        
        # Graph preview tab
        graph_frame = ttk.Frame(notebook, padding="10")
        notebook.add(graph_frame, text="Graph Preview")
        
        # Graph preview controls
        controls_frame = ttk.Frame(graph_frame)
        controls_frame.pack(side=tk.TOP, fill=tk.X, pady=5)
        
        ttk.Label(controls_frame, text="Select Graph:").pack(side=tk.LEFT, padx=5)
        
        self.graph_var = tk.StringVar(value="timeline")
        graph_options = [
            ("timeline", "Glucose Timeline"),
            ("daily_averages", "Daily Averages"),
            ("dose_distribution", "Dose Distribution"),
            ("time_patterns", "Time Patterns"),
            ("food_fasting", "Food vs Fasting"),
            ("spike_recovery", "Spike Recovery"),
            ("dose_effectiveness", "Dose Effectiveness")
        ]
        
        for value, text in graph_options:
            ttk.Radiobutton(controls_frame, text=text, variable=self.graph_var, 
                           value=value, command=self.update_graph_preview).pack(side=tk.LEFT, padx=5)
        
        # Graph canvas
        self.graph_canvas_frame = ttk.Frame(graph_frame)
        self.graph_canvas_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        # Analysis buttons frame
        analysis_frame = ttk.LabelFrame(main_frame, text="Analysis Options", padding="10")
        analysis_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Quick analysis button
        quick_button = ttk.Button(analysis_frame, text="Quick Analysis", 
                                 command=self.run_quick_analysis, state='disabled')
        quick_button.grid(row=0, column=0, padx=5)
        self.quick_button = quick_button
        
        # Enhanced clinical report button
        clinical_button = ttk.Button(analysis_frame, text="Enhanced Clinical Report", 
                                    command=self.run_enhanced_clinical_report, state='disabled')
        clinical_button.grid(row=0, column=1, padx=5)
        self.clinical_button = clinical_button
        
        # Spike analysis button
        spike_button = ttk.Button(analysis_frame, text="Spike Analysis", 
                                 command=self.run_spike_analysis, state='disabled')
        spike_button.grid(row=0, column=2, padx=5)
        self.spike_button = spike_button
        
        # Export individual graphs button
        export_graphs_button = ttk.Button(analysis_frame, text="Export Individual Graphs", 
                                        command=self.export_individual_graphs, state='disabled')
        export_graphs_button.grid(row=0, column=3, padx=5)
        self.export_graphs_button = export_graphs_button
        
        # Export results button
        export_button = ttk.Button(analysis_frame, text="Export Results", 
                                  command=self.export_results, state='disabled')
        export_button.grid(row=0, column=4, padx=5)
        self.export_button = export_button
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready - Select a glucose data file and output directory")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, mode='indeterminate')
        self.progress_bar.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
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
    
    def browse_output_directory(self):
        """Browse for output directory"""
        directory = filedialog.askdirectory(
            title="Select Output Directory",
            initialdir=self.output_directory
        )
        
        if directory:
            self.output_dir_var.set(directory)
            self.status_var.set(f"Output directory selected: {directory}")
    
    def set_output_directory(self):
        """Set the output directory"""
        directory = self.output_dir_var.get()
        if directory:
            if self.reporter.set_output_directory(directory):
                self.output_directory = directory
                self.status_var.set(f"Output directory set to: {directory}")
                messagebox.showinfo("Success", f"Output directory set to: {directory}")
            else:
                messagebox.showerror("Error", f"Failed to set output directory: {directory}")
        else:
            messagebox.showwarning("Warning", "Please enter a valid directory path")
    
    def load_and_validate(self):
        """Load and validate the data file with proper threading"""
        file_path = self.file_path_var.get()
        
        if not file_path:
            messagebox.showwarning("Warning", "Please select a file first")
            return
        
        # Start progress animation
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
        # Stop progress animation
        self.progress_bar.stop()
        
        if success:
            # Get validation summary
            validation_summary = self.validator.get_validation_summary()
            self.validation_report = validation_summary['report']
            
            # Display validation report
            self.display_validation_report()
            
            # Enable analysis buttons
            self.enable_analysis_buttons()
            
            # Update graph preview
            self.update_graph_preview()
            
            self.status_var.set("Data loaded and validated successfully!")
            messagebox.showinfo("Success", "Data loaded and validated successfully!")
        else:
            self.status_var.set("Validation failed - check report for details")
            messagebox.showerror("Error", "Data validation failed. Check the validation report for details.")
    
    def _validation_error(self, error_message):
        """Handle validation error in main thread"""
        self.progress_bar.stop()
        self.status_var.set(f"Error: {error_message}")
        messagebox.showerror("Error", f"Failed to load data: {error_message}")
    
    def disable_analysis_buttons(self):
        """Disable analysis buttons during operations"""
        self.quick_button.config(state='disabled')
        self.clinical_button.config(state='disabled')
        self.spike_button.config(state='disabled')
        self.export_graphs_button.config(state='disabled')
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
        self.export_graphs_button.config(state='normal')
        self.export_button.config(state='normal')
    
    def update_graph_preview(self):
        """Update the graph preview based on selection"""
        if self.df is None:
            return
        
        # Clear previous graph
        for widget in self.graph_canvas_frame.winfo_children():
            widget.destroy()
        
        try:
            # Create figure based on selection
            fig, ax = plt.subplots(figsize=(12, 8))
            graph_type = self.graph_var.get()
            
            if graph_type == "timeline":
                self.reporter._plot_glucose_timeline(self.df, ax)
            elif graph_type == "daily_averages":
                self.reporter._plot_daily_averages(self.df, ax)
            elif graph_type == "dose_distribution":
                self.reporter._plot_dose_distribution(self.df, ax)
            elif graph_type == "time_patterns":
                self.reporter._plot_time_patterns(self.df, ax)
            elif graph_type == "food_fasting":
                self.reporter._plot_food_fasting_comparison(self.df, ax)
            elif graph_type == "spike_recovery":
                self.reporter._plot_enhanced_spike_recovery(self.df, ax)
            elif graph_type == "dose_effectiveness":
                self.reporter._plot_dose_effectiveness(self.df, ax)
            
            # Embed in tkinter
            canvas = FigureCanvasTkAgg(fig, master=self.graph_canvas_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
            
            # Add toolbar
            toolbar = canvas.get_tk_widget()
            toolbar.pack(side=tk.BOTTOM, fill=tk.X)
            
            self.current_figure = fig
            
        except Exception as e:
            error_label = ttk.Label(self.graph_canvas_frame, 
                                   text=f"Error displaying graph: {str(e)}",
                                   foreground="red")
            error_label.pack(pady=20)
    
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
    
    def run_enhanced_clinical_report(self):
        """Generate enhanced clinical report"""
        if self.df is None:
            messagebox.showwarning("Warning", "No data loaded")
            return
        
        # Ask for filename
        filename = filedialog.asksaveasfilename(
            title="Save Enhanced Clinical Report",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
            initialdir=self.output_directory,
            initialfile=f"enhanced_clinical_report_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        
        if not filename:
            return
        
        # Start progress animation
        self.progress_bar.start()
        self.status_var.set("Generating enhanced clinical report...")
        self.disable_analysis_buttons()
        
        # Run report generation in separate thread
        thread = threading.Thread(target=self._enhanced_clinical_report_thread, args=(filename,))
        thread.daemon = True
        thread.start()
    
    def _enhanced_clinical_report_thread(self, filename):
        """Generate enhanced clinical report in separate thread"""
        try:
            # Simulate processing time
            time.sleep(1)
            
            # Generate enhanced clinical report
            report_path = self.reporter.generate_enhanced_clinical_report(self.df, filename)
            
            # Update GUI in main thread
            self.root.after(0, self._enhanced_report_complete, report_path)
            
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
    
    def export_individual_graphs(self):
        """Export individual graphs for screenshot/print capability"""
        if self.df is None:
            messagebox.showwarning("Warning", "No data to export")
            return
        
        # Ask for confirmation
        result = messagebox.askyesno("Export Individual Graphs", 
                                   f"This will export all 7 individual graphs as high-resolution PNG files to:\n\n{self.output_directory}\n\nContinue?")
        
        if result:
            # Start progress animation
            self.progress_bar.start()
            self.status_var.set("Exporting individual graphs...")
            self.disable_analysis_buttons()
            
            # Run export in separate thread
            thread = threading.Thread(target=self._export_graphs_thread)
            thread.daemon = True
            thread.start()
    
    def _export_graphs_thread(self):
        """Export individual graphs in separate thread"""
        try:
            # Export individual graphs
            self.reporter._export_individual_graphs(self.df)
            
            # Update GUI in main thread
            self.root.after(0, self._export_complete, f"Individual graphs exported successfully to:\n{self.output_directory}")
            
        except Exception as e:
            self.root.after(0, self._analysis_error, str(e))
    
    def _analysis_complete(self, results, title):
        """Handle analysis completion in main thread"""
        self.progress_bar.stop()
        self.enable_analysis_buttons()
        self.status_var.set("Analysis completed")
        self.display_analysis_results(results, title)
    
    def _enhanced_report_complete(self, report_path):
        """Handle enhanced report generation completion in main thread"""
        self.progress_bar.stop()
        self.enable_analysis_buttons()
        self.status_var.set("Enhanced clinical report generated")
        messagebox.showinfo("Success", f"Enhanced clinical report generated successfully!\nSaved to: {report_path}")
    
    def _export_complete(self, message):
        """Handle export completion in main thread"""
        self.progress_bar.stop()
        self.enable_analysis_buttons()
        self.status_var.set("Export completed")
        messagebox.showinfo("Success", message)
    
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
        results_window.geometry("900x700")
        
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
        """Export analysis results with output directory control"""
        if self.df is None:
            messagebox.showwarning("Warning", "No data to export")
            return
        
        # Ask for export format
        export_window = tk.Toplevel(self.root)
        export_window.title("Export Results")
        export_window.geometry("500x400")
        
        ttk.Label(export_window, text="Select export format:").pack(pady=10)
        
        # Export options
        export_var = tk.StringVar(value="enhanced_clinical_report")
        
        ttk.Radiobutton(export_window, text="Enhanced Clinical Report (PDF)", 
                       variable=export_var, value="enhanced_clinical_report").pack(anchor=tk.W, padx=20, pady=5)
        ttk.Radiobutton(export_window, text="Enhanced Clinical Report + Individual Graphs (PDF + PNGs)", 
                       variable=export_var, value="enhanced_with_graphs").pack(anchor=tk.W, padx=20, pady=5)
        ttk.Radiobutton(export_window, text="Analysis Data (CSV)", 
                       variable=export_var, value="analysis_data").pack(anchor=tk.W, padx=20, pady=5)
        ttk.Radiobutton(export_window, text="Validation Report (TXT)", 
                       variable=export_var, value="validation_report").pack(anchor=tk.W, padx=20, pady=5)
        
        # Show current output directory
        ttk.Label(export_window, text=f"Output Directory: {self.output_directory}", 
                 font=('Arial', 8)).pack(pady=5)
        
        def perform_export():
            format_type = export_var.get()
            
            if format_type == "enhanced_clinical_report":
                filename = filedialog.asksaveasfilename(
                    title="Save Enhanced Clinical Report",
                    defaultextension=".pdf",
                    filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
                    initialdir=self.output_directory,
                    initialfile=f"enhanced_clinical_report_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                )
                if filename:
                    self.reporter.generate_enhanced_clinical_report(self.df, filename, individual_graphs=False)
                    messagebox.showinfo("Success", f"Enhanced clinical report exported to {filename}")
            
            elif format_type == "enhanced_with_graphs":
                filename = filedialog.asksaveasfilename(
                    title="Save Enhanced Clinical Report with Graphs",
                    defaultextension=".pdf",
                    filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
                    initialdir=self.output_directory,
                    initialfile=f"enhanced_clinical_report_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                )
                if filename:
                    self.reporter.generate_enhanced_clinical_report(self.df, filename, individual_graphs=True)
                    messagebox.showinfo("Success", f"Enhanced clinical report with individual graphs exported to {filename} and PNG files in {self.output_directory}")
            
            elif format_type == "analysis_data":
                filename = filedialog.asksaveasfilename(
                    title="Save Analysis Data",
                    defaultextension=".csv",
                    filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                    initialdir=self.output_directory,
                    initialfile=f"glucose_analysis_data_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv"
                )
                if filename:
                    self.df.to_csv(filename, index=False)
                    messagebox.showinfo("Success", f"Analysis data exported to {filename}")
            
            elif format_type == "validation_report":
                filename = filedialog.asksaveasfilename(
                    title="Save Validation Report",
                    defaultextension=".txt",
                    filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                    initialdir=self.output_directory,
                    initialfile=f"validation_report_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.txt"
                )
                if filename:
                    with open(filename, 'w') as f:
                        f.write(str(self.validation_report))
                    messagebox.showinfo("Success", f"Validation report exported to {filename}")
            
            export_window.destroy()
        
        ttk.Button(export_window, text="Export", command=perform_export).pack(pady=20)
    
    def run(self):
        """Run the enhanced application with output control"""
        self.root.mainloop()

if __name__ == "__main__":
    app = EnhancedGlucoseAppWithOutputControl()
    app.run()