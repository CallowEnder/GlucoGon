# GlucoGon 🩸

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Tests](https://github.com/CallowEnder/GlucoGon/workflows/Tests/badge.svg)](https://github.com/CallowEnder/GlucoGon/actions)

**Intelligent Glucose Monitoring with Proactive Data Analysis**

GlucoGon transforms your glucose data into actionable insights through advanced visualization and intelligent analysis. Our proactive system guides you toward better data collection and provides clear recommendations for improving your glucose monitoring.

## 🌟 Key Features

### 📊 **Proactive CSV Analysis**
- **Smart Data Detection**: Automatically analyzes your CSV files and determines available graphs
- **User-Friendly Guidance**: Provides specific recommendations for data improvement
- **Progressive Enhancement**: System adapts as you add more data types
- **Data Quality Scoring**: Rates your data quality on a 0-100 scale

### 🎯 **Seven Graph Types**
1. **Monthly Trends** - Track glucose patterns across months
2. **Time in Range** - Monitor percentage of time in target glucose range
3. **Glucose Distribution** - Visualize glucose value distributions
4. **Daily Patterns** - Identify daily glucose cycles *(requires time data)*
5. **Weekly Patterns** - Spot weekly glucose trends *(requires time data)*
6. **Medication Timing** - Analyze medication effectiveness *(requires medication data)*
7. **Correlation Analysis** - Discover lifestyle factor relationships *(requires lifestyle data)*

### 🧠 **Intelligent Column Mapping**
Automatically recognizes and maps your column names:
- `Date` → Date information
- `DateTime` → Date and time information  
- `Glucose` → Glucose measurements
- `Medication` → Medication tracking
- `Exercise` → Physical activity
- `Carbs` → Carbohydrate intake

## 🚀 Quick Start

### Installation
```bash
# Clone the repository
git clone https://github.com/CallowEnder/GlucoGon.git
cd GlucoGon

# Install dependencies
pip install -r requirements.txt

# Run the application
python src/main.py
```

### Your First Analysis
```bash
# Analyze your CSV file from command line
python src/analysis/proactive_analyzer.py your_glucose_data.csv

# Or use the GUI for interactive analysis
python src/main.py
```

## 📈 What You Can Discover

### With Basic Data (Date + Glucose)
- ✅ **3 out of 7 graphs available**
- Monthly glucose trends and patterns
- Time-in-range analysis and target achievement
- Glucose distribution statistics

### With Enhanced Data (DateTime + Additional Factors)
- ✅ **All 7 graphs available**
- Daily and weekly glucose cycles
- Medication timing effectiveness
- Lifestyle factor correlations
- Comprehensive glucose management insights

## 📋 Data Requirements

### Minimum Requirements
```csv
Date,Glucose
2024-01-01,120
2024-01-02,135
2024-01-03,118
```

### Enhanced Data Format
```csv
DateTime,Glucose,Medication,Exercise,Carbs
2024-01-01 08:30,120,Metformin 500mg,30min walk,45g
2024-01-01 12:15,135,Insulin 8 units,None,60g
2024-01-01 18:45,118,None,45min yoga,30g
```

## 🔧 System Requirements

- **Python**: 3.8 or higher
- **Operating System**: Windows, macOS, Linux
- **Dependencies**: See requirements.txt
- **Memory**: 2GB RAM minimum
- **Storage**: 500MB free space

## 🎯 Sample Analysis Output

```
GLUCOSE DATA ANALYSIS REPORT
============================================================
📁 File: your_glucose_data.csv
📊 Rows: 365, Columns: 5
📋 Columns: DateTime, Glucose, Medication, Exercise, Carbs

📈 Data Quality Score: 95.0/100

GRAPH AVAILABILITY
============================================================

Monthly Trends:
   ✅ Available - Shows glucose trends across months

Time in Range:
   ✅ Available - Shows percentage of time glucose is in target range

Glucose Distribution:
   ✅ Available - Shows distribution of glucose values

Daily Patterns:
   ✅ Available - Shows glucose patterns throughout the day

Weekly Patterns:
   ✅ Available - Shows glucose patterns across weeks

Medication Timing:
   ✅ Available - Shows timing of medication relative to glucose levels

Correlation Analysis:
   ✅ Available - Shows relationships between glucose and lifestyle factors

============================================================
Analysis complete: 7/7 graphs available with your data.
============================================================
```

## 🧪 Testing

Run the comprehensive test suite:
```bash
# Run all tests
python -m pytest tests/

# Run specific test modules
python -m pytest tests/test_proactive_analyzer.py
python -m pytest tests/test_validator.py

# Run with coverage
python -m pytest --cov=src tests/
```

## 📚 Documentation

- **[User Guide](docs/USER_GUIDE.md)** - Complete user documentation
- **[API Reference](docs/API_REFERENCE.md)** - Developer documentation
- **[Contributing](docs/CONTRIBUTING.md)** - How to contribute to the project

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](docs/CONTRIBUTING.md) for details on:
- Code of conduct
- Development setup
- Pull request process
- Testing requirements

## 📊 Examples

See the `examples/` directory for:
- Sample glucose data files
- Analysis demonstration scripts
- Integration examples
- Best practices for data collection

## 🔒 Privacy & Security

- **No Data Collection**: All processing happens locally on your machine
- **Privacy First**: Your medical data never leaves your computer
- **Secure by Design**: Built with security best practices
- **Open Source**: Full transparency with MIT license

## 🐛 Bug Reports & Feature Requests

Please use GitHub Issues for:
- Bug reports
- Feature requests
- Questions about usage
- Suggestions for improvement

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Healthcare professionals who provided insights on glucose monitoring
- Open source community for testing and feedback
- Contributors who helped improve the proactive analysis system

---

**Made with ❤️ for better glucose monitoring and health outcomes**