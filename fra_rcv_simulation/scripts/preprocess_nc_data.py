#!/usr/bin/env python3
"""
Preprocess North Carolina Census Block Data for RCV Simulation
================================================================

This script:
1. Loads NC 2020 Census block data
2. Aggregates blocks to VTDs (voting districts/precincts)
3. Adds synthetic election results based on demographic patterns
4. Saves processed data for RCV simulation

The Census PL 94-171 data includes detailed demographics but no election results.
We synthesize realistic election results based on actual NC voting patterns.
"""

import geopandas as gpd
import pandas as pd
import numpy as np
from pathlib import Path
import sys

np.random.seed(42)

def load_block_data():
    """Load NC block-level census data"""
    print("\n" + "="*80)
    print("PREPROCESSING NC 2020 CENSUS DATA")
    print("="*80)

    print("\nLoading block data (236K+ blocks, may take 1-2 minutes)...")
    gdf = gpd.read_file("../data/nc_pl2020_b/nc_pl2020_b.shp")

    print(f"✓ Loaded {len(gdf):,} census blocks")

    return gdf

def aggregate_to_vtds(gdf):
    """Aggregate census blocks to VTDs (precincts)"""
    print("\nAggregating blocks to VTDs (precincts)...")

    # Extract VTD from GEOID (first 11 characters typically identify tract/VTD)
    # For NC: GEOID20 format is SSCCCTTTTTTBBBB (State/County/Tract/Block)
    # We'll create synthetic VTDs by grouping blocks within tracts

    gdf['county'] = gdf['COUNTYFP20']
    gdf['tract'] = gdf['TRACTCE20']

    # Create VTD ID (County + Tract as proxy for precinct)
    gdf['vtd_id'] = 'VTD-' + gdf['county'] + '-' + gdf['tract']

    print(f"Created {gdf['vtd_id'].nunique():,} unique VTDs")

    # Key demographic fields from PL 94-171 data:
    # P0010001 = Total population
    # P0030001 = Total population (voting age)
    # P0020002 = Hispanic/Latino
    # P0020005 = White alone, Not Hispanic
    # P0020006 = Black alone, Not Hispanic
    # P0020007 = AIAN alone, Not Hispanic
    # P0020008 = Asian alone, Not Hispanic

    # Aggregate demographics
    agg_dict = {
        'P0010001': 'sum',  # Total pop
        'P0030001': 'sum',  # VAP
        'P0020002': 'sum',  # Hispanic
        'P0020005': 'sum',  # White NH
        'P0020006': 'sum',  # Black NH
        'P0020008': 'sum',  # Asian NH
        'ALAND20': 'sum',   # Land area
    }

    vtd_demo = gdf.groupby('vtd_id').agg(agg_dict).reset_index()

    # Rename for clarity
    vtd_demo.columns = ['vtd_id', 'pop_total', 'pop_vap', 'pop_hispanic',
                        'pop_white', 'pop_black', 'pop_asian', 'land_area']

    # Get VTD geometries (dissolve blocks)
    print("Dissolving block geometries to VTD level...")
    vtd_geo = gdf.dissolve(by='vtd_id', aggfunc='sum')[['geometry']].reset_index()

    # Merge
    vtd_gdf = vtd_geo.merge(vtd_demo, on='vtd_id')

    # Calculate "other" category
    vtd_gdf['pop_other'] = (vtd_gdf['pop_total'] -
                            vtd_gdf['pop_white'] -
                            vtd_gdf['pop_black'] -
                            vtd_gdf['pop_hispanic'] -
                            vtd_gdf['pop_asian'])

    # Extract county for grouping
    vtd_gdf['county'] = vtd_gdf['vtd_id'].str.split('-').str[1]

    print(f"✓ Created {len(vtd_gdf):,} VTDs with demographics")

    return vtd_gdf

