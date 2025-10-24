#!/usr/bin/env python3
"""
================================================================================
FAIR REPRESENTATION ACT - RCV SIMULATION VISUALIZER
Interactive Dashboard for North Carolina RCV Elections
================================================================================

This Streamlit application provides comprehensive visualization and analysis
of Ranked-Choice Voting (RCV) simulation results for North Carolina
congressional elections under the Fair Representation Act of 2025.

Author: Electoral Visualization Engineer
Date: 2025-10-24
================================================================================
"""

import streamlit as st
import pandas as pd
import numpy as np
import geopandas as gpd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import json
from typing import Dict, List, Tuple

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="NC RCV Simulation Dashboard",
    page_icon="🗳️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid #1f77b4;
    }
    .info-box {
        background-color: #e3f2fd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid #2196f3;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #e8f5e9;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid #4caf50;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3e0;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid #ff9800;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# DATA LOADING FUNCTIONS
# ============================================================================

@st.cache_data
def load_district_summary() -> pd.DataFrame:
    """Load district-level summary metrics"""
    path = Path("outputs/rcv_results/district_summary.csv")
    if not path.exists():
        st.error(f"District summary file not found: {path}")
        return pd.DataFrame()
    return pd.read_csv(path)

@st.cache_data
def load_statewide_summary() -> pd.DataFrame:
    """Load statewide summary metrics"""
    path = Path("outputs/rcv_results/statewide_summary.csv")
    if not path.exists():
        st.error(f"Statewide summary file not found: {path}")
        return pd.DataFrame()
    return pd.read_csv(path)

@st.cache_data
def load_district_rounds(district: int) -> pd.DataFrame:
    """Load round-by-round results for a specific district"""
    path = Path(f"outputs/rcv_results/district_{district}_rounds.csv")
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)

@st.cache_data
def load_geodata() -> gpd.GeoDataFrame:
    """Load geographic data if available"""
    path = Path("data/nc_precincts_processed.geojson")
    if not path.exists():
        return None
    try:
        return gpd.read_file(path)
    except Exception as e:
        st.warning(f"Could not load geographic data: {e}")
        return None

def get_all_districts() -> List[int]:
    """Get list of all available districts"""
    district_files = list(Path("outputs/rcv_results").glob("district_*_rounds.csv"))
    districts = []
    for f in district_files:
        try:
            district_num = int(f.stem.split('_')[1])
            districts.append(district_num)
        except:
            continue
    return sorted(districts)

# ============================================================================
# VISUALIZATION FUNCTIONS
# ============================================================================

def create_statewide_metrics_cards(statewide_df: pd.DataFrame):
    """Create metric cards for statewide summary"""
    if statewide_df.empty:
        return
    
    row = statewide_df.iloc[0]
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="🏛️ Total Districts",
            value=int(row['total_districts']),
            help="Number of congressional districts analyzed"
        )
        st.metric(
            label="💺 Total Seats",
            value=int(row['total_seats']),
            help="Total number of representatives elected"
        )
    
    with col2:
        st.metric(
            label="🔵 Democratic Seats",
            value=int(row['total_seats_dem']),
            delta=f"{row['seat_share_dem']:.1f}% of seats",
            help="Total Democratic seats won"
        )
        st.metric(
            label="🔴 Republican Seats",
            value=int(row['total_seats_gop']),
            delta=f"{row['seat_share_gop']:.1f}% of seats",
            help="Total Republican seats won"
        )
    
    with col3:
        prop_score = row['statewide_proportionality']
        prop_status = "✅" if prop_score < 10 else "⚠️" if prop_score < 20 else "❌"
        st.metric(
            label="⚖️ Proportionality Index",
            value=f"{prop_score:.2f}%",
            delta=f"{prop_status} {'Excellent' if prop_score < 10 else 'Good' if prop_score < 20 else 'Needs Improvement'}",
            help="Lower is better. Measures deviation between vote share and seat share."
        )
        st.metric(
            label="♻️ Wasted Vote Rate",
            value=f"{row['avg_wasted_vote_rate']:.2f}%",
            help="Average percentage of votes for eliminated candidates"
        )
    
    with col4:
        st.metric(
            label="👥 Minority Rep Ratio",
            value=f"{row['avg_minority_rep_ratio']:.2f}",
            delta="Above parity" if row['avg_minority_rep_ratio'] > 0.9 else "Below parity",
            help="Ratio of minority seat share to minority population share"
        )
        st.metric(
            label="🔄 Transfer Effectiveness",
            value=f"{row['avg_transfer_effectiveness']:.1f}%",
            help="Percentage of successful ballot transfers"
        )

