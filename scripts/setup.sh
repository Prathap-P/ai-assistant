#!/bin/bash

# Setup script for AI Vision Agent

echo "=================================="
echo "AI Vision Agent Setup"
echo "=================================="

# Check Python version
echo ""
echo "Checking Python version..."
python3 --version

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo ""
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

# Create necessary directories
echo ""
echo "Creating directories..."
mkdir -p logs
mkdir -p config

# Copy example files
echo ""
echo "Setting up configuration files..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✅ Created .env file (please edit with your settings)"
else
    echo "⚠️  .env already exists, skipping"
fi

if [ ! -f config/whitelist.json ]; then
    cp config/whitelist.json.example config/whitelist.json
    echo "✅ Created config/whitelist.json"
else
    echo "⚠️  config/whitelist.json already exists, skipping"
fi

echo ""
echo "=================================="
echo "Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Edit .env with your LM Studio settings"
echo "2. Activate venv: source venv/bin/activate"
echo "3. Test permissions: python scripts/test_permissions.py"
echo "4. Test LM Studio: python scripts/test_lm_studio.py"
echo "5. Run agent: python -m src.main --mode dry-run"
echo ""
