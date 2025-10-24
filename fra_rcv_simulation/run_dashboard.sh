#!/bin/bash
################################################################################
# Launch Script for RCV Simulation Dashboard
################################################################################

echo "=========================================="
echo "Starting RCV Simulation Dashboard"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if streamlit is installed
if ! python -c "import streamlit" 2>/dev/null; then
    echo "📦 Installing Streamlit and dependencies..."
    pip install streamlit plotly
fi

# Check if data exists
if [ ! -f "outputs/rcv_results/district_summary.csv" ]; then
    echo ""
    echo "⚠️  WARNING: Simulation results not found!"
    echo "Please run the simulation first:"
    echo "  python scripts/rcv_simulation.py"
    echo ""
    read -p "Press Enter to continue anyway or Ctrl+C to cancel..."
fi

# Launch Streamlit app
echo ""
echo "🚀 Launching dashboard..."
echo "Dashboard will open in your browser automatically"
echo ""
echo "Press Ctrl+C to stop the server"
echo "=========================================="
echo ""

streamlit run streamlit_app.py

