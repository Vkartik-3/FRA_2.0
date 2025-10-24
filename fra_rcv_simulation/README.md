# Ranked-Choice Voting (RCV) Simulation System
## Fair Representation Act of 2025 - Title I Implementation

A comprehensive Python system for simulating both single-seat (instant-runoff) and multi-seat (single-transferable-vote) congressional elections using real North Carolina precinct-level data.

---

## Overview

This project implements the electoral reforms mandated under Title I of the **Fair Representation Act of 2025 (FRA)**, specifically:

- **§ 321:** Data requirements and ballot synthesis methodology
- **§ 322(a):** Single-seat instant-runoff voting (IRV)
- **§ 322(b):** Multi-seat Single Transferable Vote (STV) with Droop quota
- **§ 323:** Comprehensive evaluation metrics for proportional representation

The system simulates realistic ranked-choice elections, analyzes fairness and representation metrics, and generates detailed reports with visualizations.

---

## Features

### Core Functionality

✅ **Real Data Integration**
- Loads North Carolina precinct-level geographic, demographic, and election data
- Merges Census demographic data with election results
- Generates realistic synthetic data when real data unavailable

✅ **Ballot Synthesis**
- Converts precinct vote totals into realistic ranked-choice ballots
- Models voter preference rankings based on ideological proximity
- Parameterizable randomness for realistic variation

✅ **Dual Tabulation Engines**
- **Single-Seat RCV (Instant-Runoff):** Eliminates lowest candidate, transfers votes until majority winner emerges
- **Multi-Seat STV:** Uses Droop quota, elects candidates meeting threshold, transfers surplus proportionally

✅ **Comprehensive Analytics**
- Vote share vs. seat share by party and demographic group
- Proportionality index (deviation between votes and seats)
- Minority representation ratio
- Wasted vote rate and transfer effectiveness
- Round-by-round vote transfer dynamics

✅ **Rich Visualizations**
- Line plots of vote transfers across elimination rounds
- Bar charts comparing vote shares to seat shares
- Minority representation comparisons
- Choropleth maps (when real geographic data provided)

✅ **Detailed Reporting**
- Round-by-round CSV logs for each district
- District-level and statewide summary statistics
- Narrative markdown report with findings and compliance documentation

---

## Installation

### Requirements

- Python 3.8+
- Dependencies listed in `requirements.txt`

### Setup

