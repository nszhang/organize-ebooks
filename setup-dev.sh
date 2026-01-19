#!/bin/bash
# Development Environment Setup Script for Book Organizer

set -e

echo "=== Book Organizer - Development Environment Setup ==="
echo ""

# Check if conda is installed
if ! command -v conda &> /dev/null; then
    echo "❌ Conda is not installed. Please install Miniconda or Anaconda first."
    echo "   Download from: https://docs.conda.io/en/latest/miniconda.html"
    exit 1
fi

echo "✓ Conda found: $(conda --version)"
echo ""

# Check if environment exists
if conda env list | grep -q "^organize-books "; then
    echo "✓ Conda environment 'organize-books' already exists"
else
    echo "→ Creating conda environment 'organize-books' with Python 3.11..."
    conda create -n organize-books python=3.11 -y
    echo "✓ Conda environment created"
fi

echo ""
echo "→ Activating conda environment..."
eval "$(conda shell.bash hook)"
conda activate organize-books
echo "✓ Environment activated"
echo ""

# Install Python dependencies
echo "→ Installing Python dependencies..."
pip install -q -r requirements.txt
echo "✓ Python dependencies installed"
echo ""

# Install Node dependencies
echo "→ Installing Node.js dependencies..."
if [ -f "package.json" ]; then
    npm install
    echo "✓ Node dependencies installed"
else
    echo "⚠ No package.json found in project root"
fi

echo ""
echo "=== Setup Complete! ==="
echo ""
echo "To start development:"
echo ""
echo "  # Activate the conda environment"
echo "  conda activate organize-books"
echo ""
echo "  # Start the application (frontend + backend)"
echo "  npm run dev"
echo ""
echo "Or use the start script:"
echo "  ./start.sh"
echo ""
echo "IMPORTANT: Always use the 'organize-books' conda environment for this project!"
