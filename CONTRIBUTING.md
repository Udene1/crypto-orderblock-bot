# Contributing to Crypto Order Block Bot

First off, thank you for considering contributing! This is a community project and we welcome improvements.

## Code of Conduct

- Be respectful and constructive
- Focus on what is best for the community
- Show empathy towards other community members

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check existing issues. When creating a bug report, include:

- **Clear title** - Describe the issue briefly
- **Steps to reproduce** - Detailed steps to recreate the bug
- **Expected behavior** - What you expected to happen
- **Actual behavior** - What actually happened
- **Environment** - OS, Python version, package versions
- **Screenshots** - If applicable
- **Log files** - Any relevant error messages

### Suggesting Features

Feature suggestions are welcome! Please:

- Check if the feature already exists or is planned
- Provide clear use case and benefits
- Consider if it fits the project scope
- Be open to discussion and feedback

### Pull Requests

1. **Fork the repo** and create your branch from `main`
2. **Make your changes** with clear, focused commits
3. **Add tests** if applicable
4. **Update documentation** if needed
5. **Follow code style** (use `black` for formatting)
6. **Submit PR** with clear description

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/crypto-orderblock-bot.git
cd crypto-orderblock-bot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run tests
pytest tests/

# Format code
black *.py

# Check linting
flake8 *.py
```

## Coding Standards

- **Python Style**: Follow PEP 8
- **Formatting**: Use `black` with default settings
- **Documentation**: Add docstrings for all functions/classes
- **Type Hints**: Use type annotations where appropriate
- **Comments**: Explain why, not what

### Example:

```python
def calculate_rsi(prices: pd.Series, period: int = 14) -> pd.Series:
    """
    Calculate RSI (Relative Strength Index) indicator.
    
    Args:
        prices: Series of closing prices
        period: RSI period (default: 14)
        
    Returns:
        Series of RSI values (0-100)
        
    Example:
        >>> rsi = calculate_rsi(df['Close'], period=14)
    """
    delta = prices.diff()
    gain = delta.where(delta > 0, 0).rolling(period).mean()
    loss = -delta.where(delta < 0, 0).rolling(period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))
```

## Testing

- Write tests for new features
- Ensure all tests pass before submitting PR
- Aim for >80% code coverage
- Test on multiple platforms if possible

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test
pytest tests/test_orderblock.py
```

## Documentation

Update documentation for:

- New features or changes to existing features
- New configuration options
- API changes
- Breaking changes

## Commit Messages

Use clear, descriptive commit messages:

```
Good:
- "Add market regime detection feature"
- "Fix RSI calculation for edge cases"
- "Update README with installation instructions"

Bad:
- "Fixed bug"
- "Update"
- "asdfasdf"
```

## Review Process

1. Maintainer will review your PR
2. May request changes or clarifications
3. Once approved, PR will be merged
4. Your contribution will be acknowledged in CHANGELOG

## Areas Where Help Is Needed

- **Testing**: More comprehensive test coverage
- **Documentation**: Video tutorials, examples
- **Features**: See "Planned Features" in CHANGELOG
- **Bug Fixes**: Check GitHub issues
- **Performance**: Optimization opportunities
- **Exchange Support**: More exchange integrations

## Questions?

Open an issue or start a discussion on GitHub!

Thank you for contributing! 🎉
