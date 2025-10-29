"""
Disease case simulation using Zero-Inflated Poisson (ZIP) distribution.

This module implements the case generation model that accounts for:
- Base incidence rates
- Underreporting in countries with lower healthcare capacity (HDI)
- Geographic and temporal variation in detection
"""

import numpy as np
import pandas as pd
from typing import Dict, Any


class CaseSimulator:
    """
    Simulates disease cases using Zero-Inflated Poisson distribution.

    The ZIP model accounts for:
    1. Structural zeros (countries with no diagnostic capacity)
    2. Sampling zeros (countries that happen to have no cases this year)
    3. HDI-based detection probability
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the case simulator.

        Parameters
        ----------
        config : dict
            Disease configuration dictionary
        """
        self.incidence_rate = config['disease']['incidence_rate']
        self.discovery_year = config['disease'].get('discovery_year', 0)
        self.hdi_impact = config['detection']['hdi_impact']

    def simulate_cases(self, population_df: pd.DataFrame) -> pd.DataFrame:
        """
        Simulate disease cases for all country-years in the dataset.

        Parameters
        ----------
        population_df : pd.DataFrame
            Population dataframe with columns: Year, ISO3 Alpha-code, 0 (births), projected_hdi

        Returns
        -------
        pd.DataFrame
            Population dataframe with added 'simulated_cases' column
        """
        print("Simulating disease cases...")

        df = population_df.copy()

        # Apply ZIP model to each row
        df['simulated_cases'] = df.apply(
            lambda row: self._simulate_cases_for_row(row),
            axis=1
        )

        total_cases = df['simulated_cases'].sum()
        print(f"  Total cases simulated: {total_cases:,}")

        # Print regional breakdown
        regional_cases = df.groupby('region')['simulated_cases'].sum()
        print("\n  Cases by region:")
        for region, cases in regional_cases.items():
            print(f"    {region}: {cases:,}")

        return df

    def _simulate_cases_for_row(self, row: pd.Series) -> int:
        """
        Simulate cases for a single country-year using Zero-Inflated Poisson.

        Parameters
        ----------
        row : pd.Series
            Row containing Year, births (column 0), and projected_hdi

        Returns
        -------
        int
            Number of simulated cases
        """
        year = int(row['Year'])

        # Get newborn population (column name is 0)
        pop_age0 = row.get(0, 0) * 1000  # Convert thousands to actual count
        if pd.isna(pop_age0) or pop_age0 <= 0:
            return 0

        # Before disease discovery => no cases
        if year < self.discovery_year:
            return 0

        # Get HDI for this country-year
        hdi_current = row['projected_hdi']

        # Calculate zero-inflation probability
        # Higher HDI => lower probability of structural zero (better detection)
        zero_infl_prob = 1.0 - hdi_current
        zero_infl_prob = max(0.0, min(1.0, zero_infl_prob))

        # Check for structural zero
        if np.random.random() < zero_infl_prob:
            return 0

        # Calculate expected cases with HDI adjustment
        # Higher HDI => better detection => higher effective incidence
        if self.hdi_impact:
            detection_multiplier = 1.0 + hdi_current
        else:
            detection_multiplier = 1.0

        expected_cases = pop_age0 * self.incidence_rate * detection_multiplier

        # Sample from Poisson distribution
        cases = np.random.poisson(expected_cases)

        return cases


def analyze_case_distribution(simulated_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Analyze the distribution of simulated cases.

    Parameters
    ----------
    simulated_df : pd.DataFrame
        Dataframe with simulated_cases column

    Returns
    -------
    dict
        Dictionary with analysis results
    """
    cases = simulated_df['simulated_cases']

    analysis = {
        'total_cases': cases.sum(),
        'mean_cases_per_year': cases.mean(),
        'max_cases_single_year': cases.max(),
        'zero_case_years': (cases == 0).sum(),
        'proportion_zero': (cases == 0).mean(),
        'regional_breakdown': simulated_df.groupby('region')['simulated_cases'].sum().to_dict()
    }

    return analysis
