"""
Configuration Examples for RCV Simulation
==========================================

This file demonstrates different configuration scenarios for the
Fair Representation Act RCV simulation system.
"""

# ==============================================================================
# EXAMPLE 1: Single-Seat Instant-Runoff Voting (Traditional RCV)
# ==============================================================================

CONFIG_SINGLE_SEAT_IRV = {
    'STATE': 'North Carolina',
    'STATE_FIPS': '37',
    'NUM_DISTRICTS': 14,
    'NUM_SEATS_PER_DISTRICT': 1,  # Single-seat districts

    'RCV_TYPE': 'single',  # Instant-runoff voting
    'RANDOM_SEED': 42,

    'BALLOT_RANKING_DEPTH': 5,
    'IDEOLOGICAL_COHERENCE': 0.75,

    'DATA_DIR': '../data',
    'OUTPUT_DIR': '../outputs/rcv_single_seat',

    'DPI': 300,
    'FIGSIZE': (14, 10),
}

# ==============================================================================
# EXAMPLE 2: Multi-Seat STV (FRA Title II - 3 seats per district)
# ==============================================================================

CONFIG_MULTI_SEAT_3 = {
    'STATE': 'North Carolina',
    'STATE_FIPS': '37',
    'NUM_DISTRICTS': 5,  # Fewer, larger districts
    'NUM_SEATS_PER_DISTRICT': 3,  # 3-member districts

    'RCV_TYPE': 'multi',  # Single Transferable Vote
    'RANDOM_SEED': 42,

    'BALLOT_RANKING_DEPTH': 8,  # More candidates = deeper rankings
    'IDEOLOGICAL_COHERENCE': 0.75,

    'DATA_DIR': '../data',
    'OUTPUT_DIR': '../outputs/rcv_multi_3seat',

    'DPI': 300,
    'FIGSIZE': (14, 10),
}

# ==============================================================================
# EXAMPLE 3: Large Multi-Seat Districts (5 seats - Maximum proportionality)
# ==============================================================================

CONFIG_MULTI_SEAT_5 = {
    'STATE': 'North Carolina',
    'STATE_FIPS': '37',
    'NUM_DISTRICTS': 3,  # Even fewer, very large districts
    'NUM_SEATS_PER_DISTRICT': 5,  # 5-member districts

    'RCV_TYPE': 'multi',
    'RANDOM_SEED': 42,

    'BALLOT_RANKING_DEPTH': 10,  # Voters can rank up to 10 candidates
    'IDEOLOGICAL_COHERENCE': 0.70,  # Slightly more crossover voting

    'DATA_DIR': '../data',
    'OUTPUT_DIR': '../outputs/rcv_multi_5seat',

    'DPI': 300,
    'FIGSIZE': (14, 10),
}

# ==============================================================================
# EXAMPLE 4: High Crossover Voting (Weak Party Loyalty)
# ==============================================================================

CONFIG_HIGH_CROSSOVER = {
    'STATE': 'North Carolina',
    'STATE_FIPS': '37',
    'NUM_DISTRICTS': 5,
    'NUM_SEATS_PER_DISTRICT': 3,

    'RCV_TYPE': 'multi',
    'RANDOM_SEED': 42,

    'BALLOT_RANKING_DEPTH': 6,
    'IDEOLOGICAL_COHERENCE': 0.50,  # 50% crossover voting

    'DATA_DIR': '../data',
    'OUTPUT_DIR': '../outputs/rcv_high_crossover',

    'DPI': 300,
    'FIGSIZE': (14, 10),
}

# ==============================================================================
# EXAMPLE 5: Strict Party-Line Voting (Strong Polarization)
# ==============================================================================

CONFIG_STRICT_PARTY_LINE = {
    'STATE': 'North Carolina',
    'STATE_FIPS': '37',
    'NUM_DISTRICTS': 5,
    'NUM_SEATS_PER_DISTRICT': 3,

    'RCV_TYPE': 'multi',
    'RANDOM_SEED': 42,

    'BALLOT_RANKING_DEPTH': 6,
    'IDEOLOGICAL_COHERENCE': 0.95,  # Very strict party loyalty

    'DATA_DIR': '../data',
    'OUTPUT_DIR': '../outputs/rcv_strict_party',

    'DPI': 300,
    'FIGSIZE': (14, 10),
}

# ==============================================================================
# EXAMPLE 6: Shallow Ballot Rankings (Voters rank fewer candidates)
# ==============================================================================

