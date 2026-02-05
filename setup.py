from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="glucose-monitoring-app",
    version="1.0.0",
    author="GlucoseMonitoringApp Team",
    author_email="contact@glucosemonitoringapp.com",
    description="A comprehensive clinical glucose monitoring application with advanced data analysis and visualization",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/GlucoseMonitoringApp",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Healthcare Industry",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Scientific/Engineering :: Medical Science Apps.",
        "Topic :: Scientific/Engineering :: Visualization",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
        "Environment :: X11 Applications",
        "Environment :: Win32 (MS Windows)",
        "Environment :: MacOS X",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=3.0.0",
            "black>=22.0.0",
            "flake8>=4.0.0",
            "sphinx>=4.0.0",
            "sphinx-rtd-theme>=1.0.0",
            "pyinstaller>=5.0.0",
        ],
        "security": [
            "safety>=2.0.0",
            "bandit>=1.7.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "glucose-monitor=src.clinically_enhanced_gui:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.md", "*.txt", "*.yml", "*.yaml"],
        "src": ["*.py"],
    },
    keywords="glucose monitoring diabetes healthcare data-analysis visualization tkinter",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/GlucoseMonitoringApp/issues",
        "Source": "https://github.com/yourusername/GlucoseMonitoringApp",
        "Documentation": "https://github.com/yourusername/GlucoseMonitoringApp/wiki",
    },
)