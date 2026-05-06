#!/bin/bash
# Setup script for Voting with Artificial Delegates

echo "🗳️ Setting up Voting with Artificial Delegates Application"
echo "=========================================================="
echo ""

# Check Python version
echo "📦 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python $python_version detected"
echo ""

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Run the app
echo "🚀 Launching Streamlit app..."
echo ""
echo "⏳ The app will open in your browser at: http://localhost:8501"
echo "   If it doesn't open automatically, navigate to that URL manually."
echo ""
echo "💡 To stop the app, press Ctrl+C in the terminal"
echo ""

streamlit run app.py
