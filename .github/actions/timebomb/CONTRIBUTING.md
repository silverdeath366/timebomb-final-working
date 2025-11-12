# Contributing to Timebomb 💣

Thank you for your interest in contributing to Timebomb! This document provides guidelines and instructions for contributing.

## 🎯 Ways to Contribute

- **Bug Reports**: Found a bug? Open an issue with details
- **Feature Requests**: Have an idea? We'd love to hear it
- **Code Contributions**: Submit pull requests for fixes or features
- **Documentation**: Improve docs, add examples, fix typos
- **Testing**: Add test cases, improve coverage
- **Community Support**: Help others in discussions and issues

## 🚀 Getting Started

### 1. Fork and Clone

```bash
# Fork the repository on GitHub
# Then clone your fork
git clone https://github.com/YOUR_USERNAME/timebomb.git
cd timebomb

# Add upstream remote
git remote add upstream https://github.com/timebomb/timebomb.git
```

### 2. Set Up Development Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development tools
pip install black flake8 pytest pytest-cov pytest-mock
```

### 3. Create a Branch

```bash
# Update your fork
git checkout main
git pull upstream main

# Create feature branch
git checkout -b feature/your-feature-name
# or
git checkout -b fix/issue-number-description
```

## 💻 Development Workflow

### Code Style

We use **Black** for code formatting and **Flake8** for linting.

```bash
# Format code
black .

# Check linting
flake8 rollback_generator/ main.py tests/

# Or run both
black . && flake8
```

### Testing

All contributions must include tests. We aim for >80% code coverage.

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=rollback_generator --cov-report=html

# Run specific test file
pytest tests/test_diff_parser.py -v

# Run tests matching pattern
pytest -k "test_terraform" -v
```

### Writing Tests

```python
# tests/test_your_feature.py
import pytest
from unittest.mock import Mock, patch

class TestYourFeature:
    """Test cases for your feature."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.instance = YourClass()
    
    def test_feature_behavior(self):
        """Test that feature behaves correctly."""
        result = self.instance.method()
        assert result == expected_value
    
    @patch('module.external_dependency')
    def test_with_mock(self, mock_dep):
        """Test with mocked dependencies."""
        mock_dep.return_value = "mocked"
        result = self.instance.method_using_dep()
        assert result is not None
```

### Type Hints

Use type hints for all function signatures:

```python
from typing import List, Dict, Optional

def parse_files(files: List[str], config: Dict[str, str]) -> Optional[ParsedDiff]:
    """
    Parse infrastructure files.
    
    Args:
        files: List of file paths
        config: Configuration dictionary
        
    Returns:
        ParsedDiff object or None if parsing fails
    """
    pass
```

### Docstrings

Use Google-style docstrings:

```python
def complex_function(param1: str, param2: int = 10) -> Dict[str, Any]:
    """
    Brief description of what the function does.
    
    Longer description if needed. Can span multiple lines and include
    examples or additional context.
    
    Args:
        param1: Description of param1
        param2: Description of param2, defaults to 10
        
    Returns:
        Dictionary containing results with keys:
        - 'status': Status code
        - 'data': Result data
        
    Raises:
        ValueError: If param1 is empty
        RuntimeError: If operation fails
        
    Example:
        >>> result = complex_function("test", 20)
        >>> print(result['status'])
        200
    """
    pass
```

## 📝 Commit Guidelines

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, no logic change)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**

```
feat(terraform): add support for state file analysis

Implement parsing of Terraform state files to better detect
resource changes and generate more accurate rollback plans.

Closes #123
```

```
fix(github): handle rate limiting gracefully

Add retry logic with exponential backoff when GitHub API
rate limits are hit.

Fixes #456
```

```
docs(readme): update installation instructions

Add section about using Timebomb with GitHub Enterprise.
```

## 🔍 Pull Request Process

### Before Submitting

- ✅ Code is formatted with Black
- ✅ Linting passes (Flake8)
- ✅ All tests pass
- ✅ New features have tests
- ✅ Documentation is updated
- ✅ Commit messages follow guidelines
- ✅ Branch is up to date with main

### PR Checklist

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Added new tests
- [ ] All tests pass
- [ ] Manual testing performed

