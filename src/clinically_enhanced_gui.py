import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib
matplotlib.use('TkAgg')  # Explicitly set TkAgg backend for tkinter
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
import threading
import time
import os
from validator import GlucoseDataValidator
from analyzer import GlucoseDataAnalyzer
from clinically_enhanced_reporter import ClinicallyEnhancedReporter
from proactive_csv_analyzer import ProactiveCSVAnalyzer

class ClinicallyEnhancedGlucoseApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Clinical Glucose Monitoring - Enhanced")
        
        # Adaptive window sizing based on screen size
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Set window size to 80% of screen size, but not smaller than minimum
        window_width = max(1200, int(screen_width * 0.8))
        window_height = max(700, int(screen_height * 0.8))
        
        # Center the window
        x_position = (screen_width - window_width) // 2
        y_position = (screen_height - window_height) // 2
        
        self.root.geometry(f"{window_width}x{window_height}+{x_position}+{y_position}")
        self.root.minsize(1200, 700)  # Set minimum window size
        self.root.resizable(True, True)  # Make window resizable
        
        # Initialize components
        self.validator = GlucoseDataValidator()
        self.analyzer = GlucoseDataAnalyzer()
        self.reporter = ClinicallyEnhancedReporter()
        self.proactive_analyzer = ProactiveCSVAnalyzer()
        
        self.df = None
        self.validation_report = None
        self.current_figure = None
        self.output_directory = os.getcwd()  # Default to current directory
        self.graph_cache = {}  # Cache for pre-generated graphs
        
        self.setup_ui()
        
        # Set up window close handler
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def setup_ui(self):
        """Setup user interface with clinical focus"""
        # Configure custom styles
        style = ttk.Style()
        style.configure('Gray.TRadiobutton', foreground='gray', background='lightgray')
        
        # Create main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Clinical Glucose Monitoring - Enhanced", 
                               font=('Arial', 16, 'bold'))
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
        
        browse_output_button = ttk.Button(output_frame, text="Browse Output Folder", command=self.browse_and_set_output_directory)
        browse_output_button.grid(row=0, column=1, padx=5)
        
        output_frame.columnconfigure(0, weight=1)
        
        # Create notebook for tabs with proper sizing
        notebook = ttk.Notebook(main_frame)
        notebook.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        
        # Configure notebook to expand properly
        main_frame.rowconfigure(3, weight=3)  # Give more weight to notebook row
        
        # Validation tab
        validation_frame = ttk.Frame(notebook, padding="10")
        notebook.add(validation_frame, text="Validation Report")
        
        self.validation_text = tk.Text(validation_frame, height=12, width=90)
        self.validation_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        validation_scrollbar = ttk.Scrollbar(validation_frame, orient="vertical", command=self.validation_text.yview)
        validation_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.validation_text.configure(yscrollcommand=validation_scrollbar.set)
        
        # Graph preview tab with proper sizing
        graph_frame = ttk.Frame(notebook, padding="10")
        notebook.add(graph_frame, text="Graph Preview")
        
        # Configure graph frame to expand properly
        graph_frame.columnconfigure(0, weight=1)
        graph_frame.rowconfigure(1, weight=1)  # Graph canvas gets most space
        
        # Graph preview controls using grid for better layout control
        controls_frame = ttk.Frame(graph_frame)
        controls_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(controls_frame, text="Select Graph:").pack(side=tk.LEFT, padx=5)
        
        self.graph_var = tk.StringVar(value="timeline")
        self.graph_options = [
            ("timeline", "Glucose Timeline"),
            ("daily_averages", "Daily Averages"),
            ("dose_distribution", "Dose Distribution"),
            ("time_patterns", "Time Patterns"),
            ("food_fasting", "Food vs Fasting"),
            ("spike_recovery", "Spike Recovery"),
            ("dose_effectiveness", "Dose Effectiveness")
        ]
        
        # Store radio button widgets for dynamic enabling/disabling
        self.graph_radio_buttons = {}
        
        for value, text in self.graph_options:
            rb = ttk.Radiobutton(controls_frame, text=text, variable=self.graph_var, 
                               value=value, command=self.update_graph_preview)
            rb.pack(side=tk.LEFT, padx=5)
            self.graph_radio_buttons[value] = rb
        
        # Graph canvas with proper sizing using grid
        self.graph_canvas_frame = ttk.Frame(graph_frame)
        self.graph_canvas_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # Configure grid weights for proper expansion
        graph_frame.rowconfigure(1, weight=1)  # Graph canvas gets most space
        
        # Store references for proper cleanup
        self.current_canvas = None
        self.current_toolbar = None
        self.current_canvas_container = None
        
        # Ensure minimum size for graph preview area
        self.graph_canvas_frame.configure(height=400)  # Minimum height for graph preview
        
        # Analysis buttons frame
        analysis_frame = ttk.LabelFrame(main_frame, text="Analysis Options", padding="10")
        analysis_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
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
        
        # Export individual graphs button
        export_graphs_button = ttk.Button(analysis_frame, text="Export Individual Graphs", 
                                        command=self.export_individual_graphs, state='disabled')
        export_graphs_button.grid(row=0, column=3, padx=5)
        self.export_graphs_button = export_graphs_button
        
        # Export results button (removed as suggested - functionality duplicated by Export Individual Graphs)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, mode='indeterminate')
        self.progress_bar.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Status bar with helpful information
        self.status_var = tk.StringVar()
        self.status_var.set("Ready - Select a glucose data file and output directory")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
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
    
    def browse_and_set_output_directory(self):
        """Browse and automatically set output directory in one step"""
        directory = filedialog.askdirectory(
            title="Select Output Directory",
            initialdir=self.output_directory
        )
        
        if directory:
            # Set the directory in the UI
            self.output_dir_var.set(directory)
            
            # Apply the directory setting immediately
            if self.reporter.set_output_directory(directory):
                self.output_directory = directory
                self.status_var.set(f"Output directory set to: {directory}")
                messagebox.showinfo("Success", f"Output directory set to: {directory}")
            else:
                messagebox.showerror("Error", f"Failed to set output directory: {directory}")
    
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
            
            # Update graph availability based on data requirements
            self.update_graph_availability()
            
            # Update graph preview
            self.update_graph_preview()
            
            self.status_var.set("Data loaded and validated successfully!")
            messagebox.showinfo("Success", "Data loaded and validated successfully!")
        else:
            # Use proactive analyzer to provide detailed analysis
            try:
                file_path = self.file_path_var.get()
                proactive_analysis = self.proactive_analyzer.analyze_csv_file(file_path)
                
                # Create a comprehensive validation report
                self.validation_report = {
                    'errors': ["Validation failed - see detailed analysis below"],
                    'warnings': [],
                    'info': [proactive_analysis.get('user_friendly_report', 'No detailed analysis available')],
                    'statistics': proactive_analysis.get('basic_info', {})
                }
                
                # Display the proactive analysis report
                self.display_proactive_analysis(proactive_analysis)
                
                self.status_var.set("Validation failed - check analysis report")
                messagebox.showerror("Analysis Required", "Your CSV needs specific data improvements. Check the analysis report for details.")
                
            except Exception as analysis_error:
                # Fallback to original validation report
                validation_summary = self.validator.get_validation_summary()
                self.validation_report = validation_summary['report']
                
                # Display validation report even when validation fails
                self.display_validation_report()
                
                self.status_var.set("Validation failed - check report for details")
                messagebox.showerror("Error", f"Data validation failed. Check the validation report for details.")
    
    def _validation_error(self, error_message):
        """Handle validation error in main thread"""
        self.progress_bar.stop()
        
        # Get validation summary for error cases too
        try:
            validation_summary = self.validator.get_validation_summary()
            self.validation_report = validation_summary['report']
            
            # Display validation report even when validation has exceptions
            self.display_validation_report()
        except:
            # If we can't get validation summary, just show the error
            pass
        
        self.status_var.set(f"Error: {error_message}")
        messagebox.showerror("Error", f"Failed to load data: {error_message}")
    
    def disable_analysis_buttons(self):
        """Disable analysis buttons during operations"""
        self.quick_button.config(state='disabled')
        self.clinical_button.config(state='disabled')
        self.spike_button.config(state='disabled')
        self.export_graphs_button.config(state='disabled')
    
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
    
    def display_proactive_analysis(self, analysis):
        """Display proactive CSV analysis in the text widget"""
        self.validation_text.delete(1.0, tk.END)
        
        if analysis['status'] == 'error':
            self.validation_text.insert(tk.END, f"❌ Error: {analysis['error_message']}\n", 'error')
            return
        
        # Display user-friendly report
        user_report = self.proactive_analyzer.generate_user_friendly_report(analysis)
        self.validation_text.insert(tk.END, user_report, 'info')
        
        # Add detailed analysis section
        self.validation_text.insert(tk.END, "\n\n" + "="*50 + "\n", 'info')
        self.validation_text.insert(tk.END, "📊 DETAILED ANALYSIS\n", 'info')
        self.validation_text.insert(tk.END, "="*50 + "\n\n", 'info')
        
        # Graph availability details
        self.validation_text.insert(tk.END, "Graph Requirements Analysis:\n", 'info')
        for graph_name, status in analysis['graph_availability'].items():
            if status['available']:
                self.validation_text.insert(tk.END, f"  ✅ {graph_name}: Ready\n", 'info')
            else:
                self.validation_text.insert(tk.END, f"  ❌ {graph_name}: {status['reason']}\n", 'warning')
                if status['missing_requirements']:
                    for req in status['missing_requirements']:
                        self.validation_text.insert(tk.END, f"     • {req}\n", 'warning')
        
        # Data quality details
        quality = analysis['data_quality']
        self.validation_text.insert(tk.END, f"\n📈 Data Quality Score: {quality['overall_score']:.1f}/100\n", 'stats')
        self.validation_text.insert(tk.END, f"  Completeness: {quality['completeness']:.1f}%\n", 'stats')
        self.validation_text.insert(tk.END, f"  Consistency: {quality['consistency']:.1f}%\n", 'stats')
        self.validation_text.insert(tk.END, f"  Validity: {quality['validity']:.1f}%\n", 'stats')
        
        if quality['issues']:
            self.validation_text.insert(tk.END, "  Issues:\n", 'warning')
            for issue in quality['issues']:
                self.validation_text.insert(tk.END, f"    ⚠️ {issue}\n", 'warning')
    
    def update_graph_availability(self):
        """Update graph availability based on data requirements"""
        if self.df is None:
            return
        
        # Check available columns
        columns = self.df.columns.tolist()
        has_datetime = 'DateTime' in columns
        has_glucose = 'GlucoseA' in columns
        has_dose = 'Dose' in columns or 'Daily_Dose' in columns
        has_note = 'Note' in columns
        
        # Prepare data to check derived columns
        try:
            df_prepared = self.reporter.prepare_data(self.df)
            has_dateonly = 'DateOnly' in df_prepared.columns
            has_daily_dose = 'Daily_Dose' in df_prepared.columns
            has_food_data = has_note and df_prepared['Note'].str.contains('food', case=False, na=False).any()
            has_fasting_data = has_note and df_prepared['Note'].str.contains('fast', case=False, na=False).any()
        except Exception as e:
            print(f"Error preparing data for graph availability check: {e}")
            has_dateonly = has_datetime
            has_daily_dose = has_dose
            has_food_data = False
            has_fasting_data = False
        
        # Define graph requirements
        graph_requirements = {
            'timeline': {'name': 'Glucose Timeline', 'requires': [has_glucose, has_datetime], 'message': 'Requires glucose and datetime data'},
            'daily_averages': {'name': 'Daily Averages', 'requires': [has_glucose, has_dateonly], 'message': 'Requires glucose and date data'},
            'dose_distribution': {'name': 'Dose Distribution', 'requires': [has_glucose, has_daily_dose], 'message': 'Requires glucose and dose data'},
            'time_patterns': {'name': 'Time Patterns', 'requires': [has_glucose, has_datetime], 'message': 'Requires glucose and time data'},
            'food_fasting': {'name': 'Food vs Fasting', 'requires': [has_glucose, has_food_data, has_fasting_data], 'message': 'Requires food and fasting notes'},
            'spike_recovery': {'name': 'Spike Recovery', 'requires': [has_glucose, has_datetime, has_food_data], 'message': 'Requires glucose, time, and food notes'},
            'dose_effectiveness': {'name': 'Dose Effectiveness', 'requires': [has_glucose, has_daily_dose], 'message': 'Requires glucose and dose data'}
        }
        
        # Update radio button states
        for graph_type, info in graph_requirements.items():
            available = all(info['requires'])
            rb = self.graph_radio_buttons[graph_type]
            
            if available:
                rb.config(state='normal', text=info['name'])
                rb.config(style='TRadiobutton')  # Normal style
            else:
                rb.config(state='disabled', text=f"{info['name']} ({info['message']})")
                rb.config(style='Gray.TRadiobutton')  # Grayed out style
        
        # If current selection is unavailable, switch to first available
        current_graph = self.graph_var.get()
        if not all(graph_requirements[current_graph]['requires']):
            for graph_type, info in graph_requirements.items():
                if all(info['requires']):
                    self.graph_var.set(graph_type)
                    break
        
        print(f"📊 Graph availability updated - Current: {self.graph_var.get()}")
    
    def enable_analysis_buttons(self):
        """Enable analysis buttons after successful validation"""
        self.quick_button.config(state='normal')
        self.clinical_button.config(state='normal')
        self.spike_button.config(state='normal')
        self.export_graphs_button.config(state='normal')
        
        # Pre-generate all graphs for preview
        self.status_var.set("Pre-generating graphs for preview...")
        self.pre_generate_all_graphs()
        self.status_var.set("Ready - Graphs available for preview")
    
    def pre_generate_all_graphs(self):
        """Pre-generate all graphs for preview using prepared data"""
        if self.df is None:
            return
        
        # Ensure data is prepared first
        try:
            df_prepared = self.reporter.prepare_data(self.df)
        except Exception as e:
            print(f"Error preparing data for graph generation: {e}")
            return
        
        # Clear existing cache
        self.graph_cache = {}
        
        # Define all graph types
        graph_types = [
            "timeline", "daily_averages", "dose_distribution", 
            "time_patterns", "food_fasting", "spike_recovery", "dose_effectiveness"
        ]
        
        # Pre-generate each graph type
        for graph_type in graph_types:
            try:
                import matplotlib.pyplot as plt
                fig, ax = plt.subplots(figsize=(8, 5))
                
                # Generate the graph using prepared data
                if graph_type == "timeline":
                    self.reporter._plot_glucose_timeline(df_prepared, ax)
                elif graph_type == "daily_averages":
                    self.reporter._plot_daily_averages(df_prepared, ax)
                elif graph_type == "dose_distribution":
                    self.reporter._plot_dose_distribution(df_prepared, ax)
                elif graph_type == "time_patterns":
                    self.reporter._plot_time_patterns(df_prepared, ax)
                elif graph_type == "food_fasting":
                    self.reporter._plot_food_fasting_comparison(df_prepared, ax)
                elif graph_type == "spike_recovery":
                    self.reporter._plot_spike_recovery(df_prepared, ax)
                elif graph_type == "dose_effectiveness":
                    self.reporter._plot_dose_effectiveness(df_prepared, ax)
                
                # Set title
                ax.set_title(graph_type.replace('_', ' ').title(), fontsize=12, fontweight='bold')
                
                # Store in cache
                self.graph_cache[graph_type] = fig
                print(f"✅ Pre-generated {graph_type} graph successfully")
                
            except Exception as e:
                print(f"❌ Error pre-generating {graph_type}: {e}")
                # Create a simple error figure
                fig, ax = plt.subplots(figsize=(8, 5))
                ax.text(0.5, 0.5, f"Error generating {graph_type}\n{str(e)}", 
                       ha='center', va='center', transform=ax.transAxes)
                self.graph_cache[graph_type] = fig
    
    def update_graph_preview(self):
        """Update the graph preview based on selection with robust tkinter/matplotlib integration"""
        if self.df is None:
            return
        
        # Clear previous graph completely using stored references
        if self.current_canvas:
            self.current_canvas.get_tk_widget().destroy()
            self.current_canvas = None
        if self.current_toolbar:
            self.current_toolbar.destroy()
            self.current_toolbar = None
        if self.current_canvas_container:
            self.current_canvas_container.destroy()
            self.current_canvas_container = None
        if self.current_figure:
            import matplotlib.pyplot as plt
            plt.close(self.current_figure)
            self.current_figure = None
        
        # Force cleanup of any remaining widgets
        for widget in self.graph_canvas_frame.winfo_children():
            widget.destroy()
        
        # Force garbage collection to prevent memory issues
        import gc
        gc.collect()
        
        try:
            graph_type = self.graph_var.get()
            print(f"🔄 Updating graph preview to: {graph_type}")
            
            # Create robust canvas container
            canvas_container = ttk.Frame(self.graph_canvas_frame)
            canvas_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            
            # Get or create figure
            if graph_type in self.graph_cache:
                fig = self.graph_cache[graph_type]
                print(f"📊 Using cached {graph_type} graph")
            else:
                # Fallback: generate graph on demand if not in cache
                import matplotlib.pyplot as plt
                fig, ax = plt.subplots(figsize=(10, 6))
                
                # Ensure data is prepared for graph generation
                df_prepared = self.reporter.prepare_data(self.df)
                
                if graph_type == "timeline":
                    self.reporter._plot_glucose_timeline(df_prepared, ax)
                elif graph_type == "daily_averages":
                    self.reporter._plot_daily_averages(df_prepared, ax)
                elif graph_type == "dose_distribution":
                    self.reporter._plot_dose_distribution(df_prepared, ax)
                elif graph_type == "time_patterns":
                    self.reporter._plot_time_patterns(df_prepared, ax)
                elif graph_type == "food_fasting":
                    self.reporter._plot_food_fasting_comparison(df_prepared, ax)
                elif graph_type == "spike_recovery":
                    self.reporter._plot_spike_recovery(df_prepared, ax)
                elif graph_type == "dose_effectiveness":
                    self.reporter._plot_dose_effectiveness(df_prepared, ax)
                
                # Set title for the graph
                ax.set_title(graph_type.replace('_', ' ').title(), fontsize=14, fontweight='bold')
                print(f"🎨 Generated {graph_type} graph on demand")
            
            # Create the matplotlib canvas with proper integration
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
            canvas = FigureCanvasTkAgg(fig, master=canvas_container)
            
            # Force the canvas to draw
            canvas.draw()
            
            # Get the tkinter widget and configure it properly
            canvas_widget = canvas.get_tk_widget()
            canvas_widget.config(width=800, height=500, bg='white')
            canvas_widget.pack(fill=tk.BOTH, expand=True, side=tk.TOP)
            
            # Add toolbar below canvas
            toolbar = NavigationToolbar2Tk(canvas, canvas_container)
            toolbar.update()
            toolbar.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)
            
            # Force update of the entire frame
            self.graph_canvas_frame.update_idletasks()
            canvas_container.update_idletasks()
            
            # Store references for proper cleanup
            self.current_canvas = canvas
            self.current_toolbar = toolbar
            self.current_canvas_container = canvas_container
            self.current_figure = fig
            
            # Verify the graph has visual elements
            collections = len(fig.gca().collections)
            lines = len(fig.gca().lines)
            patches = len(fig.gca().patches)
            texts = len(fig.gca().texts)
            total_elements = collections + lines + patches + texts
            
            if total_elements > 0:
                print(f"✅ Successfully displayed {graph_type} graph - Elements: {total_elements}")
            else:
                print(f"⚠️  {graph_type} graph appears empty")
                
        except Exception as e:
            print(f"❌ Error displaying {graph_type} graph: {e}")
            import traceback
            traceback.print_exc()
            
            error_label = ttk.Label(self.graph_canvas_frame, 
                                   text=f"Error displaying graph: {str(e)}",
                                   foreground="red", wraplength=600)
            error_label.pack(pady=20, padx=20)
    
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
        
        # Ask for filename
        filename = filedialog.asksaveasfilename(
            title="Save Clinical Report",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
            initialdir=self.output_directory,
            initialfile=f"clinical_report_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        
        if not filename:
            return
        
        # Start progress animation
        self.progress_bar.start()
        self.status_var.set("Generating clinical report...")
        self.disable_analysis_buttons()
        
        # Run report generation in separate thread
        thread = threading.Thread(target=self._clinical_report_thread, args=(filename,))
        thread.daemon = True
        thread.start()
    
    def _clinical_report_thread(self, filename):
        """Generate clinical report in separate thread"""
        try:
            # Simulate processing time
            time.sleep(1)
            
            # Generate clinical report
            report_path = self.reporter.generate_clinical_report(self.df, filename)
            
            # Update GUI in main thread
            self.root.after(0, self._clinical_report_complete, report_path)
            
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
        
        # Ask user to choose export directory
        export_dir = filedialog.askdirectory(
            title="Select Directory for Individual Graphs",
            initialdir=self.output_directory
        )
        
        if not export_dir:  # User cancelled
            return
        
        # Update output directory
        self.output_directory = export_dir
        self.output_dir_var.set(export_dir)
        
        # Ask for confirmation with chosen directory
        result = messagebox.askyesno("Export Individual Graphs", 
                                   f"This will export all 7 individual graphs as high-resolution PNG files to:\n\n{export_dir}\n\nContinue?")
        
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
    
    def _clinical_report_complete(self, report_path):
        """Handle clinical report generation completion in main thread"""
        self.progress_bar.stop()
        self.enable_analysis_buttons()
        self.status_var.set("Clinical report generated")
        messagebox.showinfo("Success", f"Clinical report generated successfully!\nSaved to: {report_path}")
    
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
    
    def on_closing(self):
        """Clean up resources before closing"""
        try:
            # Close any existing matplotlib figure
            if hasattr(self, 'current_figure') and self.current_figure:
                import matplotlib.pyplot as plt
                plt.close(self.current_figure)
                self.current_figure = None
            
            # Destroy the window
            self.root.destroy()
        except Exception as e:
            print(f"Error during cleanup: {e}")
            self.root.destroy()
    
    def run(self):
        """Run the clinical application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = ClinicallyEnhancedGlucoseApp()
    app.run()