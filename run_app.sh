#!/bin/bash

# Fraud Detection App - Local Runner
# This script runs the Streamlit app locally for testing

echo "=========================================="
echo "  Fraud Detection App - Local Runner"
echo "=========================================="
echo ""

# Check if model exists
if [ ! -d "models" ] || [ -z "$(ls -A models)" ]; then
    echo "❌ Error: No trained model found!"
    echo ""
    echo "Please train a model first:"
    echo "  python3 fraud_detection_model.py"
    echo ""
    exit 1
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found!"
    echo ""
    echo "Please create .env file with your Databricks credentials:"
    echo "  cp .env.example .env"
    echo "  # Then edit .env with your credentials"
    echo ""
    exit 1
fi

# Check if Streamlit is installed
if ! command -v streamlit &> /dev/null; then
    echo "📦 Streamlit not found. Installing..."
    pip3 install streamlit plotly
    echo ""
fi

echo "✅ Pre-checks passed!"
echo ""
echo "🚀 Starting Fraud Detection App..."
echo ""
echo "The app will open in your browser at: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the app"
echo ""
echo "=========================================="
echo ""

# Run Streamlit app
streamlit run app.py --server.port=8501 --server.address=localhost
