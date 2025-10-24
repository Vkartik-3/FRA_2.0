# RCV Simulation Dashboard - User Guide

## 📊 Overview

This interactive Streamlit dashboard provides comprehensive visualization and analysis of Ranked-Choice Voting (RCV) simulation results for North Carolina congressional elections under the **Fair Representation Act of 2025**.

## 🚀 Quick Start

### Prerequisites

1. **Run the simulation first** (if you haven't already):
   ```bash
   python scripts/rcv_simulation.py
   ```

2. **Install additional dependencies**:
   ```bash
   source venv/bin/activate
   pip install streamlit plotly
   ```

### Launch the Dashboard

**Option 1: Using the launch script** (Recommended)
```bash
chmod +x run_dashboard.sh
./run_dashboard.sh
```

**Option 2: Direct launch**
```bash
source venv/bin/activate
streamlit run streamlit_app.py
```

The dashboard will automatically open in your default web browser at `http://localhost:8501`

## 📱 Dashboard Features

### 1. 📊 Dashboard (Home)
**What it shows:**
- Statewide overview metrics
- Total districts, seats, and party representation
- Proportionality index and fairness indicators
- Vote share vs seat share comparisons
- Quick district summary table

**Key Metrics:**
- **Proportionality Index**: Measures deviation between vote share and seat share (lower is better)
  - 0-10%: Excellent ✅
  - 10-20%: Good ⚠️
  - 20%+: Needs Improvement ❌
- **Minority Rep Ratio**: Ratio of minority representation to population (1.0 = perfect parity)
- **Wasted Vote Rate**: Percentage of votes that didn't contribute to electing a candidate
- **Transfer Effectiveness**: How well voters' backup preferences were utilized

### 2. 🏛️ District Analysis
**What it shows:**
- Detailed breakdown for each individual district
- District-specific metrics and election results
- Comparison with other districts
- Winner patterns (Democratic/Republican majorities)

**Features:**
- Select any district from dropdown
- View complete metrics table
- See seat allocation results
- Compare proportionality across districts

### 3. 🔄 Vote Transfer Dynamics
**What it shows:**
- Interactive visualization of vote transfers across elimination rounds
- Round-by-round candidate vote counts
- How votes flowed as candidates were eliminated or elected
- Droop quota threshold line

**Features:**
- Select district to analyze
- Scrub through individual rounds with slider
- See which candidate was eliminated/elected each round
- Track vote movements graphically
- Download round-by-round CSV data

**Understanding the Chart:**
- **Solid lines with stars**: Elected candidates
- **Dashed lines**: Eliminated candidates
- **Red dashed line**: Droop quota threshold for election
- Points show vote counts at each round

### 4. ⚖️ Proportionality & Fairness
**What it shows:**
- Scatter plot comparing vote percentage to seat percentage
- Vote-seat gaps by party and district
- Distribution of proportionality indices
- Fairness metrics across the state

**Features:**
- Perfect proportionality reference line
- Color-coded party data points
- District-by-district gap analysis
- Histogram of proportionality scores

**Interpretation:**
- Points on the diagonal line = perfect proportionality
- Distance from line = degree of over/under-representation
- Green bars = over-representation
- Red bars = under-representation

### 5. 👥 Minority Representation
**What it shows:**
- Comparison of minority voting-age population (VAP) to minority winners
- Representation ratios by district
- Demographic composition analysis

**Features:**
- Statewide minority representation metrics
- District-by-district breakdown
- Color-coded ratios (green = good, orange = moderate, red = needs improvement)
- Parity threshold indicators

**Understanding Ratios:**
- **Ratio = 1.0**: Perfect proportional representation
- **Ratio > 1.0**: Minority communities over-represented
- **Ratio < 1.0**: Under-representation

### 6. 🗺️ Geographic View
**What it shows:**
- Interactive map of North Carolina districts
- Choropleth visualization colored by proportionality
- Seat distribution by geography
- Demographic distribution by district

**Features:**
- Hover over districts for detailed info
- Pan and zoom map
- Filter by different metrics
- Compare geographic patterns

**Note:** Geographic visualization requires processed geographic data file.

### 7. 📋 Detailed Data
**What it shows:**
- Raw data tables with all computed metrics
- Complete district summary spreadsheet
- Statewide aggregate statistics
- Round-by-round tabulation data

**Features:**
- Sortable, searchable tables
- Download buttons for CSV exports
- Three tabs:
  - District Summary: All district-level metrics
  - Statewide Summary: Aggregate statistics
  - Round-by-Round Data: Complete tabulation logs

## 📈 Key Metrics Explained

### Proportionality Index
Measures how closely seat allocation matches vote shares:
```
Proportionality Index = (|DEM_vote% - DEM_seat%| + |GOP_vote% - GOP_seat%|) / 2
```

### Minority Representation Ratio
Compares minority elected officials to population:
```
Minority Rep Ratio = (Minority_seats / Total_seats) / (Minority_VAP / Total_VAP)
```

### Wasted Vote Rate
Percentage of votes that didn't help elect anyone:
```
Wasted Vote Rate = (Votes_for_eliminated_candidates / Total_votes) × 100
```

### Droop Quota
Minimum votes needed to guarantee election in STV:
```
Droop Quota = floor(Total_votes / (Seats + 1)) + 1
```

## 🎨 Visualization Color Coding

**Political Parties:**
- 🔵 **Democratic**: Blue (#4472C4)
- 🔴 **Republican**: Red (#C5504E)
- 🟡 **Libertarian**: Yellow (#FFD966)
- 🟢 **Green**: Green (#70AD47)

**Performance Indicators:**
- 🟢 **Green**: Excellent/Good performance
- 🟠 **Orange**: Moderate/Needs attention
- 🔴 **Red**: Poor/Below threshold

## 💾 Data Files Used

The dashboard reads the following files from `outputs/rcv_results/`:

1. **district_summary.csv**: Complete metrics for all 14 districts
2. **statewide_summary.csv**: Aggregate statewide statistics
3. **district_N_rounds.csv**: Round-by-round tabulation for district N
4. **district_N_transfers.png**: Visualization of vote transfers (optional)

Optional geographic data: `data/nc_precincts_processed.geojson`

## 🔧 Troubleshooting

### Dashboard won't start
```bash
# Ensure you're in the correct directory
cd fra_rcv_simulation

# Activate virtual environment
source venv/bin/activate

# Install/upgrade streamlit
pip install --upgrade streamlit plotly
```

### "Data not found" error
Run the simulation first to generate results:
```bash
python scripts/rcv_simulation.py
```

### Map not showing
The geographic visualization requires the preprocessed geojson file. If not available:
```bash
python scripts/preprocess_nc_data.py
```

### Port already in use
If port 8501 is busy, specify a different port:
```bash
streamlit run streamlit_app.py --server.port 8502
```

### Browser doesn't open automatically
Manually navigate to: `http://localhost:8501`

## 📊 Export & Sharing

### Export Data
Use the download buttons in the "Detailed Data" page to export:
- District summary CSV
- Statewide summary CSV  
- Round-by-round logs CSV

### Share Results
Screenshots can be taken directly from the browser, or use the Streamlit share button (top-right) to create a shareable link.

### Print Reports
Use your browser's print function (Ctrl/Cmd + P) to print individual pages or save as PDF.

## 🎯 Use Cases

### For Researchers
- Analyze proportionality metrics across districts
- Export raw data for statistical analysis
- Compare vote transfer patterns
- Study demographic representation

### For Policy Makers
- Evaluate fairness of RCV implementation
- Assess minority representation outcomes
- Identify districts needing attention
- Generate reports for stakeholders

### For Educators
- Demonstrate how RCV/STV works
- Show real-world vote transfer dynamics
- Teach about proportional representation
- Visualize electoral fairness concepts

### For Advocates
- Present evidence for electoral reform
- Show proportionality improvements
- Highlight minority representation gains
- Compare to traditional FPTP systems

## 🔄 Updating Results

To regenerate results with different parameters:

1. Edit `CONFIG` in `scripts/rcv_simulation.py`
2. Run simulation: `python scripts/rcv_simulation.py`
3. Refresh dashboard (no restart needed - Streamlit auto-detects changes)

## 💡 Tips & Tricks

1. **Use filters**: Most charts support clicking/selecting to filter data
2. **Hover for details**: Hover over any chart element for detailed information
3. **Zoom**: Click and drag on charts to zoom into specific areas
4. **Compare districts**: Open multiple browser tabs to compare districts side-by-side
5. **Dark mode**: Use the Streamlit menu (top-right) to toggle dark mode
6. **Responsive**: Works on desktop, tablet, and mobile devices

## 📞 Support

For issues or questions:
- Check simulation logs in `outputs/simulation_log.txt`
- Review the main README.md in project root
- Verify all dependencies are installed: `pip list`

## 📜 License & Citation

This dashboard visualizes results from simulations implementing the Fair Representation Act of 2025. When using this tool for research or publication, please cite:

```
Fair Representation Act RCV Simulation Dashboard
North Carolina Congressional Elections Analysis
Based on 2020 Census Data
```

## 🎓 Learning Resources

To understand the underlying algorithms:
- **Instant-Runoff Voting (IRV)**: Single-winner RCV method
- **Single Transferable Vote (STV)**: Multi-winner proportional method  
- **Droop Quota**: Threshold for election in STV
- **Proportionality Index**: Gallagher's least squares index

---

**Built with:** Streamlit, Plotly, Pandas, GeoPandas
**Data Source:** North Carolina 2020 Census & Election Results
**Implementation:** Fair Representation Act of 2025, Title I