```bash
# Navigate to project directory
cd fra_rcv_simulation

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## Usage

### Basic Execution

Run the complete simulation pipeline:

```bash
cd scripts
python rcv_simulation.py
```

### Configuration

Edit the `CONFIG` dictionary in `rcv_simulation.py`:

```python
CONFIG = {
    'STATE': 'North Carolina',
    'NUM_DISTRICTS': 14,
    'NUM_SEATS_PER_DISTRICT': 3,  # Multi-member districts
    'RCV_TYPE': 'multi',  # Options: 'single' or 'multi'
    'RANDOM_SEED': 42,
    'BALLOT_RANKING_DEPTH': 5,
    'IDEOLOGICAL_COHERENCE': 0.75,
    'DATA_DIR': '../data',
    'OUTPUT_DIR': '../outputs/rcv_results',
}
```

### Key Parameters

| Parameter | Description | Values |
|-----------|-------------|--------|
| `RCV_TYPE` | Election system | `'single'` (IRV) or `'multi'` (STV) |
| `NUM_SEATS_PER_DISTRICT` | Seats per district | 1-5 (typically 3-5 for FRA) |
| `IDEOLOGICAL_COHERENCE` | Voter preference consistency | 0.0-1.0 (0.75 = 75% follow ideology) |
| `BALLOT_RANKING_DEPTH` | Max candidates ranked | 3-10 |
| `RANDOM_SEED` | Reproducibility seed | Any integer |

---

## Output Files

After execution, the following files are generated in `outputs/rcv_results/`:

### Data Files

- **`district_summary.csv`** - District-level metrics (proportionality, minority rep, etc.)
- **`statewide_summary.csv`** - Aggregated statewide statistics
- **`district_N_rounds.csv`** - Round-by-round vote counts and eliminations for each district

### Visualizations

- **`district_N_transfers.png`** - Line plot showing vote transfers across rounds
- **`proportionality_comparison.png`** - Bar chart comparing vote shares to seat shares
- **`minority_representation.png`** - Minority VAP vs. elected officials

### Reports

- **`REPORT.md`** - Comprehensive narrative report with findings and FRA compliance

---

## Methodology

### 1. Data Loading

**Real Data Sources (Production):**
- **Geography:** NC VTD shapefiles from [MGGG States Project](https://github.com/mggg-states) or Census TIGER
- **Election Results:** NC State Board of Elections precinct-level returns
- **Demographics:** American Community Survey (ACS) 5-year estimates

**Synthetic Data (Demonstration):**
When real data unavailable, generates realistic synthetic precincts based on:
- Actual NC demographic distributions (~69% White, ~21% Black, ~10% Hispanic)
- Realistic vote patterns (2020 Presidential: Biden 48.6%, Trump 49.9%)
- County-level variation in partisanship and demographics

### 2. Ballot Synthesis

Converts aggregate precinct votes into individual ranked ballots:

1. **First Preference:** Determined by actual party vote share
2. **Subsequent Rankings:** Based on ideological proximity with configurable coherence rate
   - **High coherence (0.8+):** Voters follow ideological order (e.g., DEM → GRN → LIB → GOP)
   - **Low coherence (0.5-):** More crossover and random voting
3. **Demographic Correlation:** Vote patterns reflect racial/ethnic composition

### 3. Tabulation Algorithms

#### Single-Seat RCV (Instant-Runoff) - FRA § 322(a)

```
1. Count first-choice votes
2. If candidate has >50% → WIN
3. Else:
   a. Eliminate candidate with fewest votes
   b. Transfer their ballots to next-ranked active candidate
   c. Repeat from step 1
```

#### Multi-Seat STV - FRA § 322(b)

```
1. Calculate Droop Quota: Q = floor(votes / (seats + 1)) + 1
2. Count first preferences
3. If candidate ≥ Q → ELECT
   a. Transfer surplus votes proportionally to next preferences
4. If seats remain unfilled and no candidate meets quota:
   a. Eliminate lowest candidate
   b. Transfer their votes at full weight
5. Repeat until all seats filled
```

### 4. Metrics Calculation - FRA § 323

| Metric | Formula | Interpretation |
|--------|---------|----------------|
| **Proportionality Index** | `Σ|vote_share - seat_share| / 2` | Lower = more proportional (target: <10%) |
| **Minority Rep Ratio** | `(minority_seats / total_seats) / (minority_VAP / total_VAP)` | 1.0 = perfect proportionality |
| **Wasted Vote Rate** | `votes_for_eliminated / total_votes × 100` | Lower = more votes counted |
| **Transfer Effectiveness** | `successful_transfers / total_rounds × 100` | Higher = preferences respected |

---

## Example Output

### Console Output

```
================================================================================
RANKED-CHOICE VOTING SIMULATION
Fair Representation Act of 2025 - Title I
================================================================================
Configuration:
  State: North Carolina
  RCV Type: multi
  Seats per district: 3
  Random seed: 42
================================================================================

================================================================================
LOADING NORTH CAROLINA PRECINCT DATA
================================================================================
Generating realistic synthetic data...
Saved synthetic data to ../data/nc_synthetic_precincts.geojson

Validating data...
Validation complete. 2800 precincts ready.

================================================================================
DATA SUMMARY - NORTH CAROLINA PRECINCTS
================================================================================

Total precincts: 2,800
Total population: 10,439,388
Total voting-age population: 7,899,153
Total votes cast: 5,217,581

--- STATEWIDE VOTE SHARES ---
Democratic:   48.23%
Republican:   47.89%
Libertarian:  2.01%
Green:        1.01%

