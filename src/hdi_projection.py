"""
Human Development Index (HDI) projection and analysis.

This module provides functionality for:
- HDI trend visualization
- Regional HDI analysis
- Detection probability modeling based on healthcare capacity
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from typing import Optional


def plot_hdi_trends(population_df: pd.DataFrame,
                   output_dir: Optional[Path] = None,
                   save_format: str = "both") -> go.Figure:
    """
    Create visualization of HDI trends by region over time.

    Parameters
    ----------
    population_df : pd.DataFrame
        Population dataframe with 'region', 'Year', and 'projected_hdi' columns
    output_dir : Path, optional
        Directory to save output files
    save_format : str
        Format to save: "png", "html", or "both"

    Returns
    -------
    go.Figure
        Plotly figure object
    """
    # Calculate mean HDI by region and year
    hdi_trends = population_df.groupby(['region', 'Year'])['projected_hdi'].mean().reset_index()

    # Create the plot
    fig = px.line(hdi_trends,
                  x='Year',
                  y='projected_hdi',
                  color='region',
                  title='HDI Trends by Region (1950-2060)',
                  labels={'projected_hdi': 'Human Development Index (HDI)',
                         'Year': 'Year',
                         'region': 'Region'})

    # Update layout
    fig.update_layout(
        xaxis_title='Year',
        yaxis_title='Human Development Index (HDI)',
        yaxis_range=[0, 1],
        legend_title='Region',
        template='plotly_white',
        hovermode='x unified'
    )

    # Add a vertical line at disease discovery (if applicable)
    # This is handled in the main workflow

    # Save the figure
    if output_dir:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        if save_format in ["html", "both"]:
            fig.write_html(output_dir / "hdi_trends.html")

        if save_format in ["png", "both"]:
            fig.write_image(output_dir / "hdi_trends.png")

    return fig


def analyze_hdi_by_region(population_df: pd.DataFrame,
                         year: int = 2025) -> pd.DataFrame:
    """
    Analyze HDI statistics by region for a specific year.

    Parameters
    ----------
    population_df : pd.DataFrame
        Population dataframe
    year : int
        Year to analyze

    Returns
    -------
    pd.DataFrame
        Regional HDI statistics
    """
    year_data = population_df[population_df['Year'] == year]

    regional_stats = year_data.groupby('region')['projected_hdi'].agg([
        ('mean_hdi', 'mean'),
        ('median_hdi', 'median'),
        ('min_hdi', 'min'),
        ('max_hdi', 'max'),
        ('std_hdi', 'std'),
        ('n_countries', 'count')
    ]).reset_index()

    return regional_stats


def plot_detection_probability(hdi_values: pd.Series,
                               output_dir: Optional[Path] = None) -> go.Figure:
    """
    Visualize the relationship between HDI and detection probability.

    Parameters
    ----------
    hdi_values : pd.Series
        Series of HDI values
    output_dir : Path, optional
        Directory to save output

    Returns
    -------
    go.Figure
        Plotly figure
    """
    import numpy as np

    # Create HDI range
    hdi_range = np.linspace(0, 1, 100)

    # Calculate detection probability
    # Zero-inflation probability = 1 - HDI
    # Detection probability = 1 - zero_inflation = HDI
    detection_prob = hdi_range

    # Also show the HDI multiplier effect
    detection_multiplier = 1.0 + hdi_range

    # Create figure with dual y-axis
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=hdi_range,
        y=detection_prob,
        name='Detection Probability',
        line=dict(color='blue', width=2)
    ))

    fig.add_trace(go.Scatter(
        x=hdi_range,
        y=detection_multiplier,
        name='Detection Multiplier',
        yaxis='y2',
        line=dict(color='red', width=2, dash='dash')
    ))

    fig.update_layout(
        title='HDI Impact on Disease Detection',
        xaxis_title='Human Development Index (HDI)',
        yaxis_title='Detection Probability',
        yaxis2=dict(
            title='Detection Multiplier',
            overlaying='y',
            side='right'
        ),
        template='plotly_white',
        hovermode='x'
    )

    if output_dir:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        fig.write_html(output_dir / "detection_probability.html")
        fig.write_image(output_dir / "detection_probability.png")

    return fig


def create_hdi_discovery_figure(population_df: pd.DataFrame,
                                discovery_year: int,
                                output_dir: Optional[Path] = None) -> go.Figure:
    """
    Create HDI trends plot with disease discovery marker.

    Parameters
    ----------
    population_df : pd.DataFrame
        Population dataframe
    discovery_year : int
        Year when disease was discovered
    output_dir : Path, optional
        Directory to save output

    Returns
    -------
    go.Figure
        Plotly figure with discovery marker
    """
    fig = plot_hdi_trends(population_df, output_dir=None, save_format="none")

    # Add vertical line at discovery year
    fig.add_vline(
        x=discovery_year,
        line_dash="dash",
        line_color="red",
        annotation_text=f"Disease Discovery ({discovery_year})",
        annotation_position="top right"
    )

    if output_dir:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        fig.write_html(output_dir / "hdi_trends_with_discovery.html")
        fig.write_image(output_dir / "hdi_trends_with_discovery.png")

    return fig