CONFIG_SHALLOW_RANKINGS = {
    'STATE': 'North Carolina',
    'STATE_FIPS': '37',
    'NUM_DISTRICTS': 5,
    'NUM_SEATS_PER_DISTRICT': 3,

    'RCV_TYPE': 'multi',
    'RANDOM_SEED': 42,

    'BALLOT_RANKING_DEPTH': 3,  # Voters only rank top 3
    'IDEOLOGICAL_COHERENCE': 0.75,

    'DATA_DIR': '../data',
    'OUTPUT_DIR': '../outputs/rcv_shallow_rankings',

    'DPI': 300,
    'FIGSIZE': (14, 10),
}

# ==============================================================================
# EXAMPLE 7: Comparative Study (All Scenarios)
# ==============================================================================

COMPARATIVE_SCENARIOS = {
    'single_seat_irv': CONFIG_SINGLE_SEAT_IRV,
    'multi_3_seat': CONFIG_MULTI_SEAT_3,
    'multi_5_seat': CONFIG_MULTI_SEAT_5,
    'high_crossover': CONFIG_HIGH_CROSSOVER,
    'strict_party': CONFIG_STRICT_PARTY_LINE,
    'shallow_rankings': CONFIG_SHALLOW_RANKINGS,
}

# ==============================================================================
# HOW TO USE THESE CONFIGURATIONS
# ==============================================================================

"""
To use a specific configuration:

1. Copy the desired configuration dictionary from this file
2. Paste it into rcv_simulation.py, replacing the existing CONFIG
3. Run the simulation

Example:

    # In rcv_simulation.py, replace:
    CONFIG = { ... }

    # With:
    CONFIG = {
        'STATE': 'North Carolina',
        'NUM_DISTRICTS': 5,
        'NUM_SEATS_PER_DISTRICT': 3,
        'RCV_TYPE': 'multi',
        ...
    }

Alternatively, import this configuration dynamically:

    from config_examples import CONFIG_MULTI_SEAT_5
    CONFIG = CONFIG_MULTI_SEAT_5
"""

# ==============================================================================
# COMPARATIVE ANALYSIS SCRIPT
# ==============================================================================

def run_comparative_analysis():
    """
    Run all scenarios and compare results

    This demonstrates how to run multiple simulations programmatically
    and compare their outcomes.
    """
    import sys
    import pandas as pd
    from pathlib import Path

    # Import the simulation class
    sys.path.insert(0, str(Path(__file__).parent))
    from rcv_simulation import RCVSimulation

    results_summary = []

    for scenario_name, config in COMPARATIVE_SCENARIOS.items():
        print(f"\n{'='*80}")
        print(f"Running scenario: {scenario_name}")
        print(f"{'='*80}")

        # Update output directory to avoid conflicts
        config['OUTPUT_DIR'] = f"../outputs/comparative/{scenario_name}"

        # Run simulation
        sim = RCVSimulation(config)
        sim.run()

        # Load results
        statewide_path = Path(config['OUTPUT_DIR']) / 'statewide_summary.csv'
        if statewide_path.exists():
            statewide_results = pd.read_csv(statewide_path).iloc[0]
            results_summary.append({
                'scenario': scenario_name,
                'rcv_type': config['RCV_TYPE'],
                'seats_per_district': config['NUM_SEATS_PER_DISTRICT'],
                'ideological_coherence': config['IDEOLOGICAL_COHERENCE'],
                'proportionality_index': statewide_results['avg_proportionality_index'],
                'minority_rep_ratio': statewide_results['avg_minority_rep_ratio'],
                'wasted_vote_rate': statewide_results['avg_wasted_vote_rate'],
            })

    # Save comparative summary
    comparison_df = pd.DataFrame(results_summary)
    output_path = Path('../outputs/comparative/COMPARISON_SUMMARY.csv')
    output_path.parent.mkdir(parents=True, exist_ok=True)
    comparison_df.to_csv(output_path, index=False)

    print(f"\n{'='*80}")
    print("COMPARATIVE ANALYSIS COMPLETE")
    print(f"{'='*80}")
    print("\nComparison Summary:")
    print(comparison_df.to_string(index=False))
    print(f"\nFull results saved to: {output_path}")


if __name__ == "__main__":
    print("Configuration Examples for RCV Simulation")
    print("=" * 80)
    print("\nAvailable scenarios:")
    for name in COMPARATIVE_SCENARIOS.keys():
        print(f"  - {name}")
    print("\nTo run comparative analysis, call:")
    print("  python config_examples.py --compare")
    print("\n" + "=" * 80)

    # Check for command-line arguments
    if len(sys.argv) > 1 and sys.argv[1] == '--compare':
        run_comparative_analysis()