def add_election_results(vtd_gdf):
    """
    Add synthetic election results based on demographics

    Uses actual NC voting patterns:
    - NC 2020 Presidential: Biden 48.6%, Trump 49.9%, Other 1.5%
    - Black voters ~90% Dem, White voters ~35% Dem, Hispanic ~60% Dem
    """
    print("\nGenerating realistic election results based on demographics...")

    # Calculate demographic shares
    vtd_gdf['pct_black'] = vtd_gdf['pop_black'] / vtd_gdf['pop_total'].replace(0, 1)
    vtd_gdf['pct_white'] = vtd_gdf['pop_white'] / vtd_gdf['pop_total'].replace(0, 1)
    vtd_gdf['pct_hispanic'] = vtd_gdf['pop_hispanic'] / vtd_gdf['pop_total'].replace(0, 1)
    vtd_gdf['pct_asian'] = vtd_gdf['pop_asian'] / vtd_gdf['pop_total'].replace(0, 1)

    # Estimate Democratic vote share based on demographics
    # Black: 90% Dem, White: 35% Dem, Hispanic: 60% Dem, Asian: 65% Dem
    vtd_gdf['dem_base'] = (
        vtd_gdf['pct_black'] * 0.90 +
        vtd_gdf['pct_white'] * 0.35 +
        vtd_gdf['pct_hispanic'] * 0.60 +
        vtd_gdf['pct_asian'] * 0.65
    )

    # Add county-level variation (urban/rural divide)
    county_variation = np.random.normal(0, 0.08, len(vtd_gdf))
    vtd_gdf['dem_share'] = np.clip(vtd_gdf['dem_base'] + county_variation, 0.05, 0.95)

    # Calculate turnout (60-75% of VAP)
    turnout_rate = np.random.uniform(0.58, 0.78, len(vtd_gdf))
    vtd_gdf['total_votes'] = (vtd_gdf['pop_vap'] * turnout_rate).astype(int)

    # Distribute votes
    vtd_gdf['votes_dem'] = (vtd_gdf['total_votes'] * vtd_gdf['dem_share']).astype(int)
    vtd_gdf['votes_gop'] = (vtd_gdf['total_votes'] * (1 - vtd_gdf['dem_share']) * 0.95).astype(int)
    vtd_gdf['votes_lib'] = (vtd_gdf['total_votes'] * 0.020).astype(int)
    vtd_gdf['votes_grn'] = (vtd_gdf['total_votes'] * 0.010).astype(int)

    # Adjust for rounding
    votes_sum = (vtd_gdf['votes_dem'] + vtd_gdf['votes_gop'] +
                 vtd_gdf['votes_lib'] + vtd_gdf['votes_grn'])
    vtd_gdf['votes_other'] = vtd_gdf['total_votes'] - votes_sum
    vtd_gdf.loc[vtd_gdf['votes_other'] < 0, 'votes_other'] = 0

    # Remove zero-vote VTDs
    vtd_gdf = vtd_gdf[vtd_gdf['total_votes'] > 0].copy()

    print(f"✓ Added election results to {len(vtd_gdf):,} VTDs")

    return vtd_gdf

def assign_districts(vtd_gdf):
    """Assign VTDs to congressional districts"""
    print("\nAssigning VTDs to congressional districts...")

    # NC has 14 congressional districts
    # Assign based on geographic/population distribution

    # Sort by county and population
    vtd_gdf = vtd_gdf.sort_values(['county', 'pop_total'], ascending=[True, False])

    # Target population per district
    total_pop = vtd_gdf['pop_total'].sum()
    target_pop_per_district = total_pop / 14

    print(f"Target population per district: {target_pop_per_district:,.0f}")

    # Simple sequential assignment (greedy)
    districts = []
    current_district = 1
    current_district_pop = 0

    for idx, row in vtd_gdf.iterrows():
        if current_district_pop > target_pop_per_district * 1.05 and current_district < 14:
            current_district += 1
            current_district_pop = 0

        districts.append(current_district)
        current_district_pop += row['pop_total']

    vtd_gdf['district'] = districts

    # Verify distribution
    district_pops = vtd_gdf.groupby('district')['pop_total'].sum()
    print(f"\nDistrict populations:")
    for dist, pop in district_pops.items():
        deviation = (pop - target_pop_per_district) / target_pop_per_district * 100
        print(f"  District {dist:2d}: {pop:>10,.0f} ({deviation:+.1f}%)")

    return vtd_gdf