def create_vote_seat_comparison(statewide_df: pd.DataFrame):
    """Create bar chart comparing vote shares to seat shares"""
    if statewide_df.empty:
        return
    
    row = statewide_df.iloc[0]
    
    # Prepare data
    parties = ['Democratic', 'Republican']
    vote_shares = [row['statewide_vote_dem_pct'], row['statewide_vote_gop_pct']]
    seat_shares = [row['seat_share_dem'], row['seat_share_gop']]
    
    # Create figure
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Vote Share',
        x=parties,
        y=vote_shares,
        marker_color=['#4472C4', '#C5504E'],
        text=[f"{v:.1f}%" for v in vote_shares],
        textposition='auto',
        opacity=0.7
    ))
    
    fig.add_trace(go.Bar(
        name='Seat Share',
        x=parties,
        y=seat_shares,
        marker_color=['#5B9BD5', '#E06666'],
        text=[f"{s:.1f}%" for s in seat_shares],
        textposition='auto',
        opacity=0.9
    ))
    
    fig.update_layout(
        title='Statewide: Vote Share vs Seat Share',
        xaxis_title='Party',
        yaxis_title='Percentage (%)',
        barmode='group',
        height=400,
        hovermode='x unified',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    return fig

def create_district_performance_chart(district_df: pd.DataFrame):
    """Create chart showing district-level proportionality"""
    
    # Sort by proportionality index
    df_sorted = district_df.sort_values('proportionality_index')
    
    fig = go.Figure()
    
    # Color based on proportionality score
    colors = ['#4caf50' if x < 10 else '#ff9800' if x < 20 else '#f44336' 
              for x in df_sorted['proportionality_index']]
    
    fig.add_trace(go.Bar(
        x=df_sorted['district'],
        y=df_sorted['proportionality_index'],
        marker_color=colors,
        text=[f"{v:.1f}%" for v in df_sorted['proportionality_index']],
        textposition='auto',
        hovertemplate='<b>District %{x}</b><br>' +
                      'Proportionality: %{y:.2f}%<br>' +
                      '<extra></extra>'
    ))
    
    # Add threshold lines
    fig.add_hline(y=10, line_dash="dash", line_color="green", 
                  annotation_text="Excellent (< 10%)", annotation_position="right")
    fig.add_hline(y=20, line_dash="dash", line_color="orange",
                  annotation_text="Good (< 20%)", annotation_position="right")
    
    fig.update_layout(
        title='District-Level Proportionality Index',
        xaxis_title='District',
        yaxis_title='Proportionality Index (%)',
        height=400,
        showlegend=False
    )
    
    return fig

def create_party_seats_by_district(district_df: pd.DataFrame):
    """Create stacked bar chart showing party seats by district"""
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Democratic',
        x=district_df['district'],
        y=district_df['seats_dem'],
        marker_color='#4472C4',
        hovertemplate='<b>District %{x}</b><br>' +
                      'Democratic Seats: %{y}<br>' +
                      '<extra></extra>'
    ))
    
    fig.add_trace(go.Bar(
        name='Republican',
        x=district_df['district'],
        y=district_df['seats_gop'],
        marker_color='#C5504E',
        hovertemplate='<b>District %{x}</b><br>' +
                      'Republican Seats: %{y}<br>' +
                      '<extra></extra>'
    ))
    
    fig.update_layout(
        title='Seats Won by Party in Each District',
        xaxis_title='District',
        yaxis_title='Number of Seats',
        barmode='stack',
        height=400,
        hovermode='x unified'
    )
    
    return fig

def create_minority_representation_chart(district_df: pd.DataFrame):
    """Create chart comparing minority VAP to minority winners"""
    
    fig = go.Figure()
    
    # Calculate minority winner percentage
    district_df_copy = district_df.copy()
    district_df_copy['minority_winner_pct'] = (
        district_df_copy['minority_winners'] / district_df_copy['seats'] * 100
    )
    
    fig.add_trace(go.Bar(
        name='Minority VAP %',
        x=district_df_copy['district'],
        y=district_df_copy['minority_vap_pct'],
        marker_color='#70AD47',
        opacity=0.7
    ))
    
    fig.add_trace(go.Bar(
        name='Minority Winners %',
        x=district_df_copy['district'],
        y=district_df_copy['minority_winner_pct'],
        marker_color='#FFC000',
        opacity=0.9
    ))
    
    fig.update_layout(
        title='Minority Representation: Population vs Elected Officials',
        xaxis_title='District',
        yaxis_title='Percentage (%)',
        barmode='group',
        height=400,
        hovermode='x unified'
    )
    
    return fig

