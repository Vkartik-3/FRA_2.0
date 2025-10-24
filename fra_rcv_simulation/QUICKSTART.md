# Quick Start Guide
## Fair Representation Act RCV Simulation

This guide will get you running RCV simulations in under 5 minutes.

---

## Installation (2 minutes)

```bash
# Navigate to project
cd fra_rcv_simulation

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## Run Your First Simulation (30 seconds)

### Option 1: Quick Run Script (Recommended)

```bash
cd scripts
./run_simulation.sh
```

### Option 2: Direct Python Execution

```bash
cd scripts
python rcv_simulation.py
```

---

## View Results (1 minute)

After the simulation completes:

### 1. Read the Summary Report

```bash
cat ../outputs/rcv_results/REPORT.md
```

### 2. View Statewide Metrics

```bash
cat ../outputs/rcv_results/statewide_summary.csv
```

### 3. Check District Details

```bash
cat ../outputs/rcv_results/district_summary.csv
```

### 4. View Visualizations

```bash
open ../outputs/rcv_results/*.png
```

---

## Customize Configuration (Optional)

Edit the `CONFIG` dictionary in `scripts/rcv_simulation.py`:

### Change to Single-Seat RCV

```python
CONFIG = {
    'RCV_TYPE': 'single',  # Change from 'multi' to 'single'
    'NUM_SEATS_PER_DISTRICT': 1,  # 1 seat per district
    # ... rest of config
}
```

### Adjust Number of Seats

```python
CONFIG = {
    'NUM_SEATS_PER_DISTRICT': 5,  # 5-seat districts for max proportionality
    # ... rest of config
}
```

### Change Voter Behavior

```python
CONFIG = {
    'IDEOLOGICAL_COHERENCE': 0.5,  # 0.5 = 50% crossover voting
    'BALLOT_RANKING_DEPTH': 8,     # Voters rank up to 8 candidates
    # ... rest of config
}
```

---

## Pre-Configured Scenarios

Use ready-made configurations from `config_examples.py`:

```bash
cd scripts
python config_examples.py --compare
```

This runs all scenarios and generates a comparison report.

---

## Expected Output Structure

```
outputs/rcv_results/
├── REPORT.md                           # Comprehensive narrative report
├── statewide_summary.csv               # Statewide aggregate metrics
├── district_summary.csv                # District-level metrics
├── district_1_rounds.csv               # Round-by-round logs
├── district_1_transfers.png            # Vote transfer visualization
├── proportionality_comparison.png      # Vote vs seat share comparison
└── minority_representation.png         # Demographic representation
```

---

## Typical Run Time

| Configuration | Precincts | Districts | Seats | Time |
|---------------|-----------|-----------|-------|------|
| Small test | 500 | 5 | 1 | ~30 sec |
| Medium | 1,500 | 10 | 3 | ~2 min |
| Full NC | 2,800 | 14 | 3 | ~5 min |
| Large districts | 2,800 | 3 | 5 | ~8 min |

---

## Key Metrics to Watch

### Proportionality Index
- **Target:** <10%
- **Good:** 5-10%
- **Excellent:** <5%

### Minority Representation Ratio
- **Target:** 0.9-1.1 (within 10% of population share)
- **Concerning:** <0.7

### Wasted Vote Rate
- **Excellent:** <10%
- **Good:** 10-20%
- **Needs improvement:** >30%

---

## Troubleshooting

### "ModuleNotFoundError"
**Problem:** Missing dependencies
**Solution:** `pip install -r requirements.txt`

### "Memory Error"
**Problem:** Too many ballots
**Solution:** Reduce NUM_DISTRICTS or use fewer precincts

### Low Proportionality (>20%)
**Problem:** Not enough seats per district
**Solution:** Increase NUM_SEATS_PER_DISTRICT to 3-5

### Output directory errors
**Problem:** Permissions or missing directories
**Solution:** `mkdir -p outputs/rcv_results`

---

## Next Steps

1. **Use Real Data:** Replace synthetic data in `NCDataLoader` with actual NC election data
2. **Custom Candidates:** Modify `BallotGenerator.generate_candidates()` to use real candidate names
3. **Geographic Visualization:** Add folium maps to show winner geography
4. **Time-Series Analysis:** Run simulations across multiple election cycles

---

## Getting Help

- Read the full documentation: `README.md`
- Check configuration examples: `config_examples.py`
- Review the code comments (extensively documented)
- Open an issue on the project repository

---

## Example Session

```bash
$ cd fra_rcv_simulation/scripts
$ ./run_simulation.sh

========================================
FRA RCV SIMULATION SYSTEM
========================================
✓ Dependencies already installed

========================================
Starting RCV Simulation...
========================================

================================================================================
RANKED-CHOICE VOTING SIMULATION
Fair Representation Act of 2025 - Title I
================================================================================

[... simulation runs ...]

================================================================================
SIMULATION COMPLETE
================================================================================
Total districts processed: 14
Total seats filled: 42
Average proportionality index: 7.34%
Average minority representation ratio: 0.87

Outputs saved to: ../outputs/rcv_results/

$ cat ../outputs/rcv_results/REPORT.md
# Ranked-Choice Voting Simulation Report
[... comprehensive report ...]
```

---

**You're ready to simulate ranked-choice voting under the Fair Representation Act!**