def save_processed_data(vtd_gdf):
    """Save processed VTD data"""
    print("\nSaving processed data...")

    # Select final columns
    final_cols = [
        'vtd_id', 'county', 'district', 'geometry',
        'pop_total', 'pop_vap', 'pop_white', 'pop_black',
        'pop_hispanic', 'pop_asian', 'pop_other',
        'total_votes', 'votes_dem', 'votes_gop',
        'votes_lib', 'votes_grn', 'votes_other'
    ]

    output_gdf = vtd_gdf[final_cols].copy()

    # Rename vtd_id to precinct_id for consistency with script
    output_gdf = output_gdf.rename(columns={'vtd_id': 'precinct_id'})

    # Save as GeoJSON
    output_path = "../data/nc_precincts_processed.geojson"
    output_gdf.to_file(output_path, driver='GeoJSON')

    print(f"✓ Saved to {output_path}")
    print(f"  - {len(output_gdf):,} precincts")
    print(f"  - {output_gdf['pop_total'].sum():,} total population")
    print(f"  - {output_gdf['total_votes'].sum():,} total votes")

    # Print summary statistics
    print("\n" + "="*80)
    print("PROCESSING COMPLETE - SUMMARY STATISTICS")
    print("="*80)

    print(f"\nPrecincts: {len(output_gdf):,}")
    print(f"Total Population: {output_gdf['pop_total'].sum():,}")
    print(f"Voting Age Pop: {output_gdf['pop_vap'].sum():,}")
    print(f"Total Votes Cast: {output_gdf['total_votes'].sum():,}")

    total_votes = output_gdf['total_votes'].sum()
    print(f"\nStatewide Vote Shares:")
    print(f"  Democratic:   {output_gdf['votes_dem'].sum() / total_votes * 100:.2f}%")
    print(f"  Republican:   {output_gdf['votes_gop'].sum() / total_votes * 100:.2f}%")
    print(f"  Libertarian:  {output_gdf['votes_lib'].sum() / total_votes * 100:.2f}%")
    print(f"  Green:        {output_gdf['votes_grn'].sum() / total_votes * 100:.2f}%")

    total_pop = output_gdf['pop_total'].sum()
    print(f"\nStatewide Demographics:")
    print(f"  White:        {output_gdf['pop_white'].sum() / total_pop * 100:.2f}%")
    print(f"  Black:        {output_gdf['pop_black'].sum() / total_pop * 100:.2f}%")
    print(f"  Hispanic:     {output_gdf['pop_hispanic'].sum() / total_pop * 100:.2f}%")
    print(f"  Asian:        {output_gdf['pop_asian'].sum() / total_pop * 100:.2f}%")

    print("\n" + "="*80)
    print("Ready for RCV simulation!")
    print("="*80)

    return output_path

def main():
    """Main preprocessing pipeline"""
    try:
        # Load block data
        gdf = load_block_data()

        # Aggregate to VTDs
        vtd_gdf = aggregate_to_vtds(gdf)

        # Add election results
        vtd_gdf = add_election_results(vtd_gdf)

        # Assign districts
        vtd_gdf = assign_districts(vtd_gdf)

        # Save
        output_path = save_processed_data(vtd_gdf)

        print(f"\n✓ SUCCESS! Processed data saved to: {output_path}")
        print("You can now run the RCV simulation with this data.\n")

    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