def create_vote_transfer_dynamics(rounds_df: pd.DataFrame, district: int):
    """Create interactive line chart showing vote transfers across rounds"""
    
    if rounds_df.empty:
        return None
    
    # Get unique candidates
    candidates = rounds_df['candidate'].unique()
    
    fig = go.Figure()
    
    # Color map for parties
    party_colors = {
        'DEM': '#4472C4',
        'GOP': '#C5504E',
        'LIB': '#FFD966',
        'GRN': '#70AD47',
        'OTH': '#9E9E9E'
    }
    
    for candidate in candidates:
        candidate_data = rounds_df[rounds_df['candidate'] == candidate]
        party = candidate_data['party'].iloc[0]
        
        # Get status for hover info
        final_status = candidate_data['status'].iloc[-1]
        
        fig.add_trace(go.Scatter(
            x=candidate_data['round'],
            y=candidate_data['votes'],
            mode='lines+markers',
            name=candidate,
            line=dict(
                color=party_colors.get(party, '#999999'),
                width=3 if final_status == 'elected' else 2,
                dash='solid' if final_status == 'elected' else 'dash' if final_status == 'eliminated' else 'solid'
            ),
            marker=dict(
                size=8,
                symbol='star' if final_status == 'elected' else 'circle'
            ),
            hovertemplate='<b>%{fullData.name}</b><br>' +
                         'Round %{x}<br>' +
                         'Votes: %{y:,.0f}<br>' +
                         f'Status: {final_status}<br>' +
                         '<extra></extra>'
        ))
    
    # Add quota line if available
    if 'quota' in rounds_df.columns and rounds_df['quota'].notna().any():
        quota = rounds_df['quota'].dropna().iloc[0]
        fig.add_hline(
            y=quota,
            line_dash="dash",
            line_color="red",
            annotation_text=f"Droop Quota: {quota:,.0f}",
            annotation_position="right"
        )
    
    fig.update_layout(
        title=f'District {district} - Vote Transfer Dynamics',
        xaxis_title='Round',
        yaxis_title='Vote Count',
        height=500,
        hovermode='closest',
        legend=dict(
            orientation="v",
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.02
        )
    )
    
    return fig

def create_district_detail_table(district_df: pd.DataFrame, district: int):
    """Create detailed table for a specific district"""
    
    district_data = district_df[district_df['district'] == district].iloc[0]
    
    # Create structured data
    data = {
        'Metric': [
            'Total Ballots Cast',
            'Number of Seats',
            'Democratic Vote Share',
            'Republican Vote Share',
            'Libertarian Vote Share',
            'Green Vote Share',
            'Democratic Seats Won',
            'Republican Seats Won',
            'Proportionality Index',
            'Minority VAP %',
            'Minority Winners',
            'Minority Rep Ratio',
            'Wasted Vote Rate',
            'Transfer Effectiveness',
            'Total Rounds'
        ],
        'Value': [
            f"{int(district_data['total_ballots']):,}",
            f"{int(district_data['seats'])}",
            f"{district_data['votes_dem_pct']:.2f}%",
            f"{district_data['votes_gop_pct']:.2f}%",
            f"{district_data['votes_lib_pct']:.2f}%",
            f"{district_data['votes_grn_pct']:.2f}%",
            f"{int(district_data['seats_dem'])}",
            f"{int(district_data['seats_gop'])}",
            f"{district_data['proportionality_index']:.2f}%",
            f"{district_data['minority_vap_pct']:.2f}%",
            f"{int(district_data['minority_winners'])}",
            f"{district_data['minority_rep_ratio']:.2f}",
            f"{district_data['wasted_vote_rate']:.2f}%",
            f"{district_data['transfer_effectiveness']:.2f}%",
            f"{int(district_data['total_rounds'])}"
        ]
    }
    
    return pd.DataFrame(data)

def create_round_by_round_table(rounds_df: pd.DataFrame, selected_round: int):
    """Create table for a specific round"""
    
    if rounds_df.empty:
        return pd.DataFrame()
    
    round_data = rounds_df[rounds_df['round'] == selected_round].copy()
    round_data = round_data.sort_values('votes', ascending=False)
    
    # Format for display
    display_df = round_data[['candidate', 'party', 'votes', 'status']].copy()
    display_df['votes'] = display_df['votes'].apply(lambda x: f"{x:,.0f}")
    display_df.columns = ['Candidate', 'Party', 'Votes', 'Status']
    
    return display_df

def create_geographic_map(geodata: gpd.GeoDataFrame, district_df: pd.DataFrame):
    """Create choropleth map of districts"""
    
    if geodata is None or geodata.empty:
        st.warning("Geographic data not available for mapping")
        return None
    
    # Aggregate by district
    district_geo = geodata.dissolve(by='district', aggfunc='sum')
    district_geo = district_geo.reset_index()
    
    # Merge with results
    map_data = district_geo.merge(
        district_df[['district', 'proportionality_index', 'seats_dem', 'seats_gop']], 
        on='district',
        how='left'
    )
    
    # Create winner column
    map_data['majority_party'] = map_data.apply(
        lambda row: 'Democratic' if row['seats_dem'] > row['seats_gop'] else 'Republican',
        axis=1
    )
    
    # Convert to WGS84 for plotting
    map_data = map_data.to_crs(epsg=4326)
    
    # Create figure
    fig = px.choropleth_mapbox(
        map_data,
        geojson=map_data.geometry,
        locations=map_data.index,
        color='proportionality_index',
        hover_name='district',
        hover_data={
            'proportionality_index': ':.2f',
            'seats_dem': True,
            'seats_gop': True,
            'majority_party': True
        },
        color_continuous_scale='RdYlGn_r',
        mapbox_style='carto-positron',
        center={'lat': 35.5, 'lon': -79.0},
        zoom=5.5,
        opacity=0.7,
        labels={'proportionality_index': 'Proportionality Index'}
    )
    
    fig.update_layout(
        title='District Proportionality Map',
        height=600,
        margin={"r":0,"t":30,"l":0,"b":0}
    )
    
    return fig