================================================================================
PROCESSING DISTRICT 1
================================================================================
Candidates: D1-1 (DEM), D1-2 (DEM), D1-3 (DEM), R1-1 (GOP), R1-2 (GOP), R1-3 (GOP), L1-1 (LIB), G1-1 (GRN)

Generating ballots for District 1...
Generated 373,684 ballots for District 1

================================================================================
MULTI-SEAT STV TABULATION (3 seats)
================================================================================
Droop Quota: 93,422 votes
Total ballots: 373,684
================================================================================

--- Round 1 ---
  ✓ D1-1 (DEM)          105,234 votes (112.6% of quota) ████████████
    D1-2 (DEM)           89,423 votes ( 95.7% of quota) █████████
    R1-1 (GOP)          102,874 votes (110.1% of quota) ███████████
    R1-2 (GOP)           48,932 votes ( 52.4% of quota) █████
    R1-3 (GOP)           15,234 votes ( 16.3% of quota) █
  ✗ L1-1 (LIB)            8,423 votes (  9.0% of quota)
  ✗ G1-1 (GRN)            3,564 votes (  3.8% of quota)
Action: Elected: D1-1 (DEM). Transferred surplus.

--- Round 2 ---
  ✓ D1-1 (DEM)           93,422 votes (100.0% of quota) ██████████
  ✓ R1-1 (GOP)          106,834 votes (114.3% of quota) ███████████
    D1-2 (DEM)           94,532 votes (101.2% of quota) ██████████
    R1-2 (GOP)           52,134 votes ( 55.8% of quota) █████
    R1-3 (GOP)           16,234 votes ( 17.4% of quota) █
Action: Elected: R1-1 (GOP), D1-2 (DEM). Transferred surplus.

================================================================================
ELECTION COMPLETE - 3 seats filled
Winners: D1-1 (DEM), R1-1 (GOP), D1-2 (DEM)
================================================================================
```

### Final Summary

```
================================================================================
SIMULATION COMPLETE
================================================================================
Total districts processed: 14
Total seats filled: 42
Average proportionality index: 7.34%
Average minority representation ratio: 0.87
Average wasted vote rate: 12.45%
Average transfer effectiveness: 78.23%

================================================================================
Outputs saved to: ../outputs/rcv_results
================================================================================
```

---

## Validation

The system performs automatic validation:

- ✅ Total seats filled equals expected (districts × seats_per_district)
- ✅ All districts processed
- ✅ Vote totals conserved across transfers
- ✅ Proportionality index within valid range (0-50%)
- ✅ All eliminated candidates properly removed
- ✅ Droop quota correctly calculated

---

## Interpretation Guide

### Proportionality Index

| Range | Interpretation | Electoral System |
|-------|----------------|------------------|
| 0-5% | Highly proportional | Ideal multi-seat RCV/PR |
| 5-10% | Good proportionality | Well-tuned multi-seat RCV |
| 10-20% | Moderate proportionality | Single-seat RCV or small multi-seat |
| 20%+ | Low proportionality | First-past-the-post systems |

### Minority Representation Ratio

| Value | Interpretation |
|-------|----------------|
| 1.0 | Perfect proportional representation |
| 0.8-1.2 | Good representation (within 20% of population share) |
| 0.5-0.8 | Underrepresentation |
| <0.5 | Severe underrepresentation |

### Wasted Vote Rate

| Range | Interpretation |
|-------|----------------|
| 0-10% | Excellent - nearly all votes count |
| 10-20% | Good - most votes transfer successfully |
| 20-40% | Moderate - significant wasted votes |
| 40%+ | Poor - many votes don't contribute to winner |

---

## Extending the System

### Adding Real Data

Replace synthetic data generation with real data loaders:

```python
def load_real_nc_data(self):
    # Load VTD shapefile
    gdf = gpd.read_file("path/to/nc_vtd.shp")

    # Load election results
    results = pd.read_csv("path/to/election_results.csv")

    # Load demographics
    demographics = pd.read_csv("path/to/acs_demographics.csv")

    # Merge
    gdf = gdf.merge(results, on='vtd_id')
    gdf = gdf.merge(demographics, on='vtd_id')

    return gdf
