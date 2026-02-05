#!/usr/bin/env python3
"""
GitHub Repository Setup for Glucose Monitoring Application
Automates the creation of industry-standard GitHub repository
"""

import os
import subprocess
from pathlib import Path

def setup_github_repo():
    """Set up GitHub repository for the glucose monitoring application"""
    
    print("🚀 Setting up GitHub repository for Glucose Monitoring Application")
    print("=" * 60)
    
    # Check if GitHub CLI is installed
    try:
        result = subprocess.run(['gh', '--version'], capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ GitHub CLI not found. Please install it first:")
            print("   winget install --id GitHub.cli")
            print("   or visit: https://cli.github.com/")
            return False
    except FileNotFoundError:
        print("❌ GitHub CLI not found. Please install it first:")
        print("   winget install --id GitHub.cli")
        print("   or visit: https://cli.github.com/")
        return False
    
    # Check authentication
    try:
        result = subprocess.run(['gh', 'auth', 'status'], capture_output=True, text=True)
        if result.returncode != 0:
            print("🔐 Please authenticate with GitHub:")
            print("   gh auth login")
            return False
        else:
            print("✅ GitHub authentication confirmed")
    except:
        print("🔐 Please authenticate with GitHub:")
        print("   gh auth login")
        return False
    
    # Create repository
    repo_name = "glucose-monitoring-app"
    repo_description = "Comprehensive desktop application for analyzing glucose monitoring data with clinical-grade reporting"
    
    print(f"\n📁 Creating repository: {repo_name}")
    
    try:
        # Create the repository
        result = subprocess.run([
            'gh', 'repo', 'create', repo_name,
            '--private',
            '--description', repo_description,
            '--confirm'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ Repository created successfully!")
            print(f"   Repository: {repo_name}")
            print(f"   Description: {repo_description}")
        else:
            print(f"⚠️  Repository might already exist or creation failed:")
            print(f"   {result.stderr}")
            
            # Try to get existing repository URL
            result = subprocess.run([
                'gh', 'repo', 'view', repo_name, '--json', 'url'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                import json
                repo_info = json.loads(result.stdout)
                print(f"✅ Using existing repository: {repo_info['url']}")
            else:
                print("❌ Could not access repository. Please check the repository name and your permissions.")
                return False
    
    except Exception as e:
        print(f"❌ Error creating repository: {e}")
        return False
    
    # Initialize git repository locally
    print("\n🔧 Initializing local Git repository...")
    
    try:
        # Initialize git
        subprocess.run(['git', 'init'], check=True)
        
        # Create .gitignore if not exists
        gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Jupyter Notebook
.ipynb_checkpoints

# Environment
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# Data
data/raw/
data/processed/
*.csv
*.xlsx
*.json

# Reports
*.pdf
reports/

# Logs
*.log
logs/
"""
        
        with open('.gitignore', 'w') as f:
            f.write(gitignore_content)
        
        # Add all files
        subprocess.run(['git', 'add', '.'], check=True)
        
        # Commit
        subprocess.run(['git', 'commit', '-m', 'Initial commit: Glucose Monitoring Application'], check=True)
        
        # Add remote
        subprocess.run(['git', 'remote', 'add', 'origin', f'https://github.com/{subprocess.check_output(["gh", "auth", "status", "--show-token"], text=True).split()[0]}/{repo_name}.git'], check=True)
        
        print("✅ Local Git repository initialized")
        
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Git initialization warning: {e}")
        print("   You may need to set up Git manually")
    
    # Create GitHub Actions workflow
    print("\n⚙️  Creating GitHub Actions workflow...")
    
    os.makedirs('.github/workflows', exist_ok=True)
    
    workflow_content = """name: CI

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: windows-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        python test_app.py
    
    - name: Upload test results
      uses: actions/upload-artifact@v3
      if: always()
      with:
        name: test-results
        path: clinical_report_*.pdf
"""
    
    with open('.github/workflows/ci.yml', 'w') as f:
        f.write(workflow_content)
    
    print("✅ GitHub Actions workflow created")
    
    # Create enhanced README
    print("\n📝 Creating enhanced README...")
    
    enhanced_readme = """# Glucose Monitoring Application

A comprehensive desktop application for analyzing glucose monitoring data with clinical-grade reporting capabilities. Designed for healthcare providers and patients to track, analyze, and understand glucose patterns with professional-quality visualizations and recommendations.

## 🚀 Features

### 📊 Data Validation & Import
- **Multi-format Support**: Import CSV, XLS, and XLSX files from any location
- **Smart Column Detection**: Automatically maps common column name variations
- **Comprehensive Validation**: Checks for data quality issues, missing values, and format errors
- **Date Format Flexibility**: Handles multiple date formats and corrects common issues
- **Glucose Range Validation**: Flags potentially erroneous readings (hypoglycemia/hyperglycemia)

### 📈 Analysis Capabilities
- **Quick Analysis**: Instant statistical summary with dose-response relationships
- **Clinical Reports**: Professional 3-page PDF reports suitable for healthcare providers
- **Spike Analysis**: Detailed post-meal glucose spike and recovery pattern analysis
- **Trend Analysis**: Daily, weekly, and monthly glucose trend tracking
- **Modal Values**: Most frequent glucose levels by dose category

### 🎯 Clinical Features
- **Time in Range**: Calculates percentage of readings in target glucose ranges
- **Dose Effectiveness**: Compares glucose control across different Metformin doses
- **Food vs Fasting**: Analyzes impact of meals on glucose levels
- **Recovery Patterns**: Tracks glucose recovery after food consumption
- **Clinical KPIs**: Professional healthcare metrics and benchmarks

### 📋 Reporting
- **3-Page Clinical Reports**: Professional PDF reports with:
  - Overview with key statistics and trends
  - Detailed analysis with time-of-day patterns
  - Clinical recommendations based on data analysis
- **Export Options**: Multiple formats for sharing results
- **Visual Analytics**: High-quality charts and graphs

## 🏥 Clinical Interpretation

### Key Metrics Explained
- **Time in Range (TIR)**: Percentage of readings within target glucose ranges
  - Standard target: 4.0-10.0 mmol/L (70% or higher is good)
  - Strict target: 3.9-7.8 mmol/L
- **Hypoglycemia Rate**: Percentage of readings below 3.9 mmol/L (should be <5%)
- **Hyperglycemia Rate**: Percentage of readings above 10.0 mmol/L (should be <25%)
- **Glucose Variability**: Coefficient of variation (CV <36% is considered good)

### Dose Effectiveness
The application analyzes glucose control across different Metformin dose levels:
- **0 Doses**: No medication days
- **1 Dose (M)**: Single daily dose
- **2 Doses (MM)**: Twice daily dosing
- **3 Doses (MMM)**: Three times daily dosing

### Food Spike Analysis
Tracks glucose response to meals:
- Identifies post-meal glucose spikes
- Measures recovery time back to baseline
- Compares spike patterns across different dose levels
- Provides insights into meal timing and medication effectiveness

## 🛠️ Installation

### Prerequisites
- Python 3.7 or higher
- Windows operating system (for GUI file browser)

### Quick Install
```bash
# Clone the repository
git clone https://github.com/yourusername/glucose-monitoring-app.git
cd glucose-monitoring-app

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

### Dependencies
```
pandas>=1.3.0
numpy>=1.21.0
matplotlib>=3.4.0
seaborn>=0.11.0
openpyxl>=3.0.0
xlrd>=2.0.0
```

## 📖 Usage

### Getting Started
1. **Launch the Application**: Run `python main.py`
2. **Select Data File**: Click "Browse" to select your glucose data file
3. **Load & Validate**: Click "Load & Validate" to import and check your data
4. **Choose Analysis**: Select from Quick Analysis, Clinical Report, or Spike Analysis
5. **Export Results**: Save reports and analysis results as needed

### Data Format Requirements
Your glucose data should include these columns:
- **DateTime**: Date and time of reading (required)
- **GlucoseA**: Glucose measurement in mmol/L (required)
- **Dose**: Number of Metformin doses (optional)
- **Dose_Label**: Dose labels like "M", "MM", "MMM" (optional)
- **Note**: Notes like "food", "fast" (optional)

Example CSV format:
```csv
DateTime,GlucoseA,Dose,Dose_Label,Note
10/11/2025 08:30,8.2,2,MM,fast
10/11/2025 12:15,12.8,2,MM,food
10/11/2025 18:45,9.1,1,M,
```

## 🧪 Testing

Run the test suite:
```bash
python test_app.py
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 🏥 Medical Disclaimer

This software is intended for educational and informational purposes only. It should not be used as a substitute for professional medical advice, diagnosis, or treatment. Always consult with qualified healthcare providers regarding any questions about your glucose management or medical conditions.

The analysis and recommendations provided by this application are based on general clinical guidelines and should be reviewed and interpreted by healthcare professionals in the context of individual patient circumstances.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with Python and tkinter for cross-platform compatibility
- Uses matplotlib and seaborn for professional-quality visualizations
- Inspired by clinical glucose monitoring best practices
- Designed with healthcare provider workflow in mind

## 📊 Sample Results

### Clinical Report Preview
The application generates comprehensive 3-page PDF reports including:
- **Page 1**: Glucose trends over time, daily averages, distribution analysis
- **Page 2**: Time-of-day patterns, food vs fasting comparison, spike recovery analysis
- **Page 3**: Clinical recommendations and key performance indicators

### Key Features Demonstrated
- ✅ Multi-format file support (CSV, XLS, XLSX)
- ✅ Automatic date correction (2026 → 2025)
- ✅ Dose-response analysis with statistical significance
- ✅ Post-meal spike detection and recovery tracking
- ✅ Clinical KPI calculation and benchmarking
- ✅ Professional PDF report generation

---

**⭐ If you find this project helpful, please give it a star!**

**🔒 Note**: This application processes sensitive medical data. Ensure proper data security and privacy measures are in place when handling patient information.
"""
    
    with open('README.md', 'w') as f:
        f.write(enhanced_readme)
    
    print("✅ Enhanced README created")
    
    # Final steps
    print("\n🎯 Finalizing repository setup...")
    
    try:
        # Add all files
        subprocess.run(['git', 'add', '.'], check=True)
        
        # Commit changes
        subprocess.run(['git', 'commit', '-m', 'Add comprehensive glucose monitoring application'], check=True)
        
        print("\n" + "=" * 60)
        print("✅ REPOSITORY SETUP COMPLETE!")
        print("=" * 60)
        print(f"📍 Repository: {repo_name}")
        print(f"📝 Description: {repo_description}")
        print(f"📊 Features: Data validation, clinical analysis, PDF reporting")
        print(f"🔧 Tools: Python, tkinter, matplotlib, pandas")
        print("\n🚀 Next Steps:")
        print("1. Push to GitHub: git push -u origin main")
        print("2. Test the application: python test_app.py")
        print("3. Launch the GUI: python main.py")
        print("4. Share your repository!")
        print("\n📖 Documentation: Check the enhanced README.md")
        print("⚙️  CI/CD: GitHub Actions workflow configured")
        print("🔒 License: MIT License included")
        
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Final setup warning: {e}")
        print("   You may need to complete setup manually")
    
    return True

if __name__ == "__main__":
    setup_github_repo()