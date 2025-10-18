#!/bin/bash

# Installation script for Linux/Mac
# Run with: bash install.sh

echo "================================================"
echo "Crypto Order Block Bot - Installation"
echo "================================================"

# Check Python version
echo ""
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed!"
    echo "Please install Python 3.8 or higher from https://www.python.org/"
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Create config from example
if [ ! -f config.yaml ]; then
    echo ""
    echo "Creating config.yaml from example..."
    cp config.example.yaml config.yaml
    echo "✓ Created config.yaml (please customize it!)"
fi

# Generate sample data
echo ""
echo "Generating sample data for demo..."
python generate_sample_data.py

# Run test
echo ""
echo "Running test backtest..."
python orderblock_bot.py

echo ""
echo "================================================"
echo "Installation Complete!"
echo "================================================"
echo ""
echo "Next steps:"
echo "1. Activate virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Customize config.yaml with your settings"
echo ""
echo "3. Run backtest:"
echo "   python orderblock_bot.py"
echo ""
echo "4. Optimize parameters:"
echo "   python intelligent_optimizer.py"
echo ""
echo "5. Read documentation in docs/"
echo ""
echo "For live trading setup, see docs/LIVE_TRADING.md"
echo ""
echo "Happy trading! (Remember: test thoroughly first!)"
echo "================================================"