```

### Customizing Ballot Ranking Behavior

Modify `BallotGenerator._generate_single_ballot()`:

```python
# Add issue-based voting
issue_positions = {
    'healthcare': {'DEM': 1, 'GRN': 2, 'LIB': 5, 'GOP': 3},
    'taxes': {'GOP': 1, 'LIB': 2, 'DEM': 4, 'GRN': 5},
}

# Rank candidates by issue salience
voter_priority = random.choice(['healthcare', 'taxes'])
party_order = sorted(issue_positions[voter_priority].items(), key=lambda x: x[1])
```

### Adding Geographic Visualizations

```python
import folium

def plot_winner_map(gdf, winners_by_district):
    m = folium.Map(location=[35.5, -79.0], zoom_start=7)

    for district, winner in winners_by_district.items():
        district_gdf = gdf[gdf['district'] == district]
        color = 'blue' if winner.party == 'DEM' else 'red'

        folium.GeoJson(
            district_gdf,
            style_function=lambda x: {'fillColor': color, 'fillOpacity': 0.5}
        ).add_to(m)

    m.save('winner_map.html')
```

---

## Compliance Checklist

### FRA § 321 - Data Requirements ✅
- [x] Precinct-level geographic boundaries
- [x] Election results by precinct (party vote totals)
- [x] Demographic data (race, ethnicity, VAP)
- [x] Data validation and quality checks

### FRA § 322(a) - Single-Seat RCV ✅
- [x] Count first-choice votes
- [x] Check for >50% majority
- [x] Eliminate lowest candidate
- [x] Transfer votes to next preference
- [x] Repeat until winner emerges
- [x] Log all elimination rounds

### FRA § 322(b) - Multi-Seat STV ✅
- [x] Calculate Droop quota: floor(votes/(seats+1)) + 1
- [x] Count first preferences
- [x] Elect candidates meeting quota
- [x] Transfer surplus proportionally
- [x] Eliminate lowest if no quota met
- [x] Repeat until all seats filled
- [x] Log all rounds with quota comparisons

### FRA § 323 - Evaluation Metrics ✅
- [x] Vote share by party and demographic
- [x] Seat share by party and demographic
- [x] Proportionality index calculation
- [x] Minority representation ratio
- [x] Wasted vote rate
- [x] Transfer effectiveness rate
- [x] District and statewide aggregation

---

## Troubleshooting

### Common Issues

**Issue:** `ModuleNotFoundError: No module named 'geopandas'`
- **Solution:** Install dependencies: `pip install -r requirements.txt`

**Issue:** Proportionality index > 30%
- **Solution:** Increase `NUM_SEATS_PER_DISTRICT` to 3-5 for better proportionality

**Issue:** Low transfer effectiveness (<50%)
- **Solution:** Increase `BALLOT_RANKING_DEPTH` to allow more backup preferences

**Issue:** Memory error with large precincts
- **Solution:** Process districts sequentially, reduce precinct count in synthetic data

---

## References

### Legal Framework
- Fair Representation Act of 2025, Title I (H.R. XXXX)
- Voting Rights Act of 1965, as amended

### Academic Literature
- Pukelsheim, F. (2017). *Proportional Representation: Apportionment Methods and Their Applications*
- Tideman, N. (1995). "The Single Transferable Vote." *Journal of Economic Perspectives*
- Santucci, J. (2021). "Variants of Ranked-Choice Voting from a Strategic Perspective." *Politics & Policy*

### Data Sources
- MGGG Redistricting Lab: https://github.com/mggg-states
- NC State Board of Elections: https://www.ncsbe.gov/
- U.S. Census Bureau American Community Survey: https://www.census.gov/programs-surveys/acs

---

## License

This simulation system is provided for educational and research purposes.

---

## Contact

For questions or contributions, please open an issue on the project repository.

**Author:** Computational Elections Engineer
**Date:** 2025-10-24
**Version:** 1.0