def create_scatter_votes_vs_seats(district_df: pd.DataFrame):
    """Create scatter plot comparing vote percentage to seat percentage"""
    
    # Calculate seat percentages
    df = district_df.copy()
    df['dem_seat_pct'] = (df['seats_dem'] / df['seats']) * 100
    df['gop_seat_pct'] = (df['seats_gop'] / df['seats']) * 100
    
    fig = go.Figure()
    
    # Add perfect proportionality line
    fig.add_trace(go.Scatter(
        x=[0, 100],
        y=[0, 100],
        mode='lines',
        name='Perfect Proportionality',
        line=dict(color='gray', dash='dash'),
        showlegend=True
    ))
    
    # Democratic data points
    fig.add_trace(go.Scatter(
        x=df['votes_dem_pct'],
        y=df['dem_seat_pct'],
        mode='markers',
        name='Democratic',
        marker=dict(size=12, color='#4472C4', symbol='circle'),
        text=df['district'],
        hovertemplate='<b>District %{text}</b><br>' +
                      'Vote %: %{x:.1f}%<br>' +
                      'Seat %: %{y:.1f}%<br>' +
                      '<extra></extra>'
    ))
    
    # Republican data points
    fig.add_trace(go.Scatter(
        x=df['votes_gop_pct'],
        y=df['gop_seat_pct'],
        mode='markers',
        name='Republican',
        marker=dict(size=12, color='#C5504E', symbol='square'),
        text=df['district'],
        hovertemplate='<b>District %{text}</b><br>' +
                      'Vote %: %{x:.1f}%<br>' +
                      'Seat %: %{y:.1f}%<br>' +
                      '<extra></extra>'
    ))
    
    fig.update_layout(
        title='Vote Share vs Seat Share by District',
        xaxis_title='Vote Share (%)',
        yaxis_title='Seat Share (%)',
        height=500,
        hovermode='closest'
    )
    
    return fig

# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """Main application function"""
    
    # Header
    st.markdown('<div class="main-header">🗳️ Fair Representation Act<br/>RCV Simulation Dashboard</div>', 
                unsafe_allow_html=True)
    st.markdown("---")
    
    # Load data
    district_df = load_district_summary()
    statewide_df = load_statewide_summary()
    geodata = load_geodata()
    
    if district_df.empty or statewide_df.empty:
        st.error("⚠️ Required data files not found. Please run the simulation first.")
        st.info("Run: `python scripts/rcv_simulation.py` to generate results")
        return
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Select View",
        [
            "📊 Dashboard",
            "🏛️ District Analysis",
            "🔄 Vote Transfer Dynamics",
            "⚖️ Proportionality & Fairness",
            "👥 Minority Representation",
            "🗺️ Geographic View",
            "📋 Detailed Data"
        ]
    )
    
    # ========================================================================
    # PAGE 1: DASHBOARD
    # ========================================================================
    
    if page == "📊 Dashboard":
        st.markdown('<div class="sub-header">Statewide Overview</div>', unsafe_allow_html=True)
        
        # Info box
        st.markdown("""
        <div class="info-box">
        <b>About This Simulation</b><br/>
        This dashboard presents results from a Ranked-Choice Voting (RCV) simulation implementing 
        <b>Title I of the Fair Representation Act of 2025</b> for North Carolina's 14 congressional 
        districts using real 2020 Census data.
        </div>
        """, unsafe_allow_html=True)
        
        # Key metrics
        create_statewide_metrics_cards(statewide_df)
        
        st.markdown("---")
        
        # Main charts
        col1, col2 = st.columns(2)
        
        with col1:
            fig = create_vote_seat_comparison(statewide_df)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = create_party_seats_by_district(district_df)
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Proportionality chart
        fig = create_district_performance_chart(district_df)
        st.plotly_chart(fig, use_container_width=True)
        
        # Evaluation
        prop_index = statewide_df.iloc[0]['statewide_proportionality']
        if prop_index < 10:
            st.markdown("""
            <div class="success-box">
            ✅ <b>Excellent Proportional Representation Achieved!</b><br/>
            The statewide proportionality index of {:.2f}% indicates highly proportional representation, 
            well below the 10% target for multi-member RCV systems.
            </div>
            """.format(prop_index), unsafe_allow_html=True)
        elif prop_index < 20:
            st.markdown("""
            <div class="warning-box">
            ⚠️ <b>Good Proportional Representation</b><br/>
            The statewide proportionality index of {:.2f}% shows good proportionality, 
            though there is room for improvement.
            </div>
            """.format(prop_index), unsafe_allow_html=True)
        
        # Summary table
        st.markdown('<div class="sub-header">District Summary</div>', unsafe_allow_html=True)
        
        display_cols = [
            'district', 'total_ballots', 'votes_dem_pct', 'votes_gop_pct',
            'seats_dem', 'seats_gop', 'proportionality_index', 'minority_rep_ratio'
        ]
        summary_table = district_df[display_cols].copy()
        summary_table.columns = [
            'District', 'Total Ballots', 'Dem Vote %', 'GOP Vote %',
            'Dem Seats', 'GOP Seats', 'Prop Index', 'Minority Rep Ratio'
        ]
        
        # Format numbers
        summary_table['Total Ballots'] = summary_table['Total Ballots'].apply(lambda x: f"{int(x):,}")
        summary_table['Dem Vote %'] = summary_table['Dem Vote %'].apply(lambda x: f"{x:.1f}%")
        summary_table['GOP Vote %'] = summary_table['GOP Vote %'].apply(lambda x: f"{x:.1f}%")
        summary_table['Prop Index'] = summary_table['Prop Index'].apply(lambda x: f"{x:.1f}%")
        summary_table['Minority Rep Ratio'] = summary_table['Minority Rep Ratio'].apply(lambda x: f"{x:.2f}")
        
        st.dataframe(summary_table, use_container_width=True, height=400)
    
    # ========================================================================
    # PAGE 2: DISTRICT ANALYSIS
    # ========================================================================
    
    elif page == "🏛️ District Analysis":
        st.markdown('<div class="sub-header">District-Level Analysis</div>', unsafe_allow_html=True)
        
        # District selector
        districts = get_all_districts()
        selected_district = st.selectbox("Select District", districts, index=0)
        
        st.markdown(f"### District {selected_district} Detailed Results")
        
        # Load district rounds data
        rounds_df = load_district_rounds(selected_district)
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            # District details table
            detail_table = create_district_detail_table(district_df, selected_district)
            st.markdown("#### Key Metrics")
            st.dataframe(detail_table, use_container_width=True, hide_index=True)
        
        with col2:
            # Winners and vote shares
            district_data = district_df[district_df['district'] == selected_district].iloc[0]
            
            st.markdown("#### Election Results")
            
            # Create results display
            results_data = {
                'Party': ['Democratic', 'Republican', 'Libertarian', 'Green'],
                'First-Pref Votes': [
                    f"{district_data['votes_dem_pct']:.1f}%",
                    f"{district_data['votes_gop_pct']:.1f}%",
                    f"{district_data['votes_lib_pct']:.1f}%",
                    f"{district_data['votes_grn_pct']:.1f}%"
                ],
                'Seats Won': [
                    int(district_data['seats_dem']),
                    int(district_data['seats_gop']),
                    int(district_data['seats_lib']),
                    int(district_data['seats_grn'])
                ]
            }
            results_df = pd.DataFrame(results_data)
            st.dataframe(results_df, use_container_width=True, hide_index=True)
            
            # Winner pattern
            dem_seats = int(district_data['seats_dem'])
            gop_seats = int(district_data['seats_gop'])
            
            if dem_seats > gop_seats:
                st.success(f"✅ **Democratic Majority**: {dem_seats} DEM, {gop_seats} GOP")
            elif gop_seats > dem_seats:
                st.info(f"🔵 **Republican Majority**: {gop_seats} GOP, {dem_seats} DEM")
            else:
                st.warning(f"⚖️ **Tied**: {dem_seats} DEM, {gop_seats} GOP")
        
        st.markdown("---")
        
        # Comparison charts
        st.markdown("#### Comparison with Other Districts")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Proportionality comparison
            fig = go.Figure()
            
            colors = ['lightgreen' if d == selected_district else 'lightgray' 
                     for d in district_df['district']]
            
            fig.add_trace(go.Bar(
                x=district_df['district'],
                y=district_df['proportionality_index'],
                marker_color=colors,
                text=[f"{v:.1f}%" for v in district_df['proportionality_index']],
                textposition='auto'
            ))
            
            fig.update_layout(
                title=f'Proportionality Index - District {selected_district} Highlighted',
                xaxis_title='District',
                yaxis_title='Proportionality Index (%)',
                height=350,
                showlegend=False
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Minority representation comparison
            fig = go.Figure()
            
            colors = ['lightcoral' if d == selected_district else 'lightgray' 
                     for d in district_df['district']]
            
            fig.add_trace(go.Bar(
                x=district_df['district'],
                y=district_df['minority_rep_ratio'],
                marker_color=colors,
                text=[f"{v:.2f}" for v in district_df['minority_rep_ratio']],
                textposition='auto'
            ))
            
            fig.add_hline(y=1.0, line_dash="dash", line_color="red",
                         annotation_text="Parity (1.0)")
            
            fig.update_layout(
                title=f'Minority Rep Ratio - District {selected_district} Highlighted',
                xaxis_title='District',
                yaxis_title='Minority Rep Ratio',
                height=350,
                showlegend=False
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    # ========================================================================
    # PAGE 3: VOTE TRANSFER DYNAMICS
    # ========================================================================
    
    elif page == "🔄 Vote Transfer Dynamics":
        st.markdown('<div class="sub-header">Vote Transfer Dynamics</div>', unsafe_allow_html=True)
        
        st.markdown("""
        This view shows how votes transferred between candidates across elimination rounds 
        in the Single Transferable Vote (STV) tabulation process.
        """)
        
        # District selector
        districts = get_all_districts()
        selected_district = st.selectbox("Select District", districts, index=0)
        
        # Load rounds data
        rounds_df = load_district_rounds(selected_district)
        
        if not rounds_df.empty:
            # Transfer dynamics chart
            fig = create_vote_transfer_dynamics(rounds_df, selected_district)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            
            st.markdown("---")
            st.markdown("#### Round-by-Round Breakdown")
            
            # Round selector
            total_rounds = int(rounds_df['round'].max())
            selected_round = st.slider("Select Round", 1, total_rounds, 1)
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                # Round table
                round_table = create_round_by_round_table(rounds_df, selected_round)
                st.dataframe(round_table, use_container_width=True, hide_index=True)
            
            with col2:
                # Round action
                round_data = rounds_df[rounds_df['round'] == selected_round]
                if not round_data.empty:
                    action = round_data['action'].iloc[0]
                    st.markdown("**Round Action:**")
                    st.info(action)
                    
                    # Show quota
                    if 'quota' in round_data.columns:
                        quota = round_data['quota'].dropna()
                        if not quota.empty:
                            st.metric("Droop Quota", f"{int(quota.iloc[0]):,}")
            
            # Download rounds data
            st.markdown("---")
            csv = rounds_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Round Data (CSV)",
                data=csv,
                file_name=f"district_{selected_district}_rounds.csv",
                mime="text/csv"
            )
        else:
            st.warning(f"No round data available for District {selected_district}")
    
    # ========================================================================
    # PAGE 4: PROPORTIONALITY & FAIRNESS
    # ========================================================================
    
    elif page == "⚖️ Proportionality & Fairness":
        st.markdown('<div class="sub-header">Proportionality & Fairness Analysis</div>', unsafe_allow_html=True)
        
        st.markdown("""
        This page analyzes how well the RCV system achieved proportional representation,
        comparing vote shares to seat shares at both the district and statewide levels.
        """)
        
        # Statewide proportionality
        row = statewide_df.iloc[0]
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Statewide Proportionality",
                f"{row['statewide_proportionality']:.2f}%",
                help="Lower is better"
            )
        
        with col2:
            vote_gap = abs(row['statewide_vote_dem_pct'] - row['seat_share_dem'])
            st.metric(
                "Democratic Vote-Seat Gap",
                f"{vote_gap:.2f}%"
            )
        
        with col3:
            vote_gap = abs(row['statewide_vote_gop_pct'] - row['seat_share_gop'])
            st.metric(
                "Republican Vote-Seat Gap",
                f"{vote_gap:.2f}%"
            )
        
        st.markdown("---")
        
        # Scatter plot
        fig = create_scatter_votes_vs_seats(district_df)
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("""
        **Interpretation:** Points closer to the diagonal line indicate better proportionality. 
        Distances from the line show how much a party's seat share differs from its vote share.
        """)
        
        st.markdown("---")
        
        # District-level comparison
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Democratic Performance by District")
            
            df_dem = district_df[['district', 'votes_dem_pct', 'seats_dem', 'seats']].copy()
            df_dem['seat_pct'] = (df_dem['seats_dem'] / df_dem['seats']) * 100
            df_dem['gap'] = df_dem['seat_pct'] - df_dem['votes_dem_pct']
            
            fig = go.Figure()
            
            colors = ['green' if gap >= 0 else 'red' for gap in df_dem['gap']]
            
            fig.add_trace(go.Bar(
                x=df_dem['district'],
                y=df_dem['gap'],
                marker_color=colors,
                text=[f"{gap:+.1f}%" for gap in df_dem['gap']],
                textposition='auto'
            ))
            
            fig.add_hline(y=0, line_color="black", line_width=1)
            
            fig.update_layout(
                title='Democratic Seat-Vote Gap by District',
                xaxis_title='District',
                yaxis_title='Gap (Seat % - Vote %)',
                height=400,
                showlegend=False
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### Republican Performance by District")
            
            df_gop = district_df[['district', 'votes_gop_pct', 'seats_gop', 'seats']].copy()
            df_gop['seat_pct'] = (df_gop['seats_gop'] / df_gop['seats']) * 100
            df_gop['gap'] = df_gop['seat_pct'] - df_gop['votes_gop_pct']
            
            fig = go.Figure()
            
            colors = ['green' if gap >= 0 else 'red' for gap in df_gop['gap']]
            
            fig.add_trace(go.Bar(
                x=df_gop['district'],
                y=df_gop['gap'],
                marker_color=colors,
                text=[f"{gap:+.1f}%" for gap in df_gop['gap']],
                textposition='auto'
            ))
            
            fig.add_hline(y=0, line_color="black", line_width=1)
            
            fig.update_layout(
                title='Republican Seat-Vote Gap by District',
                xaxis_title='District',
                yaxis_title='Gap (Seat % - Vote %)',
                height=400,
                showlegend=False
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Proportionality index distribution
        st.markdown("---")
        st.markdown("#### Proportionality Index Distribution")
        
        fig = go.Figure()
        
        fig.add_trace(go.Histogram(
            x=district_df['proportionality_index'],
            nbinsx=10,
            marker_color='steelblue',
            opacity=0.7
        ))
        
        fig.add_vline(x=10, line_dash="dash", line_color="green",
                     annotation_text="Excellent (<10%)")
        fig.add_vline(x=20, line_dash="dash", line_color="orange",
                     annotation_text="Good (<20%)")
        
        fig.update_layout(
            title='Distribution of Proportionality Index Across Districts',
            xaxis_title='Proportionality Index (%)',
            yaxis_title='Number of Districts',
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # ========================================================================
    # PAGE 5: MINORITY REPRESENTATION
    # ========================================================================
    
    elif page == "👥 Minority Representation":
        st.markdown('<div class="sub-header">Minority Representation Analysis</div>', unsafe_allow_html=True)
        
        st.markdown("""
        This page examines how well the RCV system represents minority communities,
        comparing the percentage of minority voters to the percentage of minority representatives elected.
        """)
        
        # Summary metrics
        row = statewide_df.iloc[0]
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Avg Minority Rep Ratio",
                f"{row['avg_minority_rep_ratio']:.2f}",
                delta="Above parity" if row['avg_minority_rep_ratio'] > 1.0 else "Below parity",
                help="Ratio > 1.0 means minority communities are over-represented relative to population"
            )
        
        with col2:
            # Calculate average minority VAP
            avg_minority_vap = district_df['minority_vap_pct'].mean()
            st.metric(
                "Avg Minority VAP %",
                f"{avg_minority_vap:.1f}%",
                help="Average percentage of minority voting-age population across districts"
            )
        
        with col3:
            # Calculate average minority winners percentage
            avg_minority_winners_pct = (district_df['minority_winners'].sum() / 
                                       district_df['seats'].sum() * 100)
            st.metric(
                "Avg Minority Winners %",
                f"{avg_minority_winners_pct:.1f}%",
                help="Percentage of seats won by minority candidates"
            )
        
        st.markdown("---")
        
        # Main chart
        fig = create_minority_representation_chart(district_df)
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Representation ratio by district
        st.markdown("#### Minority Representation Ratio by District")
        
        fig = go.Figure()
        
        colors = ['green' if ratio >= 1.0 else 'orange' if ratio >= 0.75 else 'red'
                 for ratio in district_df['minority_rep_ratio']]
        
        fig.add_trace(go.Bar(
            x=district_df['district'],
            y=district_df['minority_rep_ratio'],
            marker_color=colors,
            text=[f"{r:.2f}" for r in district_df['minority_rep_ratio']],
            textposition='auto'
        ))
        
        fig.add_hline(y=1.0, line_dash="dash", line_color="black",
                     annotation_text="Parity (1.0)")
        fig.add_hline(y=0.75, line_dash="dash", line_color="orange",
                     annotation_text="75% of Parity")
        
        fig.update_layout(
            title='Minority Representation Ratio by District',
            xaxis_title='District',
            yaxis_title='Representation Ratio',
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("""
        **Interpretation:**
        - **Ratio = 1.0**: Perfect proportional representation
        - **Ratio > 1.0**: Minority communities over-represented (green)
        - **Ratio 0.75-1.0**: Good representation (orange)
        - **Ratio < 0.75**: Under-representation (red)
        """)
        
        st.markdown("---")
        
        # Detailed table
        st.markdown("#### Detailed Minority Representation by District")
        
        minority_table = district_df[[
            'district', 'minority_vap_pct', 'minority_winners', 
            'seats', 'minority_rep_ratio'
        ]].copy()
        
        minority_table['minority_winner_pct'] = (
            minority_table['minority_winners'] / minority_table['seats'] * 100
        )
        
        minority_table.columns = [
            'District', 'Minority VAP %', 'Minority Winners', 
            'Total Seats', 'Rep Ratio', 'Minority Winner %'
        ]
        
        # Format
        minority_table['Minority VAP %'] = minority_table['Minority VAP %'].apply(lambda x: f"{x:.1f}%")
        minority_table['Rep Ratio'] = minority_table['Rep Ratio'].apply(lambda x: f"{x:.2f}")
        minority_table['Minority Winner %'] = minority_table['Minority Winner %'].apply(lambda x: f"{x:.1f}%")
        
        st.dataframe(minority_table, use_container_width=True, hide_index=True)
    
    # ========================================================================
    # PAGE 6: GEOGRAPHIC VIEW
    # ========================================================================
    
    elif page == "🗺️ Geographic View":
        st.markdown('<div class="sub-header">Geographic Visualization</div>', unsafe_allow_html=True)
        
        if geodata is not None and not geodata.empty:
            st.markdown("#### District Map - Proportionality Index")
            
            fig = create_geographic_map(geodata, district_df)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            
            st.markdown("---")
            
            # Alternative views
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### Districts by Democratic Seats")
                
                # Simple bar chart
                fig = go.Figure()
                
                fig.add_trace(go.Bar(
                    x=district_df['district'],
                    y=district_df['seats_dem'],
                    marker_color='#4472C4',
                    text=district_df['seats_dem'],
                    textposition='auto'
                ))
                
                fig.update_layout(
                    xaxis_title='District',
                    yaxis_title='Democratic Seats',
                    height=350
                )
                
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.markdown("#### Districts by Republican Seats")
                
                fig = go.Figure()
                
                fig.add_trace(go.Bar(
                    x=district_df['district'],
                    y=district_df['seats_gop'],
                    marker_color='#C5504E',
                    text=district_df['seats_gop'],
                    textposition='auto'
                ))
                
                fig.update_layout(
                    xaxis_title='District',
                    yaxis_title='Republican Seats',
                    height=350
                )
                
                st.plotly_chart(fig, use_container_width=True)
            
            st.markdown("---")
            st.markdown("#### Demographic Distribution")
            
            # Aggregate demographic data
            if all(col in geodata.columns for col in ['pop_black', 'pop_hispanic', 'pop_white', 'pop_total']):
                demo_by_district = geodata.groupby('district').agg({
                    'pop_black': 'sum',
                    'pop_hispanic': 'sum',
                    'pop_white': 'sum',
                    'pop_total': 'sum'
                }).reset_index()
                
                demo_by_district['black_pct'] = (demo_by_district['pop_black'] / 
                                                 demo_by_district['pop_total'] * 100)
                demo_by_district['hispanic_pct'] = (demo_by_district['pop_hispanic'] / 
                                                    demo_by_district['pop_total'] * 100)
                demo_by_district['white_pct'] = (demo_by_district['pop_white'] / 
                                                 demo_by_district['pop_total'] * 100)
                
                fig = go.Figure()
                
                fig.add_trace(go.Bar(
                    name='White',
                    x=demo_by_district['district'],
                    y=demo_by_district['white_pct'],
                    marker_color='lightblue'
                ))
                
                fig.add_trace(go.Bar(
                    name='Black',
                    x=demo_by_district['district'],
                    y=demo_by_district['black_pct'],
                    marker_color='lightcoral'
                ))
                
                fig.add_trace(go.Bar(
                    name='Hispanic',
                    x=demo_by_district['district'],
                    y=demo_by_district['hispanic_pct'],
                    marker_color='lightgreen'
                ))
                
                fig.update_layout(
                    title='Demographic Composition by District',
                    xaxis_title='District',
                    yaxis_title='Percentage (%)',
                    barmode='stack',
                    height=400
                )
                
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("Geographic data not available. Run preprocessing script to generate geographic data.")
            st.info("The simulation can still analyze results without geographic visualization.")
    
    # ========================================================================
    # PAGE 7: DETAILED DATA
    # ========================================================================
    
    elif page == "📋 Detailed Data":
        st.markdown('<div class="sub-header">Detailed Data Tables</div>', unsafe_allow_html=True)
        
        # Tab selection
        tab1, tab2, tab3 = st.tabs(["District Summary", "Statewide Summary", "Round-by-Round Data"])
        
        with tab1:
            st.markdown("### District-Level Summary")
            st.markdown("Complete metrics for all districts")
            
            st.dataframe(district_df, use_container_width=True, height=500)
            
            # Download button
            csv = district_df.to_csv(index=False)
            st.download_button(
                label="📥 Download District Summary (CSV)",
                data=csv,
                file_name="district_summary.csv",
                mime="text/csv"
            )
        
        with tab2:
            st.markdown("### Statewide Summary")
            st.markdown("Aggregate metrics across all districts")
            
            # Transpose for better display
            statewide_display = statewide_df.T
            statewide_display.columns = ['Value']
            statewide_display.index.name = 'Metric'
            
            st.dataframe(statewide_display, use_container_width=True)
            
            # Download button
            csv = statewide_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Statewide Summary (CSV)",
                data=csv,
                file_name="statewide_summary.csv",
                mime="text/csv"
            )
        
        with tab3:
            st.markdown("### Round-by-Round Tabulation Data")
            
            # District selector
            districts = get_all_districts()
            selected_district = st.selectbox("Select District for Round Data", districts, index=0)
            
            rounds_df = load_district_rounds(selected_district)
            
            if not rounds_df.empty:
                st.dataframe(rounds_df, use_container_width=True, height=500)
                
                # Download button
                csv = rounds_df.to_csv(index=False)
                st.download_button(
                    label=f"📥 Download District {selected_district} Rounds (CSV)",
                    data=csv,
                    file_name=f"district_{selected_district}_rounds.csv",
                    mime="text/csv"
                )
            else:
                st.warning(f"No round data available for District {selected_district}")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; font-size: 0.9rem;">
    <b>Fair Representation Act RCV Simulation Dashboard</b><br/>
    Implementing Title I of the Fair Representation Act of 2025<br/>
    Built with Streamlit | Data: North Carolina 2020 Census
    </div>
    """, unsafe_allow_html=True)

# ============================================================================
# RUN APPLICATION
# ============================================================================

if __name__ == "__main__":
    main()

