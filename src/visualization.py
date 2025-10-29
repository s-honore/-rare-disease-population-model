"""
Visualization functions for rare disease population modeling.

This module provides plotting functions for:
- Survival curves
- Population prevalence over time
- Geographic distribution
- Age distribution
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from scipy.stats import weibull_min
from pathlib import Path
from typing import Optional, Dict, Any


def create_survival_curves(shape: float = 2.0,
                          scale: float = 40.0,
                          age_range: np.ndarray = np.arange(0, 101),
                          output_dir: Optional[Path] = None) -> go.Figure:
    """
    Create visualization of Weibull survival curves.

    Parameters
    ----------
    shape : float
        Shape parameter of the Weibull distribution
    scale : float
        Scale parameter of the Weibull distribution
    age_range : numpy.ndarray
        Array of ages to evaluate
    output_dir : Path, optional
        Directory to save output

    Returns
    -------
    go.Figure
        Plotly figure object
    """
    # Calculate survival probabilities
    survival_prob = 1 - weibull_min.cdf(age_range, shape, scale=scale)

    # Calculate median and mean survival times
    median_survival = scale * np.log(2) ** (1 / shape)
    mean_survival = scale * np.exp(np.log(2) / shape)

    # Create figure
    fig = go.Figure()

    # Add survival curve
    fig.add_trace(
        go.Scatter(
            x=age_range,
            y=survival_prob,
            name="Survival Probability",
            line=dict(color="blue", width=2)
        )
    )

    # Add vertical lines for median and mean survival
    fig.add_vline(
        x=median_survival,
        line_dash="dash",
        line_color="green",
        annotation_text=f"Median: {median_survival:.1f}",
        annotation_position="top right"
    )

    fig.add_vline(
        x=mean_survival,
        line_dash="dash",
        line_color="purple",
        annotation_text=f"Mean: {mean_survival:.1f}",
        annotation_position="bottom left"
    )

    # Update layout
    fig.update_layout(
        title=f"Weibull Survival Curve (shape={shape}, scale={scale})",
        xaxis_title="Age (years)",
        yaxis_title="Survival Probability",
        showlegend=True,
        template="plotly_white",
        hovermode="x unified"
    )

    # Save if output directory provided
    if output_dir:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        fig.write_html(output_dir / "survival_curves.html")
        fig.write_image(output_dir / "survival_curves.png")

    return fig


def plot_prevalence_over_time(timeline_df: pd.DataFrame,
                              output_dir: Optional[Path] = None) -> go.Figure:
    """
    Plot total prevalence (alive patients) over time.

    Parameters
    ----------
    timeline_df : pd.DataFrame
        Timeline dataframe with year, patient_uuid, alive columns
    output_dir : Path, optional
        Directory to save output

    Returns
    -------
    go.Figure
        Plotly figure object
    """
    # Count alive patients per year
    prevalence = timeline_df[timeline_df['alive'] == True].groupby('year').size().reset_index(name='patients')

    # Create figure
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=prevalence['year'],
        y=prevalence['patients'],
        mode='lines',
        name='Total Prevalence',
        line=dict(color='blue', width=2)
    ))

    fig.update_layout(
        title='Disease Prevalence Over Time',
        xaxis_title='Year',
        yaxis_title='Number of Living Patients',
        template='plotly_white',
        hovermode='x'
    )

    # Save if output directory provided
    if output_dir:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        fig.write_html(output_dir / "prevalence_over_time.html")
        fig.write_image(output_dir / "prevalence_over_time.png")

    return fig


def plot_regional_prevalence(timeline_df: pd.DataFrame,
                             year: int = 2025,
                             output_dir: Optional[Path] = None) -> go.Figure:
    """
    Plot prevalence by region for a specific year.

    Parameters
    ----------
    timeline_df : pd.DataFrame
        Timeline dataframe
    year : int
        Year to analyze
    output_dir : Path, optional
        Directory to save output

    Returns
    -------
    go.Figure
        Plotly figure object
    """
    # Filter for specific year and alive patients
    year_data = timeline_df[
        (timeline_df['year'] == year) &
        (timeline_df['alive'] == True)
    ]

    # Count by region
    regional_counts = year_data.groupby('region').size().reset_index(name='patients')
    regional_counts = regional_counts.sort_values('patients', ascending=True)

    # Create horizontal bar chart
    fig = go.Figure()

    fig.add_trace(go.Bar(
        y=regional_counts['region'],
        x=regional_counts['patients'],
        orientation='h',
        marker=dict(color='lightblue')
    ))

    fig.update_layout(
        title=f'Patient Distribution by Region ({year})',
        xaxis_title='Number of Patients',
        yaxis_title='Region',
        template='plotly_white'
    )

    # Save if output directory provided
    if output_dir:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        fig.write_html(output_dir / f"regional_prevalence_{year}.html")
        fig.write_image(output_dir / f"regional_prevalence_{year}.png")

    return fig


def plot_age_distribution(timeline_df: pd.DataFrame,
                         year: int = 2025,
                         output_dir: Optional[Path] = None) -> go.Figure:
    """
    Plot age distribution of living patients for a specific year.

    Parameters
    ----------
    timeline_df : pd.DataFrame
        Timeline dataframe
    year : int
        Year to analyze
    output_dir : Path, optional
        Directory to save output

    Returns
    -------
    go.Figure
        Plotly figure object
    """
    # Filter for specific year and alive patients
    year_data = timeline_df[
        (timeline_df['year'] == year) &
        (timeline_df['alive'] == True)
    ]

    # Create histogram
    fig = go.Figure()

    fig.add_trace(go.Histogram(
        x=year_data['age'],
        nbinsx=30,
        marker=dict(color='lightblue', line=dict(color='darkblue', width=1))
    ))

    fig.update_layout(
        title=f'Age Distribution of Living Patients ({year})',
        xaxis_title='Age (years)',
        yaxis_title='Number of Patients',
        template='plotly_white'
    )

    # Save if output directory provided
    if output_dir:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        fig.write_html(output_dir / f"age_distribution_{year}.html")
        fig.write_image(output_dir / f"age_distribution_{year}.png")

    return fig


def create_summary_dashboard(timeline_df: pd.DataFrame,
                            config: Dict[str, Any],
                            output_dir: Optional[Path] = None) -> None:
    """
    Create a comprehensive dashboard with multiple visualizations.

    Parameters
    ----------
    timeline_df : pd.DataFrame
        Timeline dataframe
    config : dict
        Disease configuration
    output_dir : Path, optional
        Directory to save outputs
    """
    print("\nGenerating visualizations...")

    # Survival curves
    print("  - Survival curves")
    create_survival_curves(
        shape=config['survival']['shape'],
        scale=config['survival']['scale'],
        output_dir=output_dir
    )

    # Prevalence over time
    print("  - Prevalence over time")
    plot_prevalence_over_time(timeline_df, output_dir=output_dir)

    # Regional distribution
    print("  - Regional distribution")
    plot_regional_prevalence(timeline_df, year=2025, output_dir=output_dir)

    # Age distribution
    print("  - Age distribution")
    plot_age_distribution(timeline_df, year=2025, output_dir=output_dir)

    print("\nVisualization complete!")
