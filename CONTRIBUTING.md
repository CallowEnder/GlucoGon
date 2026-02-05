# Contributing to GlucoseMonitoringApp 🩸

Thank you for your interest in contributing to GlucoseMonitoringApp! This document provides guidelines and information for contributors.

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- Git
- Basic knowledge of data analysis and visualization

### Development Setup

1. **Fork the repository**
   ```bash
   # Click the "Fork" button on GitHub, then clone your fork
   git clone https://github.com/your-username/GlucoseMonitoringApp.git
   cd GlucoseMonitoringApp
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements.txt[dev]  # Development dependencies
   ```

4. **Run tests to ensure everything works**
   ```bash
   pytest tests/ -v
   ```

## 📝 Development Workflow

### 1. Create a Feature Branch
```bash
git checkout -b feature/your-feature-name
```

### 2. Make Your Changes
- Write clean, readable code
- Add appropriate comments and docstrings
- Follow PEP 8 style guidelines
- Add unit tests for new functionality

### 3. Test Your Changes
```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Check code style
flake8 src/
black --check src/

# Format code
black src/
```

### 4. Commit Your Changes
```bash
git add .
git commit -m "feat: add your feature description"
```

### 5. Push and Create Pull Request
```bash
git push origin feature/your-feature-name
```
Then create a pull request on GitHub.

## 🏗️ Code Style Guidelines

### Python Code Style
- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- Use meaningful variable and function names
- Add docstrings to all functions and classes
- Keep functions focused and small
- Use type hints where appropriate

### Example Function Structure
```python
def analyze_glucose_data(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Analyze glucose data for patterns and anomalies.
    
    Args:
        df: DataFrame containing glucose data with DateTime and GlucoseA columns
        
    Returns:
        Dictionary containing analysis results with statistics and patterns
        
    Raises:
        ValueError: If required columns are missing
        
    Example:
        >>> result = analyze_glucose_data(df)
        >>> print(result['average_glucose'])
    """
    # Implementation here
    pass
```

### Naming Conventions
- **Classes**: `PascalCase` (e.g., `GlucoseAnalyzer`)
- **Functions/Variables**: `snake_case` (e.g., `calculate_average`)
- **Constants**: `UPPER_CASE` (e.g., `MAX_GLUCOSE_VALUE`)

## 🧪 Testing Guidelines

### Writing Tests
- Write unit tests for all new functionality
- Use descriptive test names
- Test edge cases and error conditions
- Aim for >80% code coverage

### Test Structure
```python
def test_analyze_glucose_data_valid_input():
    """Test glucose analysis with valid input data."""
    # Arrange
    test_data = create_test_data()
    
    # Act
    result = analyze_glucose_data(test_data)
    
    # Assert
    assert 'average_glucose' in result
    assert result['average_glucose'] > 0
```

### Running Tests
```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_proactive_analyzer.py -v

# Run with coverage report
pytest tests/ --cov=src --cov-report=html
```

## 🎯 Areas for Contribution

### High Priority
- **New Graph Types**: Add additional visualization options
- **Data Export**: Enhanced export formats (PDF, Excel, etc.)
- **Performance Optimization**: Speed up analysis for large datasets
- **Error Handling**: Improve user feedback for edge cases

### Medium Priority
- **Documentation**: Improve code documentation and tutorials
- **Testing**: Increase test coverage
- **UI/UX**: Enhance user interface and experience
- **Internationalization**: Support for multiple languages

### Low Priority
- **Advanced Analytics**: Statistical analysis features
- **Data Import**: Support for additional file formats
- **Cloud Integration**: Sync with cloud storage services
- **Mobile App**: Companion mobile application

## 🐛 Bug Reports

When reporting bugs, please include:

1. **System Information**
   - Operating system and version
   - Python version
   - Application version

2. **Reproduction Steps**
   - Clear steps to reproduce the issue
   - Expected vs actual behavior

3. **Data Files**
   - Sample CSV file that causes the issue (anonymized)
   - Description of data format

4. **Error Messages**
   - Full error traceback
   - Screenshots if applicable

## 🚀 Release Process

1. **Version Numbering**: Follow [Semantic Versioning](https://semver.org/)
   - MAJOR.MINOR.PATCH (e.g., 1.2.3)
   - MAJOR: Breaking changes
   - MINOR: New features (backward compatible)
   - PATCH: Bug fixes

2. **Release Checklist**
   - [ ] All tests pass
   - [ ] Code coverage >80%
   - [ ] Documentation updated
   - [ ] CHANGELOG.md updated
   - [ ] Version bumped in setup.py
   - [ ] GitHub release created

## 📋 Pull Request Template

When creating a pull request, please include:

### Title Format
```
type: brief description

Examples:
- feat: add spike recovery analysis
- fix: resolve datetime parsing issue
- docs: update installation instructions
- test: add unit tests for validator
```

### Description Template
```markdown
## Summary
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Performance improvement
- [ ] Code refactoring

## Testing
- [ ] Unit tests added/updated
- [ ] Manual testing completed
- [ ] All existing tests pass

## Screenshots (if applicable)
Add screenshots showing the changes

## Related Issues
Closes #issue-number

## Additional Notes
Any additional information or context
```

## 🏷️ Commit Message Guidelines

Use conventional commits format:
```
type(scope): description

[optional body]

[optional footer]
```

### Types
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

### Examples
```bash
feat: add proactive CSV analysis
fix: resolve datetime parsing for date-only formats
docs: update README with new features
test: add unit tests for graph generation
```

## 📞 Getting Help

- **GitHub Issues**: For bug reports and feature requests
- **Discussions**: For questions and general discussion
- **Email**: contact@glucosemonitoringapp.com

## 🙏 Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes
- Project documentation

Thank you for contributing to GlucoseMonitoringApp! 🩸