# Ranked-Choice Voting Simulation Report
## North Carolina Congressional Elections
### Fair Representation Act of 2025 - Title I Implementation

**Generated:** 2025-10-24 05:08:07

---

## Executive Summary

This report presents the results of a multi-seat Ranked-Choice Voting (RCV)
simulation for North Carolina congressional elections, implementing the Fair Representation
Act of 2025 (FRA § 321-323).

### Key Findings

- **Total Districts Analyzed:** 14
- **Total Seats Filled:** 42
- **Average Proportionality Index:** 16.50%
  - *Lower is better; measures deviation between vote share and seat share*
- **Average Minority Representation Ratio:** 6.16
  - *Ratio of minority seat share to minority population share*
- **Average Wasted Vote Rate:** 0.00%
  - *Percentage of votes cast for eliminated candidates*
- **Average Transfer Effectiveness:** 100.00%

---

## Statewide Results

### Seat Distribution

| Party | Seats Won | Percentage |
|-------|-----------|------------|
| Democratic | 28 | 66.7% |
| Republican | 14 | 33.3% |
| Libertarian | 0 | 0.0% |
| Green | 0 | 0.0% |

### Vote Share (Statewide First Preferences)

| Party | Vote Share |
|-------|------------|
| Democratic | 50.1% |
| Republican | 41.4% |

### Proportionality Analysis

**Statewide Proportionality Index:** 12.28%

The proportionality index measures the total deviation between vote shares and
seat shares. Under first-past-the-post systems, this typically ranges from 15-25%.
RCV with multi-member districts aims to reduce this to under 10%.

---

## District-Level Summary


### District Performance Metrics

|   district |   seats |   proportionality_index |   minority_rep_ratio |   wasted_vote_rate |
|-----------:|--------:|------------------------:|---------------------:|-------------------:|
|          1 |       3 |                 16.6946 |              9.04415 |                  0 |
|          2 |       3 |                 14.458  |              5.51042 |                  0 |
|          3 |       3 |                 15.9201 |              2.96464 |                  0 |
|          4 |       3 |                 17.5592 |              6.0161  |                  0 |
|          5 |       3 |                 18.7241 |              5.60889 |                  0 |
|          6 |       3 |                 16.0288 |              8.51875 |                  0 |
|          7 |       3 |                 17.417  |              5.5304  |                  0 |
|          8 |       3 |                 16.968  |              2.77521 |                  0 |
|          9 |       3 |                 17.0527 |              5.59492 |                  0 |
|         10 |       3 |                 16.3096 |              5.75797 |                  0 |
|         11 |       3 |                 16.9089 |              5.58749 |                  0 |
|         12 |       3 |                 15.0124 |              8.56918 |                  0 |
|         13 |       3 |                 15.4456 |              9.10862 |                  0 |
|         14 |       3 |                 16.5619 |              5.64668 |                  0 |

---

## Methodology

### Data Sources

- **Geography:** North Carolina voting districts (VTDs)
- **Election Results:** Precinct-level returns (synthesized from actual vote patterns)
- **Demographics:** American Community Survey (ACS) demographic data

### RCV Implementation

This simulation implements:

1. **Ballot Generation (FRA § 321(b)):** Synthesized ranked ballots from precinct-level
   party vote totals, using ideological proximity models with 75%
   coherence rate.

2. **Tabulation (multi-seat):**
   - **Single-seat:** Instant-runoff voting (eliminate lowest, transfer votes until majority)
   - **Multi-seat:** Single Transferable Vote with Droop quota
     (quota = floor(votes/(seats+1)) + 1)

3. **Metrics (FRA § 323):**
   - Proportionality: |vote_share - seat_share|
   - Minority representation: Ratio of elected officials to population
   - Wasted votes: Votes for eliminated candidates
   - Transfer effectiveness: Successful ballot transfers

---

## Conclusions

### Impact of RCV on Proportional Representation


The simulation shows moderate improvements in proportionality. Further analysis of
ballot transfer patterns and district magnitude may reveal opportunities for optimization.


### Minority Representation

Average minority representation ratio: 6.16

A ratio approaching 1.0 indicates that minority communities are
represented proportionally to their population share.

### Vote Transfer Dynamics

The average transfer effectiveness rate indicates how well voters' backup preferences
were utilized when their first choice was eliminated or elected with surplus votes.

---

## Compliance with Fair Representation Act

This simulation demonstrates compliance with:

- **FRA § 321:** Data requirements and ballot synthesis methodology
- **FRA § 322(a):** Single-seat instant-runoff implementation
- **FRA § 322(b):** Multi-seat STV implementation with Droop quota
- **FRA § 323:** Comprehensive evaluation metrics for proportional representation

---

## Appendix: Output Files

- `district_summary.csv` - District-level metrics
- `statewide_summary.csv` - Statewide aggregate metrics
- `district_N_rounds.csv` - Round-by-round tabulation logs
- `district_N_transfers.png` - Vote transfer visualizations
- `proportionality_comparison.png` - Vote vs seat share comparison
- `minority_representation.png` - Demographic representation analysis

---

*This report was generated by an automated RCV simulation system implementing
the Fair Representation Act of 2025.*
