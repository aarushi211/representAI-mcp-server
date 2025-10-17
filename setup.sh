#!/bin/bash

# ElevenLabs MCP Server Setup Script
# This script helps set up the development environment

set -e

echo "🚀 ElevenLabs MCP Server Setup"
echo "=============================="

# Check if Python 3.11+ is installed
echo "🔍 Checking Python version..."
python_version=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
required_version="3.11"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" = "$required_version" ]; then
    echo "✅ Python $python_version is installed"
else
    echo "❌ Python 3.11+ is required. Current version: $python_version"
    echo "Please install Python 3.11 or later"
    exit 1
fi

# Check if pip is installed
if command -v pip3 &> /dev/null; then
    echo "✅ pip3 is installed"
else
    echo "❌ pip3 is not installed. Please install pip3"
    exit 1
fi

# Create virtual environment
echo "🔍 Setting up virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔍 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "🔍 Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "🔍 Installing dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "🔍 Creating .env file..."
    cp env.example .env
    echo "✅ .env file created from template"
    echo "⚠️  Please edit .env file with your actual API keys and credentials"
else
    echo "✅ .env file already exists"
fi

# Create logs directory
mkdir -p logs

# Run setup test
echo "🔍 Running setup test..."
python test_setup.py

echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your actual API keys and Firebase credentials"
echo "2. Run the server: uvicorn main:app --reload --host 0.0.0.0 --port 8000"
echo "3. Test the endpoints:"
echo "   - Health check: curl http://localhost:8000/health"
echo "   - Webhook: curl -X POST http://localhost:8000/webhook/elevenlabs -H 'Content-Type: application/json' -d '{\"test\": \"data\"}'"
echo "   - Report: curl http://localhost:8000/report"
echo ""
echo "📚 Documentation: See README.md for detailed information"
