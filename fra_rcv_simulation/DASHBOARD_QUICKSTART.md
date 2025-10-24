# 🚀 Dashboard Quick Start Guide

## Get Started in 3 Steps

### Step 1: Verify Results Exist
Check that simulation results are available:
```bash
ls outputs/rcv_results/
```

You should see files like:
- `district_summary.csv`
- `statewide_summary.csv`
- `district_1_rounds.csv`, `district_2_rounds.csv`, etc.

**If files are missing**, run the simulation first:
```bash
python scripts/rcv_simulation.py
```

### Step 2: Launch Dashboard
```bash
./run_dashboard.sh
```

**OR** manually:
```bash
source venv/bin/activate
streamlit run streamlit_app.py
```

### Step 3: Explore!
The dashboard will open automatically in your browser at `http://localhost:8501`

---

## 📱 Dashboard Pages Overview

### 1️⃣ Dashboard (Home) - `📊 Dashboard`
**Start here!** See statewide overview:
- Total seats by party
- Proportionality metrics
- Quick district summary

### 2️⃣ District Analysis - `🏛️ District Analysis`
**Deep dive into specific districts:**
- Select any district from dropdown
- View complete metrics
- Compare with other districts

### 3️⃣ Vote Transfer Dynamics - `🔄 Vote Transfer Dynamics`
**See how votes moved between rounds:**
- Interactive timeline chart
- Scrub through each round
- Understand STV tabulation process

### 4️⃣ Proportionality & Fairness - `⚖️ Proportionality & Fairness`
**Evaluate electoral fairness:**
- Vote share vs seat share
- Proportionality indices
- Party-by-party analysis

### 5️⃣ Minority Representation - `👥 Minority Representation`
**Assess demographic representation:**
- Minority VAP vs elected officials
- Representation ratios
- District-by-district comparison

### 6️⃣ Geographic View - `🗺️ Geographic View`
**Visualize spatial patterns:**
- Interactive map of NC
- Color-coded by metrics
- Demographic distribution

### 7️⃣ Detailed Data - `📋 Detailed Data`
**Access raw data:**
- Download CSV files
- View complete tables
- Export for further analysis

---

## 💡 Quick Tips

### Navigation
- Use **sidebar** on left to switch between pages
- Click **↑ Collapse sidebar** to get more screen space

### Interaction
- **Hover** over any chart for detailed info
- **Click and drag** to zoom on charts
- **Click legends** to hide/show data series

### Customization
- **☰ Menu** (top-right) → Settings to customize display
- Choose **Light/Dark mode** from menu
- Adjust **Wide mode** for more space

### Export
- **Download buttons** in "Detailed Data" page
- **Screenshots**: Use browser screenshot tool
- **Print**: Ctrl/Cmd + P to print or save PDF

---

## 🎯 Common Workflows

### For a Quick Overview
1. Go to **📊 Dashboard**
2. Check statewide metrics at top
3. Review proportionality chart
4. Skim district summary table

### To Analyze a Specific District
1. Go to **🏛️ District Analysis**
2. Select district from dropdown
3. Review metrics table and results
4. Compare with other districts

### To Understand Vote Transfers
1. Go to **🔄 Vote Transfer Dynamics**
2. Select interesting district
3. Watch the line chart
4. Use slider to step through rounds
5. Note when candidates were eliminated/elected

### To Assess Fairness
1. Go to **⚖️ Proportionality & Fairness**
2. Check statewide proportionality score
3. Look at scatter plot for patterns
4. Review gap charts by party

### To Export Data
1. Go to **📋 Detailed Data**
2. Choose tab (District/Statewide/Rounds)
3. Click **📥 Download** button
4. Open CSV in Excel or analysis tool

---

## ❓ Troubleshooting

### Dashboard won't start
```bash
# Check you're in the right directory
pwd
# Should show: .../fra_rcv_simulation

# Ensure venv is activated
source venv/bin/activate

# Verify streamlit is installed
python -c "import streamlit; print('OK')"
```

### "Data not found" error
Run simulation first:
```bash
python scripts/rcv_simulation.py
```

### Page is slow/freezing
- Try refreshing the page (F5)
- Close other browser tabs
- Check CPU usage (simulation may still be running)

### Map not showing
Geographic data might be missing. This is optional - other features work fine.

### Port 8501 already in use
Stop other streamlit apps or use different port:
```bash
streamlit run streamlit_app.py --server.port 8502
```

---

## 🎓 Understanding Key Metrics

### Proportionality Index
**What it is:** Measures how different seat allocation is from vote shares

**How to read:**
- **0-5%**: Highly proportional ✅
- **5-10%**: Good proportionality ✅
- **10-20%**: Moderate 
- **20%+**: Low proportionality (typical FPTP)

**Example:** If Democrats get 45% of votes but 55% of seats, that's a 10% gap

### Minority Rep Ratio
**What it is:** Compares % of minority elected officials to % of minority population

**How to read:**
- **1.0**: Perfect proportionality
- **> 1.0**: Over-represented (good for historically underrepresented groups)
- **< 1.0**: Under-represented

**Example:** If 30% of population is minority and 30% of officials are minority, ratio = 1.0

### Droop Quota
**What it is:** Minimum votes needed to guarantee election in STV

**Formula:** `floor(Total_votes / (Seats + 1)) + 1`

**Example:** With 100,000 votes and 3 seats: 
- Quota = floor(100,000 / 4) + 1 = 25,001 votes

---

## 🔄 Updating/Regenerating Results

### To run with different parameters:
1. Edit `scripts/rcv_simulation.py`
2. Modify `CONFIG` dictionary (lines 41-63)
3. Run: `python scripts/rcv_simulation.py`
4. Refresh dashboard (auto-detects new data)

### Key parameters you can change:
- `NUM_SEATS_PER_DISTRICT`: 1 for single-seat, 3+ for multi-seat
- `RCV_TYPE`: 'single' (IRV) or 'multi' (STV)
- `IDEOLOGICAL_COHERENCE`: 0.0-1.0 (how often voters follow party lines)
- `BALLOT_RANKING_DEPTH`: How many candidates voters rank
- `RANDOM_SEED`: Change for different randomization

---

## 📞 Need Help?

1. **Check logs**: `outputs/simulation_log.txt`
2. **Review README**: Main project README has detailed info
3. **Verify data**: Make sure CSV files exist in `outputs/rcv_results/`
4. **Dependencies**: Run `pip list` to see installed packages

---

## 🎉 You're Ready!

Launch the dashboard and start exploring:
```bash
./run_dashboard.sh
```

Happy visualizing! 📊🗳️

