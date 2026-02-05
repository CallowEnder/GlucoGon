# GlucoseMonitoringApp 🩸

A comprehensive clinical glucose monitoring application with advanced data analysis, visualization, and proactive CSV validation.

## 🌟 Features

### Core Functionality
- **📊 Data Validation**: Proactive CSV analysis with detailed error reporting
- **📈 Interactive Graphs**: 7 different clinical visualization types
- **🔍 Smart Analysis**: Automatic detection of data patterns and quality issues
- **📋 Professional Reports**: Generate clinical-grade reports with statistics
- **🎯 User-Friendly**: Intuitive GUI with real-time feedback

### Graph Types
1. **Glucose Timeline** - Continuous glucose monitoring over time
2. **Daily Averages** - Average glucose levels per day
3. **Dose Distribution** - Medication dose pattern analysis
4. **Time Patterns** - Glucose patterns by time of day
5. **Food vs Fasting** - Compare glucose after meals vs fasting
6. **Spike Recovery** - Analyze glucose spikes and recovery patterns
7. **Dose Effectiveness** - Medication effectiveness analysis

### Advanced Features
- **🧠 Proactive CSV Analysis**: Analyzes your data and tells you exactly what's needed
- **📊 Data Quality Scoring**: Comprehensive quality assessment (0-100)
- **⚡ Real-time Validation**: Immediate feedback on data issues
- **🎨 Professional UI**: Clinical-focused interface with progress indicators
- **💾 Export Options**: Save graphs and reports in multiple formats

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/GlucoseMonitoringApp.git
   cd GlucoseMonitoringApp
   ```

2. **Create virtual environment** (recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   cd src
   python clinically_enhanced_gui.py
   ```

## 📊 Data Format

### Required Columns
Your CSV file should contain these columns:
- **DateTime** (or Date): Date and time of glucose reading
- **GlucoseA** (or Glucose): Glucose level (mg/dL or mmol/L)
- **Dose**: Medication dose amount
- **Note**: Additional notes (food, fasting, etc.)

### Example CSV Format
```csv
DateTime,GlucoseA,Dose,Note
2024-01-01 08:00,120,10,fasting
2024-01-01 12:00,140,0,food lunch
2024-01-01 18:00,110,15,food dinner
```

### Proactive Analysis
The app analyzes your CSV and provides:
- **Data Quality Score**: Overall assessment (0-100)
- **Graph Availability**: Which graphs work with your data
- **Specific Recommendations**: Exactly what data to add for missing graphs
- **Detailed Analysis**: Column-by-column breakdown

## 🛠️ Architecture

### Core Components
```
GlucoseMonitoringApp/
├── src/
│   ├── clinically_enhanced_gui.py      # Main GUI application
│   ├── validator.py                    # Data validation engine
│   ├── analyzer.py                     # Data analysis algorithms
│   ├── clinically_enhanced_reporter.py # Report generation
│   ├── proactive_csv_analyzer.py       # Proactive CSV analysis
│   └── utils/                          # Utility functions
├── example_data/                       # Sample data files
├── tests/                             # Unit tests
├── docs/                              # Documentation
└── requirements.txt                   # Python dependencies
```

### Key Classes
- **`ClinicallyEnhancedGlucoseApp`**: Main GUI controller
- **`ProactiveCSVAnalyzer`**: Intelligent data analysis
- **`GlucoseDataValidator`**: Data validation engine
- **`ClinicallyEnhancedReporter`**: Report and graph generation

## 📈 Usage Examples

### Loading Data
1. Click "Browse" to select your CSV file
2. Click "Load and Validate" to analyze your data
3. View the proactive analysis report
4. Generate available graphs and reports

### Understanding Analysis Results
```
📊 CSV File Analysis Report
========================================
File: your_data.csv
Rows: 50
Columns: 4

🔍 Data Quality Summary:
  Overall Score: 85.5/100
  Completeness: 92.0%
  Consistency: 98.0%
  Validity: 66.5%

📈 Graph Availability:
  ✅ Daily Averages: Available
  ✅ Dose Distribution: Available
  ❌ Time Patterns: Missing: Time information

💡 Recommendations:
  • Add time information to your Date column
  • You can create 6 out of 7 graphs
```

## 🧪 Testing

### Run Unit Tests
```bash
python -m pytest tests/ -v
```

### Run with Coverage
```bash
python -m pytest tests/ --cov=src --cov-report=html
```

### Test Data Validation
```bash
python src/test_validation.py
```

## 🔧 Development

### Code Style
- Follow PEP 8 guidelines
- Use Black for code formatting
- Run flake8 for linting

### Adding New Features
1. Create feature branch: `git checkout -b feature/new-feature`
2. Implement changes with tests
3. Run tests: `pytest`
4. Submit pull request

### Adding New Graph Types
1. Update `graph_requirements` in `proactive_csv_analyzer.py`
2. Implement graph generation in `clinically_enhanced_reporter.py`
3. Add UI controls in `clinically_enhanced_gui.py`
4. Update tests and documentation

## 📋 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Ensure all tests pass
5. Submit a pull request

### Code Guidelines
- Write clear, readable code
- Add docstrings to all functions
- Include unit tests for new features
- Update documentation as needed

## 🐛 Bug Reports

Please report bugs using GitHub Issues. Include:
- Operating system and Python version
- Steps to reproduce the issue
- Expected vs actual behavior
- Sample data file (if applicable)

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with Python, Tkinter, and Pandas
- Inspired by clinical glucose monitoring needs
- Thanks to the open-source community for excellent libraries

## 📞 Support

- 📧 Email: your.email@example.com
- 🐛 Issues: [GitHub Issues](https://github.com/yourusername/GlucoseMonitoringApp/issues)
- 📖 Documentation: [Wiki](https://github.com/yourusername/GlucoseMonitoringApp/wiki)

---

**⭐ Star this repository if you find it useful!**