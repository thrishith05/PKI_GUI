#!/bin/bash

# Mini PKI System - Setup Script
# This script will install dependencies and prepare the environment

echo "=========================================="
echo "  Mini PKI System - Setup Script"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✓ Found: $PYTHON_VERSION"
else
    echo "✗ Error: Python 3 is not installed"
    echo "  Please install Python 3.6 or higher"
    exit 1
fi

# Check pip
echo ""
echo "Checking pip installation..."
if command -v pip3 &> /dev/null; then
    echo "✓ pip3 is installed"
else
    echo "✗ Error: pip3 is not installed"
    echo "  Please install pip3"
    exit 1
fi

# Install dependencies
echo ""
echo "Installing dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed successfully"
else
    echo "✗ Error installing dependencies"
    exit 1
fi

# Check tkinter
echo ""
echo "Checking tkinter (GUI library)..."
python3 -c "import tkinter" 2>/dev/null

if [ $? -eq 0 ]; then
    echo "✓ tkinter is available"
else
    echo "✗ Warning: tkinter might not be installed"
    echo "  On Ubuntu/Debian: sudo apt-get install python3-tk"
    echo "  On macOS: tkinter should be included with Python"
fi

# Create directories
echo ""
echo "Creating required directories..."
mkdir -p ca server

echo "✓ Directories created"

echo ""
echo "=========================================="
echo "  Setup Complete!"
echo "=========================================="
echo ""
echo "To run the application:"
echo "  python3 main.py"
echo ""
echo "For a quick guide, see QUICKSTART.md"
echo "For detailed information, see README.md"
echo ""

