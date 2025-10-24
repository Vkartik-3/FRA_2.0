#!/bin/bash
################################################################################
# Fair Representation Act - RCV Simulation Runner
# Quick-start script for running RCV simulations
################################################################################

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}FRA RCV SIMULATION SYSTEM${NC}"
echo -e "${BLUE}========================================${NC}"

# Check if virtual environment exists
if [ ! -d "../venv" ]; then
    echo -e "${YELLOW}Virtual environment not found. Creating...${NC}"
    python3 -m venv ../venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source ../venv/bin/activate

# Check if requirements are installed
echo -e "${YELLOW}Checking dependencies...${NC}"
if ! python -c "import pandas" 2>/dev/null; then
    echo -e "${YELLOW}Installing dependencies...${NC}"
    pip install -r ../requirements.txt
    echo -e "${GREEN}✓ Dependencies installed${NC}"
else
    echo -e "${GREEN}✓ Dependencies already installed${NC}"
fi

# Create output directory if needed
mkdir -p ../outputs/rcv_results

# Run simulation
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Starting RCV Simulation...${NC}"
echo -e "${BLUE}========================================${NC}"

python rcv_simulation.py

# Check exit status
if [ $? -eq 0 ]; then
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}✓ Simulation completed successfully!${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo -e "${YELLOW}Outputs saved to:${NC} ../outputs/rcv_results/"
    echo ""
    echo -e "${YELLOW}View the report:${NC}"
    echo "  cat ../outputs/rcv_results/REPORT.md"
    echo ""
    echo -e "${YELLOW}View summary metrics:${NC}"
    echo "  cat ../outputs/rcv_results/statewide_summary.csv"
else
    echo -e "${RED}========================================${NC}"
    echo -e "${RED}✗ Simulation failed${NC}"
    echo -e "${RED}========================================${NC}"
    exit 1
fi