## Checklist
- [ ] Code follows project style
- [ ] Self-review completed
- [ ] Comments added for complex code
- [ ] Documentation updated
- [ ] No new warnings generated
```

### Submitting PR

```bash
# Ensure your branch is up to date
git fetch upstream
git rebase upstream/main

# Run final checks
black . && flake8 && pytest

# Push to your fork
git push origin feature/your-feature-name

# Open PR on GitHub
```

### Review Process

1. Automated checks run (CI/CD)
2. Code review by maintainers
3. Address feedback
4. Approval and merge

## 🐛 Bug Reports

### Good Bug Report Includes:

```markdown
**Description**
Clear description of the bug

**Steps to Reproduce**
1. Step one
2. Step two
3. Step three

**Expected Behavior**
What should happen

**Actual Behavior**
What actually happens

**Environment**
- OS: [e.g. Ubuntu 22.04]
- Python version: [e.g. 3.11.0]
- Timebomb version: [e.g. 1.0.0]
- GitHub Actions runner: [e.g. ubuntu-latest]

**Logs/Screenshots**
Relevant logs or screenshots

**Additional Context**
Any other relevant information
```

## 💡 Feature Requests

### Good Feature Request Includes:

```markdown
**Problem Statement**
What problem does this solve?

**Proposed Solution**
How should it work?

**Alternatives Considered**
What other approaches did you consider?

**Use Cases**
Who would benefit and how?

**Examples**
Code examples or mockups if applicable
```

## 🎨 Code Structure

### Adding a New Infrastructure Type

To add support for a new infrastructure type (e.g., CloudFormation):

1. **Create rollback generator:**
```python
# rollback_generator/cloudformation_rollback.py
class CloudFormationRollbackGenerator:
    def generate_rollback_plan(self, ...):
        pass
```

2. **Update diff parser:**
```python
# rollback_generator/diff_parser.py
class InfraType(Enum):
    # ... existing types ...
    CLOUDFORMATION = "cloudformation"

CLOUDFORMATION_PATTERNS = [r"\.yaml$", r"\.json$"]  # Add patterns
```

3. **Add tests:**
```python
# tests/test_cloudformation_rollback.py
class TestCloudFormationRollbackGenerator:
    def test_generate_plan(self):
        pass
```

4. **Update main orchestrator:**
```python
# main.py
if self.cloudformation_enabled and parsed_diff.has_cloudformation_changes:
    cf_plan = self.cloudformation_generator.generate_rollback_plan(...)
```

5. **Update documentation:**
- README.md
- SETUP.md
- Add examples

## 📚 Documentation

- **README.md**: User-facing documentation
- **SETUP.md**: Installation and configuration
- **CONTRIBUTING.md**: This file
- **Code comments**: For complex logic
- **Docstrings**: For all public functions
- **Examples**: In `examples/` directory

## 🔒 Security

### Reporting Security Issues

**DO NOT** open public issues for security vulnerabilities.

Instead, email: security@timebomb.dev

Include:
- Description of vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

### Security Best Practices

- Never commit secrets or credentials
- Use GitHub Secrets for sensitive data
- Validate all user inputs
- Follow principle of least privilege
- Keep dependencies updated

## 📜 License

By contributing, you agree that your contributions will be licensed under the MIT License.

## 🤝 Code of Conduct

### Our Pledge

We pledge to make participation in our project a harassment-free experience for everyone.

### Our Standards

**Positive behavior:**
- Using welcoming and inclusive language
- Being respectful of differing viewpoints
- Gracefully accepting constructive criticism
- Focusing on what is best for the community

**Unacceptable behavior:**
- Trolling, insulting/derogatory comments
- Public or private harassment
- Publishing others' private information
- Other unprofessional conduct

### Enforcement

Violations may result in temporary or permanent ban from the project.

Report violations to: conduct@timebomb.dev

## ❓ Questions?

- **GitHub Discussions**: For general questions
- **GitHub Issues**: For bug reports and feature requests
- **Email**: dev@timebomb.dev

## 🎉 Recognition

Contributors are recognized in:
- README.md contributors section
- Release notes for significant contributions
- Project website (coming soon)

Thank you for contributing to Timebomb! 🚀

